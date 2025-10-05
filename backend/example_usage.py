"""
Example usage of SIEM NL Query Middleware
"""

import httpx
import asyncio
import json

# Base URL of the middleware
BASE_URL = "http://localhost:8000"

async def example_workflow():
    """Demonstrate complete workflow"""
    
    async with httpx.AsyncClient() as client:
        
        # Step 1: Connect to Wazuh/Elastic SIEM
        print("Step 1: Connecting to SIEM...")
        connect_response = await client.post(
            f"{BASE_URL}/connect",
            json={
                "wazuh_url": "https://your-wazuh-instance.com:9200",
                "auth_type": "basic",
                "credentials": {
                    "username": "admin",
                    "password": "your-password"
                }
            }
        )
        
        if connect_response.status_code != 200:
            print(f"Connection failed: {connect_response.text}")
            return
        
        connection_data = connect_response.json()
        session_token = connection_data["session_token"]
        print(f"✓ Connected! Session token: {session_token[:20]}...")
        print(f"  Available indices: {', '.join(connection_data['index_whitelist'][:3])}...")
        print()
        
        # Step 2: Query with natural language
        print("Step 2: Sending natural language query...")
        nl_query = "Show failed logins last 24 hours"
        
        chat_response = await client.post(
            f"{BASE_URL}/chat",
            json={
                "session_token": session_token,
                "nl_query": nl_query
            }
        )
        
        chat_data = chat_response.json()
        
        print(f"Query: '{nl_query}'")
        print(f"✓ Interpretation: {chat_data['human_readable']}")
        print(f"  Estimated count: {chat_data.get('estimated_count', 'N/A')}")
        print(f"\nGenerated DSL:")
        print(json.dumps(chat_data['dsl'], indent=2))
        print(f"\nSuggestions:")
        for suggestion in chat_data['suggestions']:
            print(f"  - {suggestion}")
        print()
        
        # Step 3: Fetch sample results
        print("Step 3: Fetching sample results...")
        sample_response = await client.post(
            f"{BASE_URL}/fetch-sample",
            json={
                "session_token": session_token,
                "dsl": chat_data['dsl'],
                "limit": 10
            }
        )
        
        sample_data = sample_response.json()
        print(f"✓ Retrieved {len(sample_data['data'])} sample rows")
        print(f"  Total matches: {sample_data['total']}")
        
        if sample_data['data']:
            print(f"\nFirst result:")
            first_row = sample_data['data'][0]
            for key in ['@timestamp', 'user.name', 'source.ip', 'event.outcome']:
                if key in first_row:
                    print(f"  {key}: {first_row[key]}")
        print()
        
        # Step 4: Generate trend analysis
        print("Step 4: Requesting trend analysis...")
        trend_query = "Show failed login trend by hour last 24h"
        
        trend_response = await client.post(
            f"{BASE_URL}/chat",
            json={
                "session_token": session_token,
                "nl_query": trend_query
            }
        )
        
        trend_data = trend_response.json()
        print(f"Query: '{trend_query}'")
        print(f"✓ Interpretation: {trend_data['human_readable']}")
        print(f"\nTrend DSL includes date_histogram aggregation:")
        if 'aggs' in trend_data['dsl']:
            print(json.dumps(trend_data['dsl']['aggs'], indent=2))
        print()
        
        # Step 5: Fetch logs for export
        print("Step 5: Fetching logs for export...")
        logs_response = await client.post(
            f"{BASE_URL}/fetch-logs",
            json={
                "session_token": session_token,
                "dsl": chat_data['dsl'],
                "limit": 100,
                "mode": "download"
            }
        )
        
        logs_data = logs_response.json()
        print(f"✓ Exported {len(logs_data.get('data', '').split(chr(10))) - 1} rows as CSV")
        print(f"  First few lines:")
        lines = logs_data.get('data', '').split('\n')[:3]
        for line in lines:
            print(f"  {line[:100]}...")
        print()
        
        # Step 6: Generate comprehensive report
        print("Step 6: Generating security report...")
        report_response = await client.post(
            f"{BASE_URL}/report",
            json={
                "session_token": session_token,
                "report_request": {
                    "type": "summary",
                    "time_range": "24h"
                }
            }
        )
        
        report_data = report_response.json()
        print(f"✓ Report generated")
        print(f"\n{report_data['summary_text']}")
        
        if report_data['chart_data']:
            print(f"Chart data available:")
            for chart in report_data['chart_data']:
                print(f"  - {chart['type']}: {chart['title']}")
        print()

async def example_ambiguous_query():
    """Example with ambiguous query requiring clarification"""
    
    async with httpx.AsyncClient() as client:
        
        # Connect first
        connect_response = await client.post(
            f"{BASE_URL}/connect",
            json={
                "wazuh_url": "https://your-wazuh-instance.com:9200",
                "auth_type": "basic",
                "credentials": {
                    "username": "admin",
                    "password": "your-password"
                }
            }
        )
        
        session_token = connect_response.json()["session_token"]
        
        # Send ambiguous query
        print("Sending ambiguous query...")
        ambiguous_query = "show login events"
        
        chat_response = await client.post(
            f"{BASE_URL}/chat",
            json={
                "session_token": session_token,
                "nl_query": ambiguous_query
            }
        )
        
        chat_data = chat_response.json()
        
        if chat_data.get('clarification'):
            print(f"Query needs clarification: {chat_data['clarification']}")
            print("Getting disambiguation options...")
            
            clarify_response = await client.post(
                f"{BASE_URL}/clarify",
                json={
                    "session_token": session_token,
                    "nl_query": ambiguous_query
                }
            )
            
            clarify_data = clarify_response.json()
            print("\nAvailable options:")
            for i, option in enumerate(clarify_data['options'], 1):
                print(f"  {i}. {option['label']}")
                print(f"     Refinement: {option['refinement']}")

async def example_top_n_query():
    """Example of top-N aggregation query"""
    
    async with httpx.AsyncClient() as client:
        
        # Connect
        connect_response = await client.post(
            f"{BASE_URL}/connect",
            json={
                "wazuh_url": "https://your-wazuh-instance.com:9200",
                "auth_type": "api_key",
                "credentials": {
                    "api_key": "your-api-key-here"
                }
            }
        )
        
        session_token = connect_response.json()["session_token"]
        
        # Query for top sources
        print("Finding top sources of failed logins...")
        
        chat_response = await client.post(
            f"{BASE_URL}/chat",
            json={
                "session_token": session_token,
                "nl_query": "top 10 source IPs by failed login attempts last 7 days"
            }
        )
        
        chat_data = chat_response.json()
        print(f"✓ {chat_data['human_readable']}")
        print(f"\nDSL includes terms aggregation:")
        print(json.dumps(chat_data['dsl']['aggs'], indent=2))
        
        # Execute and get results
        sample_response = await client.post(
            f"{BASE_URL}/fetch-sample",
            json={
                "session_token": session_token,
                "dsl": chat_data['dsl'],
                "limit": 10
            }
        )
        
        print("\nTop offenders:")
        # In real implementation, would parse aggregation results
        print("  Results would show IP addresses ranked by attempt count")

async def example_filter_combinations():
    """Example with multiple filter types"""
    
    async with httpx.AsyncClient() as client:
        
        # Connect
        connect_response = await client.post(
            f"{BASE_URL}/connect",
            json={
                "wazuh_url": "https://your-wazuh-instance.com:9200",
                "auth_type": "basic",
                "credentials": {
                    "username": "admin",
                    "password": "your-password"
                }
            }
        )
        
        session_token = connect_response.json()["session_token"]
        
        # Complex query with multiple filters
        complex_query = 'Show critical alerts from user "admin" with source IP 192.168.1.100 last 2 hours'
        
        print(f"Processing complex query: {complex_query}")
        
        chat_response = await client.post(
            f"{BASE_URL}/chat",
            json={
                "session_token": session_token,
                "nl_query": complex_query
            }
        )
        
        chat_data = chat_response.json()
        print(f"\n✓ {chat_data['human_readable']}")
        print(f"\nGenerated filters:")
        
        dsl = chat_data['dsl']
        if 'query' in dsl and 'bool' in dsl['query']:
            filters = dsl['query']['bool'].get('filter', [])
            print(f"  Total filters applied: {len(filters)}")
            for f in filters:
                print(f"  - {json.dumps(f, indent=4)}")

if __name__ == "__main__":
    print("=" * 70)
    print("SIEM NL Query Middleware - Example Usage")
    print("=" * 70)
    print()
    
    # Run main workflow
    print("EXAMPLE 1: Complete Workflow")
    print("-" * 70)
    asyncio.run(example_workflow())
    
    print("\n\nEXAMPLE 2: Ambiguous Query Handling")
    print("-" * 70)
    asyncio.run(example_ambiguous_query())
    
    print("\n\nEXAMPLE 3: Top-N Aggregation")
    print("-" * 70)
    asyncio.run(example_top_n_query())
    
    print("\n\nEXAMPLE 4: Complex Filter Combinations")
    print("-" * 70)
    asyncio.run(example_filter_combinations())