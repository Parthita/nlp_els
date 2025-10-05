import { useState } from 'react';
import { useStore } from '../store/useStore';

export default function InputBar() {
  const [input, setInput] = useState('');
  const { sendQuery, isLoading } = useStore();
  
  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    
    sendQuery(input.trim());
    setInput('');
  };
  
  return (
    <form onSubmit={handleSubmit} className="border-t border-terminal-dim p-4">
      <div className="flex items-center gap-2 font-mono">
        <span className="text-terminal-accent2">$</span>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter natural language query..."
          disabled={isLoading}
          className="flex-1 bg-transparent text-terminal-text focus:outline-none placeholder-terminal-dim disabled:opacity-50"
        />
        <span className="text-terminal-accent2 cursor-blink">█</span>
      </div>
      <div className="mt-2 text-xs text-terminal-dim">
        {isLoading ? (
          <span className="text-terminal-accent3">[Processing...]</span>
        ) : (
          <span>Press Enter to execute • Examples: "show failed logins last 24h" | "top 10 users by alerts"</span>
        )}
      </div>
    </form>
  );
}