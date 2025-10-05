import pytest
from schema_service import SchemaService
from unittest.mock import Mock, AsyncMock

@pytest.fixture
def mock_connector():
    connector = Mock()
    connector.get_indices = AsyncMock(return_value=["wazuh-alerts-2025", "wazuh-events-2025"])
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
                    "name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "id": {"type": "keyword"}
                }
            },
            "source": {
                "properties": {
                    "ip": {"type": "ip"},
                    "port": {"type": "long"}
                }
            },
            "destination": {
                "properties": {
                    "ip": {"type": "ip"},
                    "port": {"type": "long"}
                }
            },
            "host": {
                "properties": {
                    "name": {"type": "keyword"},
                    "os": {
                        "properties": {
                            "name": {"type": "keyword"},
                            "version": {"type": "keyword"}
                        }
                    }
                }
            },
            "process": {
                "properties": {
                    "name": {"type": "keyword"},
                    "pid": {"type": "long"}
                }
            },
            "network": {
                "properties": {
                    "bytes": {"type": "long"},
                    "protocol": {"type": "keyword"}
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

class TestSchemaService:
    
    @pytest.mark.asyncio
    async def test_load_schema(self, mock_connector):
        """Test schema loading from connector"""
        service = SchemaService(mock_connector)
        result = await service.load_schema()
        
        assert result is True
        assert len(service.schemas) > 0
        assert len(service.available_indices) > 0
        assert "wazuh-alerts-2025" in service.available_indices
    
    @pytest.mark.asyncio
    async def test_get_available_indices(self, schema_service):
        """Test retrieving available indices"""
        indices = schema_service.get_available_indices()
        
        assert isinstance(indices, list)
        assert len(indices) > 0
        assert "wazuh-alerts-2025" in indices
    
    @pytest.mark.asyncio
    async def test_resolve_field_exact_match(self, schema_service):
        """Test field resolution with exact match"""
        resolved = schema_service.resolve_field("event.action")
        
        assert resolved == "event.action"
    
    @pytest.mark.asyncio
    async def test_resolve_field_synonym(self, schema_service):
        """Test field resolution using synonym map"""
        # Test various synonyms
        assert schema_service.resolve_field("user") == "user.name"
        assert schema_service.resolve_field("username") == "user.name"
        assert schema_service.resolve_field("source ip") == "source.ip"
        assert schema_service.resolve_field("src ip") == "source.ip"
        assert schema_service.resolve_field("host") == "host.name"
        assert schema_service.resolve_field("hostname") == "host.name"
    
    @pytest.mark.asyncio
    async def test_resolve_field_partial_match(self, schema_service):
        """Test field resolution with partial match"""
        resolved = schema_service.resolve_field("outcome")
        
        # Should find event.outcome
        assert "outcome" in resolved
    
    @pytest.mark.asyncio
    async def test_resolve_field_complex_query(self, schema_service):
        """Test resolution of complex query phrases"""
        # Test compound query phrases
        resolved = schema_service.resolve_field("failed login")
        
        assert "event.outcome:failure" in resolved
        assert "event.category:authentication" in resolved
    
    @pytest.mark.asyncio
    async def test_get_field_type(self, schema_service):
        """Test field type retrieval"""
        assert schema_service.get_field_type("@timestamp") == "date"
        assert schema_service.get_field_type("event.action") == "keyword"
        assert schema_service.get_field_type("source.ip") == "ip"
        assert schema_service.get_field_type("source.port") == "long"
        assert schema_service.get_field_type("user.name") == "text"
    
    @pytest.mark.asyncio
    async def test_validate_field_exists(self, schema_service):
        """Test field validation for existing fields"""
        assert schema_service.validate_field("@timestamp") is True
        assert schema_service.validate_field("event.action") is True
        assert schema_service.validate_field("user.name") is True
        assert schema_service.validate_field("source.ip") is True
    
    @pytest.mark.asyncio
    async def test_validate_field_not_exists(self, schema_service):
        """Test field validation for non-existent fields"""
        assert schema_service.validate_field("nonexistent.field") is False
        assert schema_service.validate_field("fake.property") is False
    
    @pytest.mark.asyncio
    async def test_get_numeric_fields(self, schema_service):
        """Test retrieval of numeric fields"""
        numeric_fields = schema_service.get_numeric_fields()
        
        assert isinstance(numeric_fields, list)
        assert "source.port" in numeric_fields
        assert "destination.port" in numeric_fields
        assert "process.pid" in numeric_fields
        assert "network.bytes" in numeric_fields
    
    @pytest.mark.asyncio
    async def test_get_text_fields(self, schema_service):
        """Test retrieval of text/keyword fields"""
        text_fields = schema_service.get_text_fields()
        
        assert isinstance(text_fields, list)
        assert len(text_fields) > 0
        # Text fields should include keywords
        assert any("event." in f for f in text_fields)
    
    @pytest.mark.asyncio
    async def test_suggest_fields(self, schema_service):
        """Test field suggestion based on hint"""
        suggestions = schema_service.suggest_fields("ip")
        
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0
        assert len(suggestions) <= 5
        assert any("ip" in s.lower() for s in suggestions)
    
    @pytest.mark.asyncio
    async def test_suggest_fields_user(self, schema_service):
        """Test field suggestions for user-related queries"""
        suggestions = schema_service.suggest_fields("user")
        
        assert "user.name" in suggestions or any("user" in s for s in suggestions)
    
    @pytest.mark.asyncio
    async def test_get_common_fields(self, schema_service):
        """Test retrieval of common fields"""
        common = schema_service.get_common_fields()
        
        assert isinstance(common, list)
        assert "@timestamp" in common
        assert "event.action" in common
        assert "user.name" in common
        assert "source.ip" in common
        assert "host.name" in common
    
    @pytest.mark.asyncio
    async def test_ontology_building(self, schema_service):
        """Test ontology construction from mappings"""
        assert len(schema_service.ontology) > 0
        
        # Check that ontology has expected structure
        for index, ont in schema_service.ontology.items():
            assert "fields" in ont
            assert "types" in ont
            assert "keywords" in ont
            assert isinstance(ont["fields"], dict)
            assert isinstance(ont["types"], dict)
            assert isinstance(ont["keywords"], list)
    
    @pytest.mark.asyncio
    async def test_nested_field_extraction(self, schema_service):
        """Test extraction of nested fields"""
        # Verify nested fields are properly flattened
        assert schema_service.validate_field("host.os.name")
        assert schema_service.validate_field("host.os.version")
    
    @pytest.mark.asyncio
    async def test_synonym_map_initialization(self, mock_connector):
        """Test synonym map is properly initialized"""
        service = SchemaService(mock_connector)
        
        assert len(service.synonym_map) > 0
        assert "user" in service.synonym_map
        assert "failed login" in service.synonym_map
        assert "source ip" in service.synonym_map
        
        # Verify mappings are correct
        assert service.synonym_map["user"] == "user.name"
        assert service.synonym_map["source ip"] == "source.ip"
        assert "event.outcome:failure" in service.synonym_map["failed login"]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])