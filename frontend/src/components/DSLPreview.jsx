import { useState } from 'react';
import { ChevronDown, ChevronRight } from 'lucide-react';

export default function DSLPreview({ dsl }) {
  const [isExpanded, setIsExpanded] = useState(false);
  
  return (
    <div className="ml-16 border border-terminal-dim bg-black">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-3 py-2 flex items-center gap-2 text-terminal-accent2 hover:bg-terminal-dim hover:bg-opacity-10 transition-colors"
      >
        {isExpanded ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
        <span className="font-mono text-sm">[DSL Query]</span>
      </button>
      
      {isExpanded && (
        <div className="border-t border-terminal-dim p-3 overflow-x-auto">
          <pre className="text-terminal-text text-xs font-mono whitespace-pre">
            {JSON.stringify(dsl, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}