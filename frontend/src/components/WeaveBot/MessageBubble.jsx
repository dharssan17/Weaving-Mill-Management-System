import React from 'react';
import { Bot, User } from 'lucide-react';
import WorkflowCard from './WorkflowCard';

/**
 * MessageBubble — renders a single chat message (user or assistant)
 * with optional structured data card.
 */
const MessageBubble = ({ message }) => {
  const isUser = message.role === 'user';
  const time = new Date(message.timestamp).toLocaleTimeString('en-IN', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
  });

  return (
    <div className={`wb-message wb-message--${message.role}`}>
      <div className="wb-message__avatar">
        {isUser ? <User size={14} /> : <Bot size={14} />}
      </div>
      <div className="wb-message__content">
        <div className="wb-message__bubble">
          <MessageText text={message.content} />
        </div>
        {/* Structured data card (only for assistant) */}
        {!isUser && message.data && <WorkflowCard data={message.data} />}
        <p className="wb-message__time">{time}</p>
      </div>
    </div>
  );
};

/**
 * Renders message text with basic markdown:
 *   **bold**, \n → <br>, bullet lists (•)
 */
const MessageText = ({ text }) => {
  if (!text) return null;

  const lines = text.split('\n');
  return (
    <>
      {lines.map((line, i) => {
        // Bold: **text**
        const parts = line.split(/(\*\*[^*]+\*\*)/g);
        const rendered = parts.map((part, j) => {
          if (part.startsWith('**') && part.endsWith('**')) {
            return <strong key={j}>{part.slice(2, -2)}</strong>;
          }
          return <span key={j}>{part}</span>;
        });

        return (
          <React.Fragment key={i}>
            {i > 0 && <br />}
            {rendered}
          </React.Fragment>
        );
      })}
    </>
  );
};

export default MessageBubble;
