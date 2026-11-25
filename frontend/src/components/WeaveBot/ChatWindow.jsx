import React, { useEffect, useRef } from 'react';
import {
  Bot, Search, Factory, ClipboardCheck, Truck,
  FileText, Package, AlertTriangle, ShoppingCart
} from 'lucide-react';
import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';

const SUGGESTIONS = [
  { icon: <Search size={14} />, text: 'Track Design No. D1001', message: 'Track D1001' },
  { icon: <FileText size={14} />, text: 'List all orders', message: 'List all orders' },
  { icon: <Factory size={14} />, text: "Today's production", message: "Today's production" },
  { icon: <ClipboardCheck size={14} />, text: 'Pending QC', message: 'Pending QC' },
  { icon: <FileText size={14} />, text: 'Search Invoice INV1054', message: 'Search Invoice INV1054' },
  { icon: <Truck size={14} />, text: 'Search Delivery Challan DC1023', message: 'Search Delivery Challan DC1023' },
  { icon: <Package size={14} />, text: 'Show Yarn Return Slip', message: 'Show yarn return slip' },
  { icon: <Factory size={14} />, text: 'Which loom is idle?', message: 'Running looms' },
  { icon: <AlertTriangle size={14} />, text: 'Show delayed orders', message: 'Show delayed orders' },
  { icon: <ShoppingCart size={14} />, text: 'Explain weaving workflow', message: 'Production workflow' },
];

const ChatWindow = ({ messages, isTyping, onSuggestionClick }) => {
  const bottomRef = useRef(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isTyping]);

  const showWelcome = messages.length === 0;

  return (
    <div className="wb-chat-window">
      {showWelcome ? (
        <WelcomeScreen onSuggestionClick={onSuggestionClick} />
      ) : (
        <>
          {messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} />
          ))}
          {isTyping && <TypingIndicator />}
        </>
      )}
      <div ref={bottomRef} />
    </div>
  );
};

/* ─── Welcome Screen ─────────────────────────────────────── */

const WelcomeScreen = ({ onSuggestionClick }) => (
  <div className="wb-welcome">
    <div className="wb-welcome__icon">
      <Bot size={28} />
    </div>
    <h3 className="wb-welcome__title">Welcome to WeaveBot</h3>
    <p className="wb-welcome__desc">
      Your intelligent assistant for the Textile Weaving Mill.
      Ask me about orders, production, quality, dispatch, and more.
    </p>

    <div className="wb-welcome__suggestions">
      <p className="wb-welcome__suggestions-title">Try asking</p>
      {SUGGESTIONS.map((s, i) => (
        <button
          type="button"
          key={i}
          className="wb-suggestion"
          onClick={() => onSuggestionClick(s.message)}
        >
          <div className="wb-suggestion__icon">{s.icon}</div>
          <span>{s.text}</span>
        </button>
      ))}
    </div>
  </div>
);

export default ChatWindow;
