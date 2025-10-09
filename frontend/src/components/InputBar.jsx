import { useState, useRef, useEffect } from 'react';
import { useStore } from '../store/useStore';

export default function InputBar() {
  const [input, setInput] = useState('');
  const inputRef = useRef(null);
  const { sendQuery, isLoading, mode } = useStore();

  useEffect(() => {
    // Auto-focus input on mount
    if (inputRef.current) {
      inputRef.current.focus();
    }
  }, []);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    sendQuery(input.trim());
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      handleSubmit(e);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="border-t border-terminal-dim p-4 bg-black">
      <div className="flex items-center gap-2 font-mono">
        <span className="text-terminal-accent2 shrink-0">$</span>
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Enter natural language query..."
          disabled={isLoading}
          className="flex-1 bg-transparent text-terminal-text focus:outline-none placeholder-terminal-dim disabled:opacity-50"
          autoComplete="off"
          autoFocus
        />
        {!isLoading && <span className="text-terminal-accent2 cursor-blink">█</span>}
        {isLoading && <span className="text-terminal-accent3 animate-pulse">...</span>}
      </div>
      <div className="mt-2 text-xs text-terminal-dim">
        {isLoading ? (
          <span className="text-terminal-accent3">[Processing query...]</span>
        ) : mode === 'builder' ? (
          <span>Builder Mode: Queries generate DSL only • Examples: "show failed logins last 24h" | "top 10 users by alerts"</span>
        ) : (
          <span>Connected Mode: Press Enter to execute • Examples: "show failed logins last 24h" | "top 10 users by alerts"</span>
        )}
      </div>
    </form>
  );
}
