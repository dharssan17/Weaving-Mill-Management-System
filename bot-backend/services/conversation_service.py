"""
ConversationService — Context and state manager for WeaveBot conversations.

Module 4: Stores lightweight metadata per conversationId to enable multi-turn
conversations and follow-up query resolution.

Maintained structure per conversation:
{
    "conversationId": str,
    "lastDesignNo": str | None,
    "lastCustomer": str | None,
    "lastInvoiceNo": str | None,
    "lastChallanNo": str | None,
    "lastPurchaseOrder": str | None,
    "lastIntent": str | None,
    "lastResponseType": str | None,
    "lastOrderList": list[str],
    "updatedAt": str,
    "createdAt": str,
}
"""

from datetime import datetime


class ConversationService:
    """
    Lightweight context manager for WeaveBot conversations.
    Stores contextual parameters per conversationId to enable multi-turn
    conversations and follow-up query resolution.
    """

    def __init__(self):
        # Maps conversationId (str) -> dict
        self._store = {}

    def _default_state(self, conversation_id: str) -> dict:
        now = datetime.now().isoformat()
        return {
            "conversationId": conversation_id,
            "lastDesignNo": None,
            "lastCustomer": None,
            "lastInvoiceNo": None,
            "lastChallanNo": None,
            "lastPurchaseOrder": None,
            "lastIntent": None,
            "lastResponseType": None,
            "lastOrderList": [],
            "createdAt": now,
            "updatedAt": now,
            "history": [],
        }

    def _initialize_context(self, conversation_id: str):
        if conversation_id not in self._store:
            self._store[conversation_id] = self._default_state(conversation_id)

    def get_context(self, conversation_id: str) -> dict:
        """Retrieves lightweight context metadata for a given conversation ID."""
        self._initialize_context(conversation_id)
        ctx = self._store[conversation_id]
        return {
            "conversationId": ctx.get("conversationId", conversation_id),
            "lastDesignNo": ctx.get("lastDesignNo"),
            "lastCustomer": ctx.get("lastCustomer"),
            "lastInvoiceNo": ctx.get("lastInvoiceNo"),
            "lastChallanNo": ctx.get("lastChallanNo"),
            "lastPurchaseOrder": ctx.get("lastPurchaseOrder"),
            "lastIntent": ctx.get("lastIntent"),
            "lastResponseType": ctx.get("lastResponseType"),
            "lastOrderList": ctx.get("lastOrderList", []),
            "updatedAt": ctx.get("updatedAt"),
            "createdAt": ctx.get("createdAt"),
        }

    def get_state(self, conversation_id: str) -> dict:
        """Alias for get_context for backward compatibility."""
        return self.get_context(conversation_id)

    def update_context(self, conversation_id: str, updates: dict) -> dict:
        """
        Merges new values into the conversation's state.
        Handles both camelCase and snake_case keys.
        """
        self._initialize_context(conversation_id)
        ctx = self._store[conversation_id]

        if updates.get("reset"):
            return self.reset_context(conversation_id)

        # Mapping for flexible key naming
        key_map = {
            "lastDesignNo": "lastDesignNo",
            "last_design_no": "lastDesignNo",
            "designNo": "lastDesignNo",
            "lastCustomer": "lastCustomer",
            "last_customer": "lastCustomer",
            "customer": "lastCustomer",
            "lastInvoiceNo": "lastInvoiceNo",
            "last_invoice_no": "lastInvoiceNo",
            "last_invoice": "lastInvoiceNo",
            "invoiceNo": "lastInvoiceNo",
            "lastChallanNo": "lastChallanNo",
            "last_challan_no": "lastChallanNo",
            "last_challan": "lastChallanNo",
            "challanNo": "lastChallanNo",
            "lastPurchaseOrder": "lastPurchaseOrder",
            "last_purchase_order": "lastPurchaseOrder",
            "purchaseOrderNo": "lastPurchaseOrder",
            "lastIntent": "lastIntent",
            "last_intent": "lastIntent",
            "intent": "lastIntent",
            "lastResponseType": "lastResponseType",
            "last_response_type": "lastResponseType",
            "lastOrderList": "lastOrderList",
            "last_order_list": "lastOrderList",
        }

        for k, v in updates.items():
            mapped_key = key_map.get(k, k)
            if mapped_key in ctx and v is not None:
                ctx[mapped_key] = v

        ctx["updatedAt"] = datetime.now().isoformat()
        return self.get_context(conversation_id)

    def update_state(self, conversation_id: str, updates: dict) -> dict:
        """Alias for update_context for backward compatibility."""
        return self.update_context(conversation_id, updates)

    def reset_context(self, conversation_id: str) -> dict:
        """
        Clears conversation memory without deleting chat message history.
        """
        self._initialize_context(conversation_id)
        ctx = self._store[conversation_id]
        ctx["lastDesignNo"] = None
        ctx["lastCustomer"] = None
        ctx["lastInvoiceNo"] = None
        ctx["lastChallanNo"] = None
        ctx["lastPurchaseOrder"] = None
        ctx["lastIntent"] = None
        ctx["lastResponseType"] = None
        ctx["lastOrderList"] = []
        ctx["updatedAt"] = datetime.now().isoformat()
        return self.get_context(conversation_id)

    def add_message(self, conversation_id: str, role: str, content: str, intent: str = None):
        """
        Tracks message history in the backend.
        """
        self._initialize_context(conversation_id)
        msg = {
            "role": role,
            "content": content,
            "intent": intent,
            "timestamp": datetime.now().isoformat(),
        }
        self._store[conversation_id]["history"].append(msg)

    def get_history(self, conversation_id: str) -> list:
        self._initialize_context(conversation_id)
        return self._store[conversation_id].get("history", [])

    def clear_context(self, conversation_id: str):
        """Resets a conversation completely."""
        if conversation_id in self._store:
            del self._store[conversation_id]


# Singleton instance
conversation_manager = ConversationService()
