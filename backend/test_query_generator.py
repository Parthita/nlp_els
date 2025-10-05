import pytest
from datetime import datetime, timedelta
from query_generator import QueryGenerator
from schema_service import SchemaService
from unittest.mock import Mock, AsyncMock

@pytest.fixture
def mock_connector():
    connector = Mock()
    connector.get_indices = AsyncMock(return_value=["wazuh-alerts", "wazuh-events"])
    connector.get_mapping = AsyncMock(return_value={
        "properties": {
            "@timestamp": {"type": "date"},
            "event": {
                "properties": {
                    "action": {"type": "keyword"},
                    "category": {"type": "keyword"},
                    "outcome": {"type": "keyword"},
                    "severity": {"type": "keyword"}
                }
            },
            "user": {
                "properties": {
                    "name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}}
                }
            },
            "source": {
                "properties": {
                    "ip": {"type": "ip"}
                }
            }
        }
    })
    return connector

@pytest.fixture
async def schema_service(mock_connector):
    service = SchemaService(mock_connector)
    await service.load_schema()
    return service

@pytest.fixture
def query_generator(schema_service):
    return QueryGenerator(schema_service)

class TestQueryGenerator:
    
    def test_generate_search_query(self, query_generator):
        """Test basic search query generation"""
        parsed = {
            "intent": "search",
            "entities": {
                "event_type": ["login"],
                "outcome": ["failure"]
            },
            "time_range": {
                "start": "2025-01-01T00:00:00Z",
                "end": "2025-01-02T00:00:00Z"
            },
            "filters": [],
            "metrics": ["count"]
        }
        
        dsl = query_generator.generate(parsed)
        
        assert "query" in dsl
        assert "bool" in dsl["query"]
        assert "filter" in dsl["query"]["bool"]
        assert len(dsl["query"]["bool"]["filter"]) >= 2  # time range + outcome + category
        assert dsl["size"] == 100
        assert dsl["sort"] == [{"@timestamp": {"order": "desc"}}]
    
    def test_generate_aggregate_query(self, query_generator):
        """Test aggregation query generation"""
        parsed = {
            "intent": "aggregate",
            "entities": {
                "event_type": ["failed_login"]
            },
            "time_range": {
                "start": "2025-01-01T00:00:00Z",
                "end": "2025-01-02T00:00:00Z"
            },
            "filters": [],
            "metrics": ["count"]
        }
        
        dsl = query_generator.generate(parsed)
        
        assert dsl["size"] == 0
        assert "aggs" in dsl
        assert "total_count" in dsl["aggs"]
    
    def test_generate_trend_query(self, query_generator):
        """Test trend query generation"""
        parsed = {
            "intent": "trend",
            "entities": {
                "event_type": ["alert"]
            },
            "time_range": {
                "start": "2025-01-01T00:00:00Z",
                "end": "2025-01-02T00:00:00Z",
                "range": "24h"
            },
            "filters": [],
            "metrics": ["count"]
        }
        
        dsl = query_generator.generate(parsed)
        
        assert dsl["size"] == 0
        assert "aggs" in dsl
        assert "over_time" in dsl["aggs"]
        assert "date_histogram" in dsl["aggs"]["over_time"]
        assert dsl["aggs"]["over_time"]["date_histogram"]["field"] == "@timestamp"
        assert dsl["aggs"]["over_time"]["date_histogram"]["calendar_interval"] == "1h"
    
    def test_generate_top_query(self, query_generator):
        """Test top-N query generation"""
        parsed = {
            "intent": "top",
            "entities": {},
            "time_range": {
                "start": "2025-01-01T00:00:00Z",
                "end": "2025-01-02T00:00:00Z"
            },
            "filters": [],
            "metrics": ["count"],
            "original_query": "top users by login attempts"
        }
        
        dsl = query_generator.generate(parsed)
        
        assert dsl["size"] == 0
        assert "aggs" in dsl
        assert "top_items" in dsl["aggs"]
        assert "terms" in dsl["aggs"]["top_items"]
        assert dsl["aggs"]["top_items"]["terms"]["size"] == 10
    
    def test_validate_dsl_size_limit(self, query_generator):
        """Test DSL validation enforces size limits"""
        dsl = {
            "query": {"match_all": {}},
            "size": 50000  # Exceeds max
        }
        
        validated = query_generator.validate_dsl(dsl)
        
        assert validated["size"] == query_generator.max_size
        assert "timeout" in validated
    
    def test_validate_dsl_time_range_limit(self, query_generator):
        """Test DSL validation enforces time range limits"""
        start = datetime.utcnow() - timedelta(days=365)
        end = datetime.utcnow()
        
        dsl = {
            "query": {
                "bool": {
                    "filter": [{
                        "range": {
                            "@timestamp": {
                                "gte": start.isoformat() + "Z",
                                "lte": end.isoformat() + "Z"
                            }
                        }
                    }]
                }
            }
        }
        
        validated = query_generator.validate_dsl(dsl)
        
        # Time range should be restricted to max_time_range_days
        time_filter = validated["query"]["bool"]["filter"][0]["range"]["@timestamp"]
        validated_start = datetime.fromisoformat(time_filter["gte"].replace("Z", ""))
        validated_end = datetime.fromisoformat(time_filter["lte"].replace("Z", ""))
        
        assert (validated_end - validated_start).days <= query_generator.max_time_range_days
    
    def test_explain_dsl(self, query_generator):
        """Test DSL explanation generation"""
        parsed = {
            "intent": "search",
            "entities": {
                "event_type": ["failed_login"],
                "outcome": ["failure"]
            },
            "time_range": {
                "range": "24h"
            },
            "filters": [
                {"field": "source.ip", "value": "192.168.1.100", "operator": "equals"}
            ]
        }
        
        dsl = query_generator.generate(parsed)
        explanation = query_generator.explain_dsl(dsl, parsed)
        
        assert "Searching for events" in explanation
        assert "failed_login" in explanation
        assert "failure" in explanation
        assert "24h" in explanation
        assert "source.ip" in explanation
    
    def test_generate_suggestions(self, query_generator, schema_service):
        """Test suggestion generation"""
        parsed = {
            "intent": "search",
            "entities": {
                "event_type": ["login"]
            },
            "filters": []
        }
        
        suggestions = query_generator.generate_suggestions(parsed, schema_service)
        
        assert len(suggestions) > 0
        assert len(suggestions) <= 3
        assert any("severity" in s.lower() for s in suggestions)
    
    def test_generate_report_queries(self, query_generator):
        """Test report query generation"""
        queries = query_generator.generate_report_queries("summary", "24h")
        
        assert len(queries) > 0
        
        # Check first query (total events)
        assert "query" in queries[0]
        assert "aggs" in queries[0]
        assert queries[0]["size"] == 0
        
        # All queries should have time filter
        for q in queries:
            filters = q["query"]["bool"]["filter"]
            assert any("range" in f and "@timestamp" in f["range"] for f in filters)
    
    def test_add_entity_filters_failed_login(self, query_generator):
        """Test failed login entity filter generation"""
        bool_query = {"filter": [], "must": []}
        entities = {"event_type": ["failed_login"]}
        
        query_generator._add_entity_filters(bool_query, entities)
        
        assert len(bool_query["filter"]) == 2
        assert {"term": {"event.outcome": "failure"}} in bool_query["filter"]
        assert {"term": {"event.category": "authentication"}} in bool_query["filter"]
    
    def test_add_custom_filters_ip(self, query_generator):
        """Test IP filter generation"""
        bool_query = {"filter": [], "must": []}
        filters = [
            {"field": "source.ip", "value": "192.168.1.1", "operator": "equals"}
        ]
        
        query_generator._add_custom_filters(bool_query, filters)
        
        assert len(bool_query["filter"]) == 1
        assert {"term": {"source.ip": "192.168.1.1"}} in bool_query["filter"]
    
    def test_add_custom_filters_wildcard(self, query_generator):
        """Test wildcard filter generation"""
        bool_query = {"filter": [], "must": []}
        filters = [
            {"field": "user.name", "value": "admin", "operator": "contains"}
        ]
        
        query_generator._add_custom_filters(bool_query, filters)
        
        assert len(bool_query["must"]) == 1
        assert "wildcard" in bool_query["must"][0]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])