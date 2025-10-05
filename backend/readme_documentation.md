# SIEM Natural Language Query Middleware

A FastAPI-based middleware that translates natural language queries into Elasticsearch DSL/KQL and interfaces with Wazuh/Elastic SIEM systems.

## Features

- **Natural Language Processing**: Convert plain English queries to Elasticsearch DSL
- **Schema-Aware**: Automatically loads and validates against SIEM index mappings
- **Multiple Query Types**: Search, aggregate, trend analysis, and top-N queries
- **Safety Controls**: Query validation, size limits, time range restrictions
- **Session Management**: Stateful conversations with context preservation
- **Export Options**: JSON, CSV, and chart-ready data formats
- **Clarification System**: Handles ambiguous queries intelligently

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```bash
# Run the server
python main.py

# Server will start on http://localhost:8000
# API documentation available at http://localhost:8000/docs
```

## API Endpoints

### 1. Connect to SIEM

```http
POST /connect
```

**Request:**
```json
{
  "wazuh_url": "https://your-wazuh-instance.com:9200",
  "auth_type": "basic",
  "credentials": {
    "username": "admin",
    "password": "your-password"
  }
}
```

**Response:**
```json
{
  "session_token": "uuid-here",
  "allowed_actions": ["query", "aggregate", "search", "export"],
  "index_whitelist": ["wazuh-alerts-*", "wazuh-events-*"]
}
```

### 2. Natural Language Query

```http
POST /chat
```

**Request:**
```json
{
  "session_token": "your-session-token",
  "nl_query": "Show failed logins last 24 hours"
}
```

**Response:**
```json
{
  "dsl": {
    "query": {
      "bool": {
        "filter": [
          {"range": {"@timestamp": {"gte": "...", "lte": "..."}}},
          {"term": {"event.outcome": "failure"}},
          {"term": {"event.category": "authentication"}}
        ]
      }
    },
    "size": 100,
    "sort": [{"@timestamp": {"order": "desc"}}]
  },
  "human_readable": "Searching for events of type: failed_login with outcome: failure from last 24h",
  "clarification": null,
  "estimated_count": 1234,
  "suggestions": [
    "Filter by specific user",
    "View as trend over time",
    "Group by source IP"
  ]
}
```

### 3. Fetch Sample Data

```http
POST /fetch-sample
```

**Request:**
```json
{
  "session_token": "your-session-token",
  "dsl": { /* DSL from /chat response */ },
  "limit": 100
}
```

### 4. Fetch Logs (Export)

```http
POST /fetch-logs
```

**Request:**
```json
{
  "session_token": "your-session-token",
  "dsl": { /* DSL query */ },
  "limit": 1000,
  "mode": "download"  // or "paginated"
}
```

### 5. Generate Report

```http
POST /report
```

**Request:**
```json
{
  "session_token": "your-session-token",
  "report_request": {
    "type": "summary",
    "time_range": "24h"
  }
}
```

**Response:**
```json
{
  "summary_text": "SIEM Activity Summary\n...",
  "tables": [
    {
      "title": "Events by Severity",
      "columns": ["key", "count"],
      "rows": [...]
    }
  ],
  "chart_data": [
    {
      "type": "line",
      "title": "Trend over time",
      "data": [...]
    }
  ]
}
```

### 6. Clarify Ambiguous Query

```http
POST /clarify
```

**Request:**
```json
{
  "session_token": "your-session-token",
  "nl_query": "show login events"
}
```

**Response:**
```json
{
  "options": [
    {
      "label": "Successful logins",
      "refinement": "event.outcome:success AND event.category:authentication"
    },
    {
      "label": "Failed logins",
      "refinement": "event.outcome:failure AND event.category:authentication"
    }
  ]
}
```

## Supported Query Patterns

### Search Queries
- "Show failed logins last 24 hours"
- "Find alerts from user admin"
- "Get events with source IP 192.168.1.100"

### Aggregation Queries
- "Count failed logins by user"
- "Total critical alerts last week"
- "How many authentication failures occurred"

### Trend Queries
- "Show failed login trend by hour"
- "Login attempts over time last 7 days"
- "Alert timeline this week"

### Top-N Queries
- "Top 10 users by login attempts"
- "Most common alert rules"
- "Top source IPs by failed authentications"

## Natural Language Features

### Entity Recognition
- **Event Types**: login, logout, alert, malware, intrusion, file access
- **Outcomes**: success, failure, error
- **Severity**: critical, high, medium, low, info
- **User Types**: admin, user, system

### Time Range Detection
- Relative: "last 24 hours", "past 7 days", "this week"
- Specific: today, yesterday, this month
- Custom: "last 2 hours", "past 30 minutes"

### Field Synonyms
- user → user.name
- source ip → source.ip
- hostname → host.name
- failed login → event.outcome:failure AND event.category:authentication

## Safety Features

### Query Validation
- All DSL fields validated against schema
- No arbitrary user DSL injection
- Field existence checks before execution

### Resource Limits
- Max query size: 10,000 results
- Max time range: 90 days
- Query timeout: 30 seconds
- Shard timeout controls

### Ambiguity Handling
- Ambiguity score calculation
- Automatic clarification prompts
- Disambiguation options

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│         FastAPI (main.py)           │
├─────────────────────────────────────┤
│  ┌───────────────┐  ┌─────────────┐│
│  │  NLP Parser   │  │   Context   ││
│  │               │  │   Manager   ││
│  └───────┬───────┘  └──────┬──────┘│
│          │                 │        │
│  ┌───────▼─────────────────▼──────┐│
│  │     Query Generator            ││
│  └────────────┬───────────────────┘│
│               │                     │
│  ┌────────────▼───────────────────┐│
│  │     Schema Service             ││
│  └────────────┬───────────────────┘│
│               │                     │
│  ┌────────────▼───────────────────┐│
│  │     SIEM Connector             ││
│  └────────────┬───────────────────┘│
└───────────────┼─────────────────────┘
                │
                ▼
    ┌────────────────────────┐
    │ Wazuh/Elastic SIEM     │
    │ (Elasticsearch API)    │
    └────────────────────────┘
```

## Module Descriptions

### nlp_parser.py
- Intent detection (search, aggregate, trend, top)
- Entity extraction (event types, outcomes, severity)
- Time range parsing
- Filter extraction
- Ambiguity calculation

### schema_service.py
- Index mapping management
- Field ontology building
- Synonym resolution
- Field validation
- Type inference

### query_generator.py
- DSL template generation
- Query validation
- Safety enforcement
- Human-readable explanations
- Suggestion generation

### context_manager.py
- Session state management
- Query history tracking
- Context preservation
- Session timeout handling

### siem_connector.py
- Authentication (basic, API key, token)
- Query execution with retries
- Result pagination/scrolling
- Connection testing
- Error handling

### response_formatter.py
- Table formatting (JSON/CSV)
- Chart data generation
- Summary text creation
- Narrative generation

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest test_query_generator.py -v

# Run with coverage
pytest --cov=. --cov-report=html
```

## Configuration

### Environment Variables

```bash
# Optional: Configure defaults
export SIEM_MAX_SIZE=10000
export SIEM_MAX_TIME_RANGE_DAYS=90
export SIEM_QUERY_TIMEOUT=30s
export SESSION_TIMEOUT_HOURS=2
```

### Auth Types Supported

1. **Basic Auth**: Username/password
2. **API Key**: Elasticsearch API key
3. **Bearer Token**: JWT or similar

## Error Handling

The API returns structured errors:

```json
{
  "detail": "Error message here",
  "status_code": 400
}
```

Common status codes:
- 200: Success
- 400: Bad request (invalid DSL, malformed query)
- 401: Authentication failed or invalid session
- 500: Internal server error

## Performance Considerations

- Session data stored in-memory (consider Redis for production)
- Query results limited to prevent memory issues
- Automatic session cleanup for expired sessions
- Connection pooling via httpx
- Retry logic with exponential backoff

## Security Best Practices

1. Use HTTPS for all SIEM connections
2. Store credentials securely (environment variables, vault)
3. Implement rate limiting (not included, add via middleware)
4. Validate session tokens
5. Sanitize all user inputs
6. Log security events
7. Regular security audits

## Limitations

- In-memory session storage (use Redis/database for production)
- No user authentication (add OAuth2/JWT)
- No rate limiting (add middleware)
- No query result caching
- Single-node deployment only

## Production Deployment

```bash
# Using gunicorn with uvicorn workers
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120

# Using docker
docker build -t siem-middleware .
docker run -p 8000:8000 siem-middleware
```

## Contributing

1. Follow PEP 8 style guide
2. Add tests for new features
3. Update documentation
4. Use type hints
5. Add docstrings

## License

MIT License - See LICENSE file

## Support

For issues and questions:
- GitHub Issues: [your-repo]/issues
- Documentation: [your-docs-url]
- Email: support@example.com