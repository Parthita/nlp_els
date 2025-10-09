import { create } from 'zustand';

export const useStore = create((set, get) => ({
  // Session state
  sessionToken: null,
  isConnected: false,
  allowedActions: [],
  indexWhitelist: [],

  // Mode: 'builder' or 'connected'
  mode: null, // null = initial, 'builder' = query builder only, 'connected' = full SIEM

  // Chat history
  messages: [],

  // Current query state
  currentDSL: null,
  currentResults: null,
  chartData: null,

  // Rules
  rulesLoaded: 0,
  rulesData: [], // Store rules locally

  // UI state
  isLoading: false,
  error: null,

  // Actions
  setMode: (mode) => set({ mode }),

  setSession: (token, actions, indices) => set({
    sessionToken: token,
    isConnected: true,
    mode: 'connected',
    allowedActions: actions,
    indexWhitelist: indices,
    error: null
  }),

  disconnect: () => set({
    sessionToken: null,
    isConnected: false,
    mode: 'builder', // Stay in builder mode after disconnect
    allowedActions: [],
    indexWhitelist: [],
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

  setRulesLoaded: (count) => set({ rulesLoaded: count }),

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

  // Generate DSL locally for builder mode
  generateDSLLocally: (nlQuery) => {
    const { rulesData } = get();

    // Simple DSL generation for builder mode
    const queryLower = nlQuery.toLowerCase();
    const dsl = {
      query: {
        bool: {
          must: [],
          filter: []
        }
      },
      size: 100,
      sort: [{ '@timestamp': { order: 'desc' } }]
    };

    // Detect time range
    let timeRange = null;
    if (queryLower.includes('last 24 hours') || queryLower.includes('last 24h')) {
      const end = new Date();
      const start = new Date(end.getTime() - 24 * 60 * 60 * 1000);
      timeRange = {
        start: start.toISOString(),
        end: end.toISOString(),
        range: '24h'
      };
    } else if (queryLower.includes('last 7 days')) {
      const end = new Date();
      const start = new Date(end.getTime() - 7 * 24 * 60 * 60 * 1000);
      timeRange = {
        start: start.toISOString(),
        end: end.toISOString(),
        range: '7d'
      };
    }

    // Add time filter
    if (timeRange) {
      dsl.query.bool.filter.push({
        range: {
          '@timestamp': {
            gte: timeRange.start,
            lte: timeRange.end
          }
        }
      });
    }

    // Detect failed login
    if (queryLower.includes('failed login') || queryLower.includes('login failure')) {
      dsl.query.bool.filter.push({
        term: { 'event.outcome': 'failure' }
      });
      dsl.query.bool.filter.push({
        term: { 'event.category': 'authentication' }
      });
    }

    // Detect alerts
    if (queryLower.includes('alert')) {
      dsl.query.bool.filter.push({
        exists: { field: 'rule.name' }
      });
    }

    // Detect trends/aggregations
    if (queryLower.includes('trend') || queryLower.includes('by hour') || queryLower.includes('over time')) {
      dsl.size = 0;
      dsl.aggs = {
        over_time: {
          date_histogram: {
            field: '@timestamp',
            calendar_interval: '1h',
            min_doc_count: 0
          }
        }
      };
    }

    // Detect top-N
    if (queryLower.includes('top') || queryLower.includes('most')) {
      dsl.size = 0;
      let field = 'source.ip';
      if (queryLower.includes('user')) field = 'user.name.keyword';
      if (queryLower.includes('host')) field = 'host.name.keyword';

      dsl.aggs = {
        top_items: {
          terms: {
            field: field,
            size: 10,
            order: { _count: 'desc' }
          }
        }
      };
    }

    // Check for rule references
    if (rulesData.length > 0) {
      const ruleIdMatch = nlQuery.match(/rule\s+(\d+)/i);
      if (ruleIdMatch) {
        dsl.query.bool.filter.push({
          term: { 'rule.id': parseInt(ruleIdMatch[1]) }
        });
      } else {
        // Check rule descriptions
        for (const rule of rulesData) {
          if (queryLower.includes(rule.description.toLowerCase())) {
            dsl.query.bool.filter.push({
              term: { 'rule.id': rule.id }
            });
            break;
          }
        }
      }
    }

    return {
      dsl,
      interpretation: `Query generated locally: ${nlQuery}`,
      timeRange
    };
  },

  sendQuery: async (nlQuery) => {
    const { sessionToken, addMessage, setCurrentQuery, mode } = get();
    set({ isLoading: true, error: null });

    addMessage({
      type: 'user',
      content: nlQuery
    });

    // Query builder mode - generate DSL locally
    if (mode === 'builder') {
      try {
        const { dsl, interpretation, timeRange } = get().generateDSLLocally(nlQuery);

        addMessage({
          type: 'system',
          content: interpretation + (timeRange ? ` from ${timeRange.range}` : ''),
          dsl: dsl,
          suggestions: [
            'Connect to SIEM to execute query',
            'Refine time range',
            'Add more filters'
          ],
          clarification: null,
          estimatedCount: null,
          builderMode: true
        });

        setCurrentQuery(dsl, null, null);
        set({ isLoading: false });
        return dsl;
      } catch (error) {
        addMessage({
          type: 'error',
          content: error.message
        });
        set({ error: error.message, isLoading: false });
        return null;
      }
    }

    // Connected mode - full execution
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
    const { sessionToken, addMessage, mode } = get();

    if (mode === 'builder') {
      addMessage({
        type: 'error',
        content: 'Connect to SIEM to fetch data'
      });
      return null;
    }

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

    if (get().mode === 'builder') {
      get().addMessage({
        type: 'error',
        content: 'Connect to SIEM to fetch logs'
      });
      return null;
    }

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

  uploadRules: async (rules) => {
    const { sessionToken, addMessage, mode } = get();
    set({ isLoading: true, error: null });

    try {
      // Store rules locally first
      set({ rulesData: rules, rulesLoaded: rules.length });

      // If in builder mode, just store locally (no backend)
      if (mode === 'builder') {
        set({ isLoading: false });
        addMessage({
          type: 'system',
          content: `Loaded ${rules.length} rules locally. NLP now understands rule names and IDs.`
        });
        return { rules_loaded: rules.length };
      }

      // Connected mode - upload to backend
      const response = await fetch('/api/upload-rules', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_token: sessionToken,
          rules: rules
        })
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
      }

      const data = await response.json();
      set({ rulesLoaded: data.rules_loaded, isLoading: false });

      addMessage({
        type: 'system',
        content: `Loaded ${data.rules_loaded} rules. NLP now understands rule names and IDs.`
      });

      return data;
    } catch (error) {
      addMessage({
        type: 'error',
        content: `Rule upload failed: ${error.message}`
      });
      set({ error: error.message, isLoading: false });
      return null;
    }
  },

  generateReport: async (reportType, timeRange) => {
    const { sessionToken, addMessage, setCurrentQuery } = get();

    if (get().mode === 'builder') {
      addMessage({
        type: 'error',
        content: 'Connect to SIEM to generate reports'
      });
      return null;
    }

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
