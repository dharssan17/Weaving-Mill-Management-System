import React from 'react';
import { Send } from 'lucide-react';

const ChatInput = ({ value, onChange, onSend, disabled }) => {
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && value.trim()) {
      e.preventDefault();
      e.stopPropagation();
      onSend();
    }
  };

  const handleClick = (e) => {
    e.preventDefault();
    e.stopPropagation();
    onSend();
  };

  return (
    <div className="wb-input-area">
      <div className="wb-input-wrapper">
        <input
          type="text"
          placeholder="Ask about orders, production, dispatch..."
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
          autoComplete="off"
        />
        <button
          type="button"
          className="wb-send-btn"
          onClick={handleClick}
          disabled={disabled || !value.trim()}
          title="Send message"
        >
          <Send size={15} />
        </button>
      </div>
      <p className="wb-input-hint">Press Enter to send</p>
    </div>
  );
};

export default ChatInput;
