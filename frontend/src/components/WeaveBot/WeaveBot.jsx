import React, { useState, useCallback, useEffect, useRef } from 'react';
import ChatHeader from './ChatHeader';
import ChatWindow from './ChatWindow';
import ChatInput from './ChatInput';
import QuickActions from './QuickActions';
import chatService from '../../services/chatService';
import './WeaveBot.css';

/**
 * WeaveBot — Enterprise AI assistant panel for the Textile Weaving Mill.
 *
 * Props:
 *   isOpen   — boolean controlling panel visibility
 *   onClose  — callback to close the panel
 */
const WeaveBot = ({ isOpen, onClose }) => {
  const [conversationId, setConversationId] = useState(() =>
    chatService.createConversation()
  );
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const sendingRef = useRef(false);

  // Sync messages from service on conversation change
  useEffect(() => {
    setMessages(chatService.getHistory(conversationId));
  }, [conversationId]);

  const sendMessage = useCallback(
    async (text) => {
      const trimmed = (text !== undefined && text !== null ? text : inputValue).trim();
      if (!trimmed || sendingRef.current) return;

      // Lock sending immediately
      sendingRef.current = true;
      setInputValue('');

      // Optimistic update — add exactly one user message immediately
      const userMsg = {
        id: `u_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
        role: 'user',
        content: trimmed,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMsg]);
      setIsTyping(true);

      try {
        const result = await chatService.sendMessage(trimmed, conversationId);

        // Append assistant response directly to local state
        const assistantMsg = {
          id: `a_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
          role: 'assistant',
          content: result?.response || "I processed your request.",
          data: result?.data || null,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, assistantMsg]);
      } catch (err) {
        // Show error as assistant message
        const errorMsg = {
          id: `e_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
          role: 'assistant',
          content:
            "I'm unable to reach the AI assistant. Please try again.",
          data: null,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, errorMsg]);
      } finally {
        setIsTyping(false);
        sendingRef.current = false;
      }
    },
    [inputValue, conversationId]
  );

  const handleNewChat = useCallback(() => {
    chatService.clearConversation(conversationId);
    const newId = chatService.createConversation();
    setConversationId(newId);
    setMessages([]);
    setInputValue('');
    setIsTyping(false);
    sendingRef.current = false;
  }, [conversationId]);

  const handleSuggestionOrChip = useCallback(
    (message) => {
      sendMessage(message);
    },
    [sendMessage]
  );

  return (
    <div className={`wb-panel ${isOpen ? 'wb-panel--open' : ''}`}>
      <ChatHeader onClose={onClose} onNewChat={handleNewChat} />
      <ChatWindow
        messages={messages}
        isTyping={isTyping}
        onSuggestionClick={handleSuggestionOrChip}
      />
      <QuickActions onAction={handleSuggestionOrChip} />
      <ChatInput
        value={inputValue}
        onChange={setInputValue}
        onSend={() => sendMessage()}
        disabled={isTyping}
      />
    </div>
  );
};

export default WeaveBot;
