/**
 * ChatService — Service layer for WeaveBot
 * 
 * Module 3: All intent detection, entity extraction, routing, and response formatting
 * are now handled by the local WeaveBot backend (POST /api/bot/chat).
 * 
 * Flow: User -> React UI -> ChatService -> POST /api/bot/chat -> Flask (intent detection -> ActionRouter -> MongoDB -> ResponseEngine) -> React
 */

import { ApiService } from './ApiService';

// ─── Helpers ─────────────────────────────────────────────

let _idCounter = 0;
const generateId = () =>
  `msg_${Date.now()}_${(++_idCounter).toString(36)}_${Math.random().toString(36).slice(2, 7)}`;

// ─── Conversation Store ──────────────────────────────────

class ConversationManager {
  constructor() {
    this.conversations = new Map();
  }

  getOrCreate(conversationId) {
    if (!this.conversations.has(conversationId)) {
      this.conversations.set(conversationId, {
        id: conversationId,
        messages: [],
        context: { lastDesignNo: null, lastCustomer: null, lastIntent: null },
        createdAt: new Date().toISOString(),
      });
    }
    return this.conversations.get(conversationId);
  }

  addMessage(conversationId, role, content, data = null) {
    const conversation = this.getOrCreate(conversationId);
    const message = {
      id: generateId(),
      role,        // 'user' | 'assistant'
      content,
      data,        // structured card data (optional)
      timestamp: new Date().toISOString(),
    };
    conversation.messages.push(message);
    return message;
  }

  updateContext(conversationId, updates) {
    const conversation = this.getOrCreate(conversationId);
    conversation.context = { ...conversation.context, ...updates };
  }

  getContext(conversationId) {
    return this.getOrCreate(conversationId).context;
  }

  getHistory(conversationId) {
    return this.getOrCreate(conversationId).messages;
  }

  clear(conversationId) {
    this.conversations.delete(conversationId);
  }
}

const conversationManager = new ConversationManager();

// ─── Public API ──────────────────────────────────────────

const chatService = {

  /**
   * Send a message and get a response from the local WeaveBot backend.
   * 
   * Flow: POST /api/bot/chat -> Flask (intent detection -> ActionRouter -> MongoDB -> ResponseEngine)
   */
  async sendMessage(message, conversationId) {
    // Store user message
    conversationManager.addMessage(conversationId, 'user', message);

    try {
      // Send directly to the local WeaveBot backend
      const result = await ApiService.sendChatMessage(message, conversationId);

      const responseText = result?.response || "I processed your request.";
      const responseData = result?.data || null;

      // Update conversation context if returned by backend
      if (result?.entities) {
        conversationManager.updateContext(conversationId, {
          lastIntent: result.intent,
          lastDesignNo: result.entities.designNo || null,
          lastCustomer: result.entities.customer || null,
        });
      }

      // Store assistant message with response text and card data
      conversationManager.addMessage(conversationId, 'assistant', responseText, responseData);

      return {
        intent: result?.intent || 'UNKNOWN',
        response: responseText,
        data: responseData,
      };
    } catch (error) {
      console.error('ChatService error:', error);
      const errorMsg = "I'm unable to reach the AI assistant. Please try again.";
      
      conversationManager.addMessage(conversationId, 'assistant', errorMsg, null);
      
      return {
        intent: 'error',
        response: errorMsg,
        data: null,
      };
    }
  },

  /** Create a new conversation and return its ID */
  createConversation() {
    const id = generateId();
    conversationManager.getOrCreate(id);
    return id;
  },

  /** Get full message history */
  getHistory(conversationId) {
    return conversationManager.getHistory(conversationId);
  },

  /** Clear a conversation */
  clearConversation(conversationId) {
    conversationManager.clear(conversationId);
  },
};

export default chatService;

