import { create } from 'zustand';

export const useStore = create((set, get) => ({
  // Session state
  sessionToken: null,
  isConnected: false,
  allowedActions: [],
  indexWhitelist: [],
  
  // Chat history
  messages: [],
  
  // Current query state
  currentDSL: null,
  currentResults: null,
  chartData: null,
  
  // UI state
  isLoading: false,
  error: null,
  
  // Actions
  setSession: (token, actions, indices) => set({
    sessionToken: token,
    isConnected: true,
    allowedActions: actions,
    indexWhitelist: indices,
    error: null
  }),
  
  disconnect: () => set({
    sessionToken: null,
    isConnected: false,
    allowedActions: [],
    indexWhitelist: [],
    messages: [],
    currentDSL: null,
    currentResults: null,
    chartData: null
  }),
  
  addMessage: (message) => set((state) => ({
    messages: [...state.messages, {
      ...message,
      timestamp: new Date().toISOString()
    }]
  })),
  
  setCurrentQuery: (dsl, results, chartData) => set({
    currentDSL: dsl,
    currentResults: results,
    chartData: chartData
  }),
  
  setLoading: (loading) => set({ isLoading: loading }),
  
  setError: (error) => set({ error, isLoading: false }),
  
  clearError: () => set({ error: null }),
  
  // API calls
  connect: async (url, authType, credentials) => {
    set({ isLoading: true, error: null });
    try {
      const response = await fetch('/api/connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          wazuh_url: url,
          auth_type: authType,
          credentials
        })
      });
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Connection failed');
      }
      
      const data = await response.json();
      get().setSession(data.session_token, data.allowed_actions, data.index_whitelist);
      get().addMessage({
        type: 'system',
        content: `Connected to SIEM. Available indices: ${data.index_whitelist.slice(0, 3).join(', ')}...`
      });
      set({ isLoading: false });
      return true;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      return false;
    }
  },
  
  sendQuery: async (nlQuery) => {
    const { sessionToken, addMessage, setCurrentQuery } = get();
    set({ isLoading: true, error: null });
    
    addMessage({
      type: 'user',
      content: nlQuery
    });
    
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_token: sessionToken,
          nl_query: nlQuery
        })
      });
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Query failed');
      }
      
      const data = await response.json();
      
      addMessage({
        type: 'system',
        content: data.human_readable,
        dsl: data.dsl,
        suggestions: data.suggestions,
        clarification: data.clarification,
        estimatedCount: data.estimated_count
      });
      
      setCurrentQuery(data.dsl, null, null);
      set({ isLoading: false });
      return data;
    } catch (error) {
      addMessage({
        type: 'error',
        content: error.message
      });
      set({ error: error.message, isLoading: false });
      return null;
    }
  },
  
  fetchSample: async (dsl, limit = 100) => {
    const { sessionToken, addMessage } = get();
    set({ isLoading: true, error: null });
    
    try {
      const response = await fetch('/api/fetch-sample', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_token: sessionToken,
          dsl: dsl,
          limit: limit
        })
      });
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Fetch failed');
      }
      
      const data = await response.json();
      
      addMessage({
        type: 'system',
        content: `Retrieved ${data.data.length} rows (${data.total} total matches)`,
        tableData: data.data,
        total: data.total
      });
      
      set({ currentResults: data.data, isLoading: false });
      return data;
    } catch (error) {
      addMessage({
        type: 'error',
        content: error.message
      });
      set({ error: error.message, isLoading: false });
      return null;
    }
  },
  
  fetchLogs: async (dsl, limit = 1000, mode = 'paginated') => {
    const { sessionToken } = get();
    set({ isLoading: true, error: null });
    
    try {
      const response = await fetch('/api/fetch-logs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_token: sessionToken,
          dsl: dsl,
          limit: limit,
          mode: mode
        })
      });
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Fetch failed');
      }
      
      const data = await response.json();
      set({ isLoading: false });
      return data;
    } catch (error) {
      set({ error: error.message, isLoading: false });
      return null;
    }
  },
  
  generateReport: async (reportType, timeRange) => {
    const { sessionToken, addMessage, setCurrentQuery } = get();
    set({ isLoading: true, error: null });
    
    try {
      const response = await fetch('/api/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_token: sessionToken,
          report_request: {
            type: reportType,
            time_range: timeRange
          }
        })
      });
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Report generation failed');
      }
      
      const data = await response.json();
      
      addMessage({
        type: 'system',
        content: data.summary_text,
        tables: data.tables,
        chartData: data.chart_data
      });
      
      setCurrentQuery(null, data.tables, data.chart_data);
      set({ isLoading: false, chartData: data.chart_data });
      return data;
    } catch (error) {
      addMessage({
        type: 'error',
        content: error.message
      });
      set({ error: error.message, isLoading: false });
      return null;
    }
  }
}));