import { useEffect, useRef } from 'react';
import { useStore } from '../store/useStore';
import DSLPreview from './DSLPreview';
import SuggestionsBar from './SuggestionsBar';
import TablePreview from './TablePreview';

export default function ChatWindow() {
  const messages = useStore((state) => state.messages);
  const scrollRef = useRef(null);
  
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);
  
  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
  };
  
  return (
    <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-4 font-mono text-sm">
      {messages.map((message, idx) => (
        <div key={idx} className="space-y-2">
          {message.type === 'user' && (
            <div className="flex items-start gap-2">
              <span className="text-terminal-accent2 shrink-0">
                [{formatTimestamp(message.timestamp)}]
              </span>
              <span className="text-terminal-accent3">$</span>
              <span className="text-terminal-text">{message.content}</span>
            </div>
          )}
          
          {message.type === 'system' && (
            <div className="space-y-3">
              <div className="flex items-start gap-2">
                <span className="text-terminal-dim shrink-0">
                  [{formatTimestamp(message.timestamp)}]
                </span>
                <span className="text-terminal-accent1">&gt;</span>
                <span className="text-terminal-text">{message.content}</span>
              </div>
              
              {message.estimatedCount !== undefined && (
                <div className="ml-16 text-terminal-dim">
                  Estimated results: {message.estimatedCount.toLocaleString()}
                </div>
              )}
              
              {message.clarification && (
                <div className="ml-16 border border-terminal-accent3 p-3 bg-black">
                  <div className="text-terminal-accent3 font-bold mb-1">
                    [CLARIFICATION NEEDED]
                  </div>
                  <div className="text-terminal-text">{message.clarification}</div>
                </div>
              )}
              
              {message.dsl && <DSLPreview dsl={message.dsl} />}
              
              {message.suggestions && message.suggestions.length > 0 && (
                <SuggestionsBar suggestions={message.suggestions} />
              )}
              
              {message.tableData && <TablePreview data={message.tableData} total={message.total} />}
              
              {message.tables && message.tables.length > 0 && (
                <div className="ml-16 space-y-4">
                  {message.tables.map((table, i) => (
                    <TablePreview key={i} data={table.rows} total={table.total} title={table.title} />
                  ))}
                </div>
              )}
              
              {message.dsl && !message.clarification && (
                <ActionButtons dsl={message.dsl} />
              )}
            </div>
          )}
          
          {message.type === 'error' && (
            <div className="flex items-start gap-2">
              <span className="text-terminal-dim shrink-0">
                [{formatTimestamp(message.timestamp)}]
              </span>
              <span className="text-terminal-accent1">[ERROR]</span>
              <span className="text-terminal-accent1">{message.content}</span>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

function ActionButtons({ dsl }) {
  const { fetchSample, fetchLogs, isLoading } = useStore();
  
  const handleFetchSample = () => {
    fetchSample(dsl, 100);
  };
  
  const handleFetchLogs = async () => {
    const data = await fetchLogs(dsl, 1000, 'paginated');
    if (data) {
      useStore.getState().addMessage({
        type: 'system',
        content: `Retrieved ${data.data ? data.data.length : 0} logs`,
        tableData: data.data || []
      });
    }
  };
  
  const handleExportCSV = async () => {
    const data = await fetchLogs(dsl, 5000, 'download');
    if (data && data.data) {
      const blob = new Blob([data.data], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `siem-export-${Date.now()}.csv`;
      a.click();
      URL.revokeObjectURL(url);
    }
  };
  
  const handleExportJSON = async () => {
    const data = await fetchLogs(dsl, 5000, 'paginated');
    if (data && data.data) {
      const blob = new Blob([JSON.stringify(data.data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `siem-export-${Date.now()}.json`;
      a.click();
      URL.revokeObjectURL(url);
    }
  };
  
  return (
    <div className="ml-16 flex gap-2 flex-wrap">
      <button
        onClick={handleFetchSample}
        disabled={isLoading}
        className="px-3 py-1 border border-terminal-accent2 text-terminal-accent2 hover:bg-terminal-accent2 hover:text-black transition-colors disabled:opacity-50"
      >
        [Fetch Sample]
      </button>
      <button
        onClick={handleFetchLogs}
        disabled={isLoading}
        className="px-3 py-1 border border-terminal-accent2 text-terminal-accent2 hover:bg-terminal-accent2 hover:text-black transition-colors disabled:opacity-50"
      >
        [Fetch Logs]
      </button>
      <button
        onClick={handleExportCSV}
        disabled={isLoading}
        className="px-3 py-1 border border-terminal-accent3 text-terminal-accent3 hover:bg-terminal-accent3 hover:text-black transition-colors disabled:opacity-50"
      >
        [Export CSV]
      </button>
      <button
        onClick={handleExportJSON}
        disabled={isLoading}
        className="px-3 py-1 border border-terminal-accent3 text-terminal-accent3 hover:bg-terminal-accent3 hover:text-black transition-colors disabled:opacity-50"
      >
        [Export JSON]
      </button>
    </div>
  );
}