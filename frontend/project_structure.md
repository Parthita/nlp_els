# Complete Project Structure

## Directory Layout

```
siem-nl-query-system/
│
├── backend/                          # FastAPI Backend
│   ├── main.py                       # FastAPI app with all endpoints
│   ├── nlp_parser.py                 # Natural language parser
│   ├── schema_service.py             # Index mapping & field resolution
│   ├── query_generator.py            # DSL generation & validation
│   ├── context_manager.py            # Session management
│   ├── siem_connector.py             # Elasticsearch/Wazuh API client
│   ├── response_formatter.py         # Output formatting
│   ├── config.py                     # Configuration settings
│   ├── requirements.txt              # Python dependencies
│   ├── Dockerfile                    # Docker container
│   ├── test_query_generator.py       # Unit tests
│   ├── test_schema_service.py        # Unit tests
│   └── README.md                     # Backend documentation
│
├── frontend/                         # React Frontend
│   ├── public/
│   │   └── index.html                # HTML template
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── ModeSelector.jsx      # Initial mode selection screen
│   │   │   ├── ConnectForm.jsx       # SIEM connection form
│   │   │   ├── TerminalView.jsx      # Main terminal layout
│   │   │   ├── ChatWindow.jsx        # Chat history display
│   │   │   ├── InputBar.jsx          # Command input with cursor
│   │   │   ├── DSLPreview.jsx        # Collapsible DSL viewer
│   │   │   ├── SuggestionsBar.jsx    # Query suggestion chips
│   │   │   ├── TablePreview.jsx      # Data table component
│   │   │   ├── GraphPanel.jsx        # Chart visualization
│   │   │   └── RuleUploader.jsx      # Rule JSON upload
│   │   │
│   │   ├── store/
│   │   │   └── useStore.js           # Zustand global state
│   │   │
│   │   ├── utils/
│   │   │   └── demoData.js           # Demo/example data
│   │   │
│   │   ├── App.jsx                   # Main app component
│   │   ├── main.jsx                  # React entry point
│   │   └── index.css                 # Tailwind styles
│   │
│   ├── package.json                  # NPM dependencies
│   ├── vite.config.js                # Vite configuration
│   ├── tailwind.config.js            # Tailwind theme
│   ├── postcss.config.js             # PostCSS config
│   ├── README_FRONTEND.md            # Frontend documentation
│   └── SETUP.md                      # Setup guide
│
├── docs/                             # Documentation
│   ├── API.md                        # API documentation
│   ├── QUERIES.md                    # Query examples
│   └── DEPLOYMENT.md                 # Deployment guide
│
└── README.md                         # Main project README
```

---

## Quick Start Commands

### Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
# Runs on http://localhost:8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:3000
```

---

## Key Features by File

### Backend Files

| File | Purpose | Key Functions |
|------|---------|---------------|
| `main.py` | FastAPI endpoints | `/connect`, `/chat`, `/fetch-sample`, `/fetch-logs`, `/report`, `/upload-rules` |
| `nlp_parser.py` | Parse NL queries | Intent detection, entity extraction, time parsing |
| `schema_service.py` | Field management | Synonym resolution, field validation, ontology |
| `query_generator.py` | DSL generation | Template-based DSL, validation, safety checks |
| `context_manager.py` | Session state | Session storage, context tracking, history |
| `siem_connector.py` | API client | HTTP requests, auth, retries, scrolling |
| `response_formatter.py` | Output formatting | Tables, CSV, charts, narrative text |

### Frontend Files

| File | Purpose | Key Features |
|------|---------|---------------|
| `ModeSelector.jsx` | Mode selection | Builder vs Connected mode choice |
| `ConnectForm.jsx` | Connection UI | URL, auth type, credentials input |
| `TerminalView.jsx` | Main layout | Split panes, header, settings |
| `ChatWindow.jsx` | Message display | User/system messages, timestamps |
| `InputBar.jsx` | Query input | Blinking cursor, command-line style |
| `DSLPreview.jsx` | DSL viewer | Collapsible JSON display |
| `GraphPanel.jsx` | Charts | Line, bar, pie, metric charts |
| `RuleUploader.jsx` | Rule upload | Drag-drop, validation, feedback |
| `useStore.js` | State management | Sessions, messages, API calls |

---

## Data Flow

### Query Execution Flow (Connected Mode)

```
User Input
    ↓
InputBar.jsx (captures query)
    ↓
useStore.sendQuery() (dispatch action)
    ↓
POST /api/chat (HTTP request)
    ↓
Backend: nlp_parser.py (parse NL)
    ↓
Backend: query_generator.py (generate DSL)
    ↓
Backend: siem_connector.py (execute query)
    ↓
Backend: response_formatter.py (format results)
    ↓
Response to Frontend
    ↓
useStore (update state)
    ↓
ChatWindow.jsx (display results)
    ↓
GraphPanel.jsx (show charts)
```

### Query Building Flow (Builder Mode)

```
User Input
    ↓
InputBar.jsx
    ↓
useStore.sendQuery()
    ↓
Local DSL generation (no backend call)
    ↓
Display DSL + suggestions
    ↓
User can export or connect later
```

---

## State Management (Zustand)

### Global State Structure

```javascript
{
  // Session
  sessionToken: string | null,
  isConnected: boolean,
  mode: 'builder' | 'connected' | null,
  allowedActions: string[],
  indexWhitelist: string[],
  
  // Chat
  messages: Array<Message>,
  
  // Query State
  currentDSL: object | null,
  currentResults: array | null,
  chartData: array | null,
  
  // Rules
  rulesLoaded: number,
  
  // UI
  isLoading: boolean,
  error: string | null
}
```

### Key Actions

- `setMode(mode)` - Set builder or connected mode
- `connect(url, authType, credentials)` - Connect to SIEM
- `disconnect()` - Disconnect but stay in builder mode
- `sendQuery(nlQuery)` - Process natural language query
- `fetchSample(dsl, limit)` - Get sample data
- `fetchLogs(dsl, limit, mode)` - Get full logs
- `uploadRules(rules)` - Load Wazuh rules
- `addMessage(message)` - Add to chat history

---

## API Endpoints

### POST /connect
Connect to Wazuh/Elasticsearch SIEM

**Request:**
```json
{
  "wazuh_url": "https://siem.example.com:9200",
  "auth_type": "basic|api_key|token",
  "credentials": {
    "username": "admin",
    "password": "secret"
  }
}
```

**Response:**
```json
{
  "session_token": "uuid",
  "allowed_actions": ["query", "aggregate", "search", "export"],
  "index_whitelist": ["wazuh-alerts-*", ...]
}
```

### POST /chat
Process natural language query

**Request:**
```json
{
  "session_token": "uuid",
  "nl_query": "show failed logins last 24h"
}
```

**Response:**
```json
{
  "dsl": { "query": {...} },
  "human_readable": "Searching for...",
  "clarification": null,
  "estimated_count": 1234,
  "suggestions": ["Filter by user", ...]
}
```

### POST /fetch-sample
Get sample data

### POST /fetch-logs
Get full logs (paginated or download)

### POST /report
Generate comprehensive report

### POST /upload-rules
Upload Wazuh rules JSON

---

## Environment Variables

### Backend (.env)

```bash
SIEM_MAX_SIZE=10000
SIEM_MAX_TIME_RANGE_DAYS=90
SIEM_QUERY_TIMEOUT=30s
SESSION_TIMEOUT_HOURS=2
```

### Frontend (.env)

```bash
VITE_API_URL=http://localhost:8000
```

---

## Testing

### Backend Tests

```bash
cd backend
pytest test_query_generator.py -v
pytest test_schema_service.py -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

---

## Build & Deploy

### Backend (Docker)

```bash
cd backend
docker build -t siem-backend .
docker run -p 8000:8000 siem-backend
```

### Frontend (Production Build)

```bash
cd frontend
npm run build
# Output in dist/
```

---

## Dependencies

### Backend

- FastAPI 0.109.0
- uvicorn 0.27.0
- httpx 0.26.0
- elasticsearch 8.11.1
- python-dateutil 2.8.2
- pytest 7.4.3

### Frontend

- React 18.2.0
- Zustand 4.4.7
- Recharts 2.10.3
- Tailwind CSS 3.4.1
- Lucide React 0.263.1
- Vite 5.0.8

---

## Color Theme

```
Background: #000000 (Pure Black)
Text:       #ffffff (White)
Accent 1:   #dc2626 (Red - Errors)
Accent 2:   #f97316 (Orange - Primary)
Accent 3:   #facc15 (Yellow - Suggestions)
Dim:        #666666 (Secondary)
```

---

## Browser Requirements

- Modern browsers with ES6+ support
- LocalStorage not used (security)
- WebSocket not required
- HTTPS recommended for production

---

## Performance Metrics

- Query parsing: <100ms
- DSL generation: <50ms
- Chart rendering: <200ms
- Session storage: In-memory (no disk I/O)

---

## Security Features

1. No localStorage usage
2. Session-only credential storage
3. DSL validation before execution
4. Query size limits
5. Time range restrictions
6. Field whitelisting
7. CORS protection
8. HTTPS support

---

## Future Enhancements

- [ ] Query history persistence
- [ ] Saved queries/bookmarks
- [ ] Real-time streaming
- [ ] Multi-user support
- [ ] Query builder UI
- [ ] Advanced analytics
- [ ] Custom dashboards
- [ ] Alert configuration

---

## License

MIT License - See LICENSE file for details