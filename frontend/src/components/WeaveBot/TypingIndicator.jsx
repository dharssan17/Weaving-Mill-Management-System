import React from 'react';
import { Bot } from 'lucide-react';

const TypingIndicator = () => {
  return (
    <div className="wb-typing">
      <div className="wb-typing__avatar">
        <Bot size={14} />
      </div>
      <div className="wb-typing__dots">
        <span className="wb-typing__dot" />
        <span className="wb-typing__dot" />
        <span className="wb-typing__dot" />
      </div>
    </div>
  );
};

export default TypingIndicator;
