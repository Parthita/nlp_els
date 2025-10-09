// Demo data for showcasing the UI without backend connection

export const demoMessages = [
  {
    type: 'system',
    content: 'Connected to SIEM. Available indices: wazuh-alerts-2025, wazuh-events-2025, wazuh-monitoring-2025...',
    timestamp: new Date(Date.now() - 120000).toISOString()
  },
  {
    type: 'user',
    content: 'show failed logins last 24 hours',
    timestamp: new Date(Date.now() - 110000).toISOString()
  },
  {
    type: 'system',
    content: 'Searching for events of type: failed_login with outcome: failure from last 24h',
    estimatedCount: 1234,
    timestamp: new Date(Date.now() - 109000).toISOString(),
    dsl: {
      query: {
        bool: {
          filter: [
            {
              range: {
                '@timestamp': {
                  gte: '2025-10-05T10:00:00Z',
                  lte: '2025-10-06T10:00:00Z'
                }
              }
            },
            {
              term: {
                'event.outcome': 'failure'
              }
            },
            {
              term: {
                'event.category': 'authentication'
              }
            }
          ]
        }
      },
      size: 100,
      sort: [{ '@timestamp': { order: 'desc' } }]
    },
    suggestions: [
      'Filter by specific user',
      'View as trend over time',
      'Group by source IP'
    ]
  },
  {
    type: 'user',
    content: 'show as trend by hour',
    timestamp: new Date(Date.now() - 100000).toISOString()
  },
  {
    type: 'system',
    content: 'Analyzing trend over time of type: failed_login with outcome: failure from last 24h',
    estimatedCount: 1234,
    timestamp: new Date(Date.now() - 99000).toISOString(),
    dsl: {
      query: {
        bool: {
          filter: [
            {
              range: {
                '@timestamp': {
                  gte: '2025-10-05T10:00:00Z',
                  lte: '2025-10-06T10:00:00Z'
                }
              }
            },
            {
              term: {
                'event.outcome': 'failure'
              }
            },
            {
              term: {
                'event.category': 'authentication'
              }
            }
          ]
        }
      },
      size: 0,
      aggs: {
        over_time: {
          date_histogram: {
            field: '@timestamp',
            calendar_interval: '1h',
            min_doc_count: 0
          }
        }
      }
    },
    suggestions: [
      'Add filter by VPN gateway',
      'Show top source IPs',
      'Export as CSV'
    ]
  }
];

export const demoChartData = [
  {
    type: 'line',
    title: 'Failed Logins per Hour',
    x_axis: 'time',
    y_axis: 'count',
    data: [
      { x: '00:00', y: 45 },
      { x: '01:00', y: 32 },
      { x: '02:00', y: 28 },
      { x: '03:00', y: 15 },
      { x: '04:00', y: 12 },
      { x: '05:00', y: 18 },
      { x: '06:00', y: 42 },
      { x: '07:00', y: 67 },
      { x: '08:00', y: 89 },
      { x: '09:00', y: 103 },
      { x: '10:00', y: 95 },
      { x: '11:00', y: 87 },
      { x: '12:00', y: 78 },
      { x: '13:00', y: 92 },
      { x: '14:00', y: 110 },
      { x: '15:00', y: 98 },
      { x: '16:00', y: 85 },
      { x: '17:00', y: 73 },
      { x: '18:00', y: 58 },
      { x: '19:00', y: 45 },
      { x: '20:00', y: 38 },
      { x: '21:00', y: 42 },
      { x: '22:00', y: 51 },
      { x: '23:00', y: 47 }
    ]
  },
  {
    type: 'bar',
    title: 'Top Source IPs',
    x_axis: 'IP Address',
    y_axis: 'Attempts',
    data: [
      { x: '192.168.1.105', y: 234 },
      { x: '10.0.0.45', y: 189 },
      { x: '172.16.0.88', y: 156 },
      { x: '192.168.1.201', y: 142 },
      { x: '10.0.0.99', y: 128 },
      { x: '172.16.0.12', y: 98 },
      { x: '192.168.1.73', y: 87 },
      { x: '10.0.0.156', y: 76 },
      { x: '172.16.0.234', y: 65 },
      { x: '192.168.1.34', y: 54 }
    ]
  },
  {
    type: 'metric',
    title: 'Total Failed Attempts',
    value: 1234
  }
];

export const demoTableData = [
  {
    '@timestamp': '2025-10-06T10:15:23Z',
    'user.name': 'admin',
    'source.ip': '192.168.1.105',
    'event.outcome': 'failure',
    'rule.id': 5710,
    'rule.description': 'sshd: Attempt to login using non-existent user'
  },
  {
    '@timestamp': '2025-10-06T10:14:18Z',
    'user.name': 'root',
    'source.ip': '10.0.0.45',
    'event.outcome': 'failure',
    'rule.id': 5712,
    'rule.description': 'sshd: brute force trying to get access'
  },
  {
    '@timestamp': '2025-10-06T10:13:45Z',
    'user.name': 'postgres',
    'source.ip': '172.16.0.88',
    'event.outcome': 'failure',
    'rule.id': 5710,
    'rule.description': 'sshd: Attempt to login using non-existent user'
  },
  {
    '@timestamp': '2025-10-06T10:12:33Z',
    'user.name': 'apache',
    'source.ip': '192.168.1.201',
    'event.outcome': 'failure',
    'rule.id': 5503,
    'rule.description': 'User missed the password more than one time'
  },
  {
    '@timestamp': '2025-10-06T10:11:22Z',
    'user.name': 'mysql',
    'source.ip': '10.0.0.99',
    'event.outcome': 'failure',
    'rule.id': 5712,
    'rule.description': 'sshd: brute force trying to get access'
  }
];// Demo data for showcasing the UI without backend connection

export const demoMessages = [
  {
    type: 'system',
    content: 'Connected to SIEM. Available indices: wazuh-alerts-2025, wazuh-events-2025, wazuh-monitoring-2025...',
    timestamp: new Date(Date.now() - 120000).toISOString()
  },
  {
    type: 'user',
    content: 'show failed logins last 24 hours',
    timestamp: new Date(Date.now() - 110000).toISOString()
  },
  {
    type: 'system',
    content: 'Searching for events of type: failed_login with outcome: failure from last 24h',
    estimatedCount: 1234,
    timestamp: new Date(Date.now() - 109000).toISOString(),
    dsl: {
      query: {
        bool: {
          filter: [
            {
              range: {
                '@timestamp': {
                  gte: '2025-10-05T10:00:00Z',
                  lte: '2025-10-06T10:00:00Z'
                }
              }
            },
            {
              term: {
                'event.outcome': 'failure'
              }
            },
            {
              term: {
                'event.category': 'authentication'
              }
            }
          ]
        }
      },
      size: 100,
      sort: [{ '@timestamp': { order: 'desc' } }]
    },
    suggestions: [
      'Filter by specific user',
      'View as trend over time',
      'Group by source IP'
    ]
  },
  {
    type: 'user',
    content: 'show as trend by hour',
    timestamp: new Date(Date.now() - 100000).toISOString()
  },
  {
    type: 'system',
    content: 'Analyzing trend over time of type: failed_login with outcome: failure from last 24h',
    estimatedCount: 1234,
    timestamp: new Date(Date.now() - 99000).toISOString(),
    dsl: {
      query: {
        bool: {
          filter: [
            {
              range: {
                '@timestamp': {
                  gte: '2025-10-05T10:00:00Z',
                  lte: '2025-10-06T10:00:00Z'
                }
              }
            },
            {
              term: {
                'event.outcome': 'failure'
              }
            },
            {
              term: {
                'event.category': 'authentication'
              }
            }
          ]
        }
      },
      size: 0,
      aggs: {
        over_time: {
          date_histogram: {
            field: '@timestamp',
            calendar_interval: '1h',
            min_doc_count: 0
          }
        }
      }
    },
    suggestions: [
      'Add filter by VPN gateway',
      'Show top source IPs',
      'Export as CSV'
    ]
  }
];

export const demoChartData = [
  {
    type: 'line',
    title: 'Failed Logins per Hour',
    x_axis: 'time',
    y_axis: 'count',
    data: [
      { x: '00:00', y: 45 },
      { x: '01:00', y:
