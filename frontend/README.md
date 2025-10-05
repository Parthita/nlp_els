# SIEM Terminal Frontend

A terminal-inspired React frontend for the SIEM Natural Language Query Middleware.

## Features

- **Terminal-Style UI**: Black background, monospace fonts, blinking cursor
- **Chat Interface**: Command-line style interaction with SIEM backend
- **Real-time Charts**: Line, bar, and pie charts with Recharts
- **DSL Preview**: Collapsible Elasticsearch DSL query display
- **Query Suggestions**: Quick-action chips for refining queries
- **Data Export**: Download results as JSON or CSV
- **Session Management**: Secure in-memory session storage

## Color Scheme

- Background: `#000000` (Pure Black)
- Text: `#ffffff` (White)
- Accent 1: `#dc2626` (Red) - Errors, critical items
- Accent 2: `#f97316` (Orange) - Primary actions, highlights
- Accent 3: `#facc15` (Yellow) - Suggestions, warnings
- Dim: `#666666` - Secondary text, borders

## Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

The app will run on `http://localhost:3000` and proxy API requests to `http://localhost:8000`.

## Project Structure

```
src/
├── components/
│   ├── ConnectForm.jsx       # Initial connection screen
│   ├── TerminalView.jsx      # Main terminal interface
│   ├── ChatWindow.jsx        # Chat history display
│   ├── InputBar.jsx          # Command input with blinking cursor
│   ├── DSLPreview.jsx        # Collapsible DSL viewer
│   ├── SuggestionsBar.jsx    # Query suggestion chips
│   ├── TablePreview.jsx      # Data table display
│   └── GraphPanel.jsx        # Chart visualization
├── store/
│   └── useStore.js           # Zustand global state
├── App.jsx                   # Main app component
├── main.jsx                  # App entry point
└── index.css                 # Tailwind styles
```

## Usage Flow

### 1. Connect to SIEM

```
1. Enter Wazuh/Elasticsearch URL
2. Select authentication type (Basic, API Key, or Token)
3. Provide credentials
4. Click [CONNECT]
```

### 2. Query with Natural Language

```
$ show failed logins last 24 hours
> Searching for events of type: failed_login with outcome: failure from last 24h
  Estimated results: 1,234
  
[DSL Query] (click to expand)
[SUGGESTIONS]
  Filter by specific user | View as trend over time | Group by source IP
  
[Fetch Sample] [Fetch Logs] [Export CSV] [Export JSON]
```

### 3. View Results

- **Left Panel**: Chat history with queries and responses
- **Right Panel**: Dynamic charts showing trends and distributions
- **Tables**: Inline data tables with pagination
- **Export**: Download data in JSON or CSV format

## Example Queries

```bash
# Search queries
show failed logins last 24 hours
find alerts from user admin
get events with source IP 192.168.1.100

# Aggregations
count failed logins by user
total critical alerts last week

# Trends
show failed login trend by hour
login attempts over time last 7 days

# Top-N
top 10 users by login attempts
most common alert rules
```

## State Management

Uses Zustand for global state:

- `sessionToken` - Auth token from backend
- `isConnected` - Connection status
- `messages` - Chat history
- `currentDSL` - Latest DSL query
- `currentResults` - Latest query results
- `chartData` - Chart visualization data

## API Integration

All API calls go through Zustand store actions:

```javascript
// Connect
await connect(url, authType, credentials)

// Query
await sendQuery("show failed logins last 24h")

// Fetch data
await fetchSample(dsl, 100)
await fetchLogs(dsl, 1000, 'download')

// Generate report
await generateReport('summary', '24h')
```

## Components Reference

### ConnectForm
Initial connection screen with credential input.

**Props**: None (uses global state)

### TerminalView
Main interface with split-pane layout.

**Features**:
- Toggle graphs on/off
- Disconnect button
- Status bar

### ChatWindow
Scrollable chat history with message rendering.

**Message Types**:
- `user` - User queries (yellow $)
- `system` - Bot responses (red >)
- `error` - Error messages (red [ERROR])

### InputBar
Command-line input with blinking cursor.

**Features**:
- Auto-focus
- Enter to submit
- Loading state
- Example hints

### DSLPreview
Collapsible JSON DSL display.

**Props**:
- `dsl` - DSL object to display

### SuggestionsBar
Quick-action suggestion chips.

**Props**:
- `suggestions` - Array of suggestion strings

### TablePreview
Data table with pagination.

**Props**:
- `data` - Array of row objects
- `total` - Total count
- `title` - Optional table title

### GraphPanel
Chart visualization container.

**Chart Types**:
- `line` - Time series trends
- `bar` - Categorical distributions
- `pie` - Proportional breakdowns
- `metric` - Single value display

## Styling

All styles use Tailwind CSS with custom theme:

```javascript
// tailwind.config.js
colors: {
  terminal: {
    bg: '#000000',
    text: '#ffffff',
    accent1: '#dc2626',
    accent2: '#f97316',
    accent3: '#facc15',
    dim: '#666666',
  }
}
```

## Security

- Credentials never stored in localStorage
- Session tokens stored in memory only
- Auto-disconnects on page refresh
- No persistent storage of sensitive data

## Development

```bash
# Run with hot reload
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Backend Integration

Configure backend URL in `vite.config.js`:

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, '')
    }
  }
}
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+

## Performance

- Virtualized scrolling for large chat histories
- Lazy loading of charts
- Debounced input handling
- Efficient state updates with Zustand

## Troubleshooting

**Connection fails**:
- Check backend is running on port 8000
- Verify CORS is enabled on backend
- Check browser console for errors

**Charts not displaying**:
- Ensure query returns aggregation data
- Check `chartData` in React DevTools
- Verify Recharts is installed

**Slow performance**:
- Limit chat history to last 50 messages
- Reduce table row display limit
- Disable auto-refresh if implemented

## Future Enhancements

- [ ] Query history persistence
- [ ] Saved queries/bookmarks
- [ ] Multi-tab support
- [ ] Keyboard shortcuts
- [ ] Dark/light theme toggle
- [ ] Export visualizations as images
- [ ] Real-time streaming updates
- [ ] Query builder UI

## License

MIT