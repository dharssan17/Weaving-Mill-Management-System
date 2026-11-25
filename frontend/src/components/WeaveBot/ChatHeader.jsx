import React from 'react';
import { Bot, RotateCcw, X } from 'lucide-react';

const ChatHeader = ({ onClose, onNewChat }) => {
  return (
    <div className="wb-header">
      <div className="wb-header__left">
        <div className="wb-header__icon">
          <Bot size={18} />
        </div>
        <div>
          <p className="wb-header__title">WeaveBot</p>
          <p className="wb-header__subtitle">Mill Assistant</p>
        </div>
      </div>
      <div className="wb-header__actions">
        <button
          type="button"
          className="wb-header__btn"
          onClick={onNewChat}
          title="New conversation"
        >
          <RotateCcw size={15} />
        </button>
        <button
          type="button"
          className="wb-header__btn"
          onClick={onClose}
          title="Close assistant"
        >
          <X size={16} />
        </button>
      </div>
    </div>
  );
};

export default ChatHeader;
