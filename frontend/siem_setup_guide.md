# SIEM Terminal - Complete Setup Guide

## Quick Start (5 Minutes)

### 1. Install Dependencies

```bash
npm install
```

### 2. Start Development Server

```bash
npm run dev
```

The app will open at `http://localhost:3000`

### 3. Choose Your Mode

**Option A: Query Builder Mode (No Connection)**
- Click "Query Builder"
- Start creating queries without connecting
- Export DSL for later use

**Option B: Connect to SIEM**
- Click "Connect to SIEM"
- Enter your Wazuh/Elasticsearch URL
- Provide credentials
- Start querying live data

---

## Backend Setup

### Start the FastAPI Backend

```bash
# In backend directory
cd backend
pip install -r requirements.txt
python main.py
```

Backend runs on `http://localhost:8000`

---

## Connection Examples

### Example 1: Local Elasticsearch

```
SIEM URL: http://localhost:9200
Auth Type: Basic
Username: elastic
Password: changeme
```

### Example 2: Cloudflare Tunnel

```
SIEM URL: https://proteins-kelly-bike-cooked.trycloudflare.com
Auth Type: Basic
Username: admin
Password: admin
```

### Example 3: API Key Auth

```
SIEM URL: https://your-elastic.cloud:9200
Auth Type: API Key
API Key: your-base64-encoded-api-key
```

---

## Features

### Query Builder Mode
- ✅ Create DSL queries without connection
- ✅ Learn Elasticsearch query syntax
- ✅ Test query patterns
- ✅ Export queries for later use
- ✅ Upload Wazuh rules for enhanced NLP
- ✅ Connect to SIEM anytime

### Connected Mode
- ✅ Live data access
- ✅ Execute queries instantly
- ✅ Real-time charts and analytics
- ✅ Export results (CSV/JSON)
- ✅ Fetch sample data
- ✅ Generate reports

---

## Optional: Upload Wazuh Rules

### 1. Create rules.json

```json
[
  {
    "id": 5710,
    "description": "sshd: Attempt to login using a non-existent user",
    "level": 5,
    "groups": ["syslog", "sshd", "authentication_failed"],
    "mitre": ["T1110"]
  },
  {
    "id": 5712,
    "description": "sshd: brute force trying to get access to the system",
    "level": 10,
    "groups": ["syslog", "sshd", "authentication_failures"],
    "mitre": ["T1110"]
  }
]
```

### 2. Upload via UI

1. Click "Settings" button in header
2. Drag & drop rules.json or click to browse
3. Rules are loaded into NLP context
4. Now you can query by rule name or ID

### 3. Query Examples with Rules

```bash
# By rule ID
show rule 5710 alerts last 24h

# By rule name
ssh brute force attempts

# By MITRE technique
show T1110 attacks
```

---

## Query Examples

### Basic Searches

```bash
show failed logins last 24 hours
find alerts from user admin
get events with source IP 192.168.1.100
```

### Aggregations

```bash
count failed logins by user
total critical alerts last week
how many authentication failures occurred
```

### Trends

```bash
show failed login trend by hour
login attempts over time last 7 days
alert timeline this week
```

### Top-N Queries

```bash
top 10 users by login attempts
most common alert rules
top source IPs by failed authentications
```

---

## Keyboard Shortcuts

- `Enter` - Submit query
- `Ctrl+L` - Clear input (when focused)
- `Esc` - Close modals

---

## Troubleshooting

### Connection Fails

**Problem:** "Connection failed" error

**Solutions:**
1. Check backend is running on port 8000
2. Verify SIEM URL is accessible
3. Check credentials are correct
4. Try with `-k` flag if SSL issues

```python
# In backend/siem_connector.py, line ~20
async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
```

### No Indices Found

**Problem:** "index_whitelist" is empty

**Solutions:**
1. Check Wazuh has generated alerts
2. Verify index naming pattern matches
3. Try listing all indices:

```bash
curl -u admin:admin "http://your-siem:9200/_cat/indices"
```

### Charts Not Displaying

**Problem:** No charts shown in Analytics Panel

**Solutions:**
1. Query must include aggregations
2. Check browser console for errors
3. Verify Recharts is installed

```bash
npm install recharts
```

### Proxy Issues

**Problem:** CORS errors or 404 on API calls

**Solutions:**
1. Check vite.config.js proxy settings
2. Ensure backend URL is correct
3. Try direct backend URL in browser

---

## Configuration

### Change Backend URL

Edit `vite.config.js`:

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://your-backend:8000',  // Change this
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, '')
    }
  }
}
```

### Disable SSL Verification (Development Only)

Edit `backend/siem_connector.py`:

```python
async with httpx.AsyncClient(
    timeout=self.timeout,
    verify=False  # Add this line
) as client:
```

### Change Theme Colors

Edit `tailwind.config.js`:

```javascript
colors: {
  terminal: {
    bg: '#000000',      // Background
    text: '#ffffff',    // Text
    accent1: '#dc2626', // Red (errors)
    accent2: '#f97316', // Orange (primary)
    accent3: '#facc15', // Yellow (suggestions)
    dim: '#666666',     // Secondary text
  }
}
```

---

## Production Deployment

### Build Frontend

```bash
npm run build
```

Output in `dist/` directory.

### Serve with Nginx

```nginx
server {
  listen 80;
  server_name siem-terminal.example.com;
  
  root /path/to/dist;
  index index.html;
  
  location / {
    try_files $uri $uri/ /index.html;
  }
  
  location /api {
    proxy_pass http://backend:8000;
    proxy_set_header Host $host;
  }
}
```

### Environment Variables

Create `.env.production`:

```bash
VITE_API_URL=https://api.example.com
```

Update `vite.config.js`:

```javascript
export default defineConfig({
  define: {
    'import.meta.env.VITE_API_URL': JSON.stringify(process.env.VITE_API_URL)
  }
})
```

---

## Security Best Practices

1. **Never commit credentials** - Use .env files
2. **Enable HTTPS** - Use SSL/TLS in production
3. **Validate inputs** - Backend validates all queries
4. **Session timeout** - Auto-disconnect after 2 hours
5. **No credential storage** - Stored in memory only
6. **CORS restrictions** - Configure allowed origins

---

## Performance Tips

1. **Limit query size** - Default max 10,000 results
2. **Use time ranges** - Avoid querying all data
3. **Enable pagination** - For large result sets
4. **Close unused panels** - Hide graphs when not needed
5. **Clear old messages** - Refresh page to reset session

---

## File Structure

```
src/
├── components/
│   ├── ModeSelector.jsx       # Initial mode selection
│   ├── ConnectForm.jsx        # SIEM connection form
│   ├── TerminalView.jsx       # Main terminal interface
│   ├── ChatWindow.jsx         # Message history
│   ├── InputBar.jsx           # Query input
│   ├── DSLPreview.jsx         # DSL viewer
│   ├── SuggestionsBar.jsx     # Query suggestions
│   ├── TablePreview.jsx       # Data tables
│   ├── GraphPanel.jsx         # Chart panel
│   └── RuleUploader.jsx       # Rule upload
├── store/
│   └── useStore.js            # Zustand state
├── utils/
│   └── demoData.js            # Demo/example data
├── App.jsx                    # Main component
├── main.jsx                   # Entry point
└── index.css                  # Tailwind styles
```

---

## Tech Stack

- **React 18** - UI framework
- **Zustand** - State management
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **Lucide React** - Icons
- **Vite** - Build tool

---

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+

---

## Development

### Hot Reload

Vite enables instant hot reload. Changes appear immediately.

### Add New Component

```jsx
// src/components/MyComponent.jsx
import { useStore } from '../store/useStore';

export default function MyComponent() {
  const someState = useStore(state => state.someState);
  
  return (
    <div className="border border-terminal-dim p-4">
      {/* Your component */}
    </div>
  );
}
```

### Add Store Action

```javascript
// src/store/useStore.js
export const useStore = create((set, get) => ({
  // State
  myState: null,
  
  // Action
  setMyState: (value) => set({ myState: value }),
}));
```

---

## Support

For issues:
- Check browser console for errors
- Verify backend logs
- Test connection with curl
- Check GitHub issues

---

## License

MIT