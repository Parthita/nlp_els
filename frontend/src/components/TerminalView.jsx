import { useState } from 'react';
import { Terminal, LogOut, BarChart3, MessageSquare } from 'lucide-react';
import { useStore } from '../store/useStore';
import ChatWindow from './ChatWindow';
import InputBar from './InputBar';
import GraphPanel from './GraphPanel';

export default function TerminalView() {
  const [showGraphs, setShowGraphs] = useState(true);
  const { disconnect, indexWhitelist } = useStore();
  
  const handleDisconnect = () => {
    if (confirm('Disconnect from SIEM?')) {
      disconnect();
    }
  };
  
  return (
    <div className="h-screen bg-terminal-bg flex flex-col">
      {/* Header */}
      <div className="border-b border-terminal-dim p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Terminal className="text-terminal-accent2" size={24} />
          <div>
            <h1 className="text-lg font-mono font-bold text-terminal-text">SIEM Terminal</h1>
            <p className="text-terminal-dim text-xs font-mono">
              {indexWhitelist.length} indices available
            </p>
          </div>
        </div>
        
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowGraphs(!showGraphs)}
            className="px-3 py-1 border border-terminal-dim text-terminal-text hover:border-terminal-accent2 hover:text-terminal-accent2 transition-colors font-mono text-sm flex items-center gap-2"
          >
            {showGraphs ? <MessageSquare size={16} /> : <BarChart3 size={16} />}
            {showGraphs ? 'Chat Only' : 'Show Graphs'}
          </button>
          <button
            onClick={handleDisconnect}
            className="px-3 py-1 border border-terminal-accent1 text-terminal-accent1 hover:bg-terminal-accent1 hover:text-black transition-colors font-mono text-sm flex items-center gap-2"
          >
            <LogOut size={16} />
            Disconnect
          </button>
        </div>
      </div>
      
      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Chat Panel */}
        <div className={`flex flex-col ${showGraphs ? 'w-1/2' : 'w-full'} border-r border-terminal-dim`}>
          <div className="px-4 py-2 border-b border-terminal-dim">
            <div className="text-terminal-accent2 font-mono text-sm">
              [root@siem-terminal ~]$ _
            </div>
          </div>
          <ChatWindow />
          <InputBar />
        </div>
        
        {/* Graph Panel */}
        {showGraphs && (
          <div className="w-1/2 flex flex-col">
            <div className="px-4 py-2 border-b border-terminal-dim">
              <div className="text-terminal-accent2 font-mono text-sm">
                [ANALYTICS PANEL]
              </div>
            </div>
            <GraphPanel />
          </div>
        )}
      </div>
      
      {/* Footer Status Bar */}
      <div className="border-t border-terminal-dim px-4 py-2 flex items-center justify-between text-xs font-mono text-terminal-dim">
        <div className="flex items-center gap-4">
          <span className="text-terminal-accent3">● CONNECTED</span>
          <span>Session active</span>
        </div>
        <div>
          Ready for queries
        </div>
      </div>
    </div>
  );
}