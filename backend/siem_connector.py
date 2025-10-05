import httpx
from typing import Dict, Any, List, Optional
import base64
import json

class SIEMConnector:
    """Handle connections and queries to Wazuh/Elasticsearch SIEM"""
    
    def __init__(self, url: str, auth_type: str, credentials: Dict[str, str]):
        self.url = url.rstrip("/")
        self.auth_type = auth_type
        self.credentials = credentials
        self.headers = self._build_headers()
        self.timeout = 30.0
        self.max_retries = 3
    
    def _build_headers(self) -> Dict[str, str]:
        """Build authentication headers"""
        headers = {
            "Content-Type": "application/json"
        }
        
        if self.auth_type == "basic":
            username = self.credentials.get("username")
            password = self.credentials.get("password")
            auth_str = f"{username}:{password}"
            b64_auth = base64.b64encode(auth_str.encode()).decode()
            headers["Authorization"] = f"Basic {b64_auth}"
        
        elif self.auth_type == "api_key":
            api_key = self.credentials.get("api_key")
            headers["Authorization"] = f"ApiKey {api_key}"
        
        elif self.auth_type == "token":
            token = self.credentials.get("token")
            headers["Authorization"] = f"Bearer {token}"
        
        return headers
    
    async def test_connection(self) -> bool:
        """Test connection to SIEM"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.url}/_cluster/health",
                    headers=self.headers
                )
                return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
    
    async def get_indices(self) -> List[str]:
        """Get list of available indices"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.url}/_cat/indices?format=json",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    indices_data = response.json()
                    # Filter for common SIEM indices
                    indices = [
                        idx["index"] for idx in indices_data
                        if not idx["index"].startswith(".")
                        and any(pattern in idx["index"] for pattern in ["wazuh", "alert", "log", "event"])
                    ]
                    return indices[:20]  # Limit to 20 indices
                return []
        except Exception as e:
            print(f"Error getting indices: {e}")
            return []
    
    async def get_mapping(self, index: str) -> Dict[str, Any]:
        """Get index mapping"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.url}/{index}/_mapping",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    mapping_data = response.json()
                    # Extract properties from mapping
                    if index in mapping_data:
                        return mapping_data[index].get("mappings", {})
                return {}
        except Exception as e:
            print(f"Error getting mapping for {index}: {e}")
            return {}
    
    async def execute_query(self, dsl: Dict[str, Any], index: str = "*") -> Dict[str, Any]:
        """Execute Elasticsearch DSL query"""
        retry_count = 0
        last_error = None
        
        while retry_count < self.max_retries:
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        f"{self.url}/{index}/_search",
                        headers=self.headers,
                        json=dsl
                    )
                    
                    if response.status_code == 200:
                        return response.json()
                    elif response.status_code == 400:
                        # Bad request - don't retry
                        error_data = response.json()
                        raise Exception(f"Query error: {error_data.get('error', {}).get('reason', 'Unknown error')}")
                    else:
                        last_error = f"HTTP {response.status_code}: {response.text}"
                        retry_count += 1
            except httpx.TimeoutException:
                last_error = "Query timeout"
                retry_count += 1
            except Exception as e:
                raise e
        
        raise Exception(f"Query failed after {self.max_retries} retries: {last_error}")
    
    async def estimate_count(self, dsl: Dict[str, Any], index: str = "*") -> Optional[int]:
        """Estimate result count for query"""
        try:
            # Create count query
            count_dsl = {
                "query": dsl.get("query", {"match_all": {}}),
                "size": 0,
                "track_total_hits": True
            }
            
            result = await self.execute_query(count_dsl, index)
            total = result.get("hits", {}).get("total", {})
            
            if isinstance(total, dict):
                return total.get("value", 0)
            return total
        except Exception as e:
            print(f"Error estimating count: {e}")
            return None
    
    async def scroll_query(self, dsl: Dict[str, Any], index: str = "*", scroll_size: int = 1000):
        """Execute scrolling query for large result sets"""
        try:
            # Initialize scroll
            scroll_dsl = dsl.copy()
            scroll_dsl["size"] = scroll_size
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.url}/{index}/_search?scroll=2m",
                    headers=self.headers,
                    json=scroll_dsl
                )
                
                if response.status_code != 200:
                    raise Exception(f"Scroll init failed: {response.text}")
                
                result = response.json()
                scroll_id = result.get("_scroll_id")
                hits = result.get("hits", {}).get("hits", [])
                
                # Yield first batch
                for hit in hits:
                    yield hit
                
                # Continue scrolling
                while len(hits) > 0:
                    response = await client.post(
                        f"{self.url}/_search/scroll",
                        headers=self.headers,
                        json={"scroll": "2m", "scroll_id": scroll_id}
                    )
                    
                    if response.status_code != 200:
                        break
                    
                    result = response.json()
                    scroll_id = result.get("_scroll_id")
                    hits = result.get("hits", {}).get("hits", [])
                    
                    for hit in hits:
                        yield hit
                
                # Clear scroll
                if scroll_id:
                    await client.delete(
                        f"{self.url}/_search/scroll",
                        headers=self.headers,
                        json={"scroll_id": scroll_id}
                    )
        
        except Exception as e:
            print(f"Scroll query error: {e}")
            raise e
    
    async def aggregate_query(self, dsl: Dict[str, Any], index: str = "*") -> Dict[str, Any]:
        """Execute aggregation query"""
        return await self.execute_query(dsl, index)