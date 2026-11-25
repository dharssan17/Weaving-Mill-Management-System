"""
LLMService — Groq LLM integration for WeaveBot.

Module 1: generate()       — Raw pass-through to the Groq API.
Module 2: detect_intent()  — LLM-powered intent detection returning structured JSON.
Module 4: Conversation Memory — Injects conversation context and resolves follow-up queries.
"""

import os
import re
import json
import logging
from groq import Groq, APIError, AuthenticationError, RateLimitError, APIConnectionError, APITimeoutError

from services.intent_service import detect_intent as rule_based_detect_intent

logger = logging.getLogger(__name__)

# ─── Base System Prompt ───────────────────────────────────

INTENT_SYSTEM_PROMPT = """You are an intent parser for a Textile Weaving Mill ERP chatbot.

Return ONLY valid JSON. Never explain. Never answer naturally. Never add any text before or after the JSON.

Only identify:
- intent
- entities
- confidence

SUPPORTED INTENTS:
- TRACK_ORDER         — User wants to track/check a specific order by Design No.
- LIST_ALL_ORDERS     — User wants to see all orders.
- CUSTOMER_ORDERS     — User wants orders filtered by a specific customer name.
- GET_CUSTOMER        — User wants to know which customer owns a specific Design No.
- TODAYS_PRODUCTION   — User wants today's production summary or production status.
- PENDING_QC          — User wants to see orders pending quality check.
- SEARCH_INVOICE      — User wants to look up an invoice.
- SEARCH_CHALLAN      — User wants to look up a delivery challan.
- SEARCH_YARN_RETURN  — User wants to search yarn return slips.
- SEARCH_PURCHASE_ORDER — User wants to look up a purchase order.
- RUNNING_LOOMS       — User wants to know which looms are currently running.
- IDLE_LOOMS          — User wants to know which looms are idle/stopped.
- RESET_CONTEXT       — User wants to reset conversation memory or start over.
- HELP                — User is greeting, asking for help, or asking what you can do.
- UNKNOWN             — The message does not match any known intent.

ENTITIES TO EXTRACT (when present in the message or context):
- designNo            — Design number (e.g. E1-D01, D1001, DES-4412)
- customer            — Customer/buyer name (e.g. Export-1, ABC Textiles)
- invoiceNo           — Invoice number (e.g. INV101, INV-1054)
- challanNo           — Delivery challan number (e.g. DC101, DC-203)
- purchaseOrderNo     — Purchase order number (e.g. PO101, PO-500)
- yarnReturnNo        — Yarn return slip number (e.g. YRS101)
- loomNo              — Loom number (e.g. L-01, L-15)
- date                — Date if mentioned

RULES:
1. If the user says "Track E1-D01" → intent is TRACK_ORDER with designNo "E1-D01".
2. If the user asks "Who is the customer of E1-D01?" → intent is GET_CUSTOMER with designNo "E1-D01".
3. If the user says "List all orders" → intent is LIST_ALL_ORDERS with no entities.
4. If the user says "Show Export-1 orders" → intent is CUSTOMER_ORDERS with customer "Export-1".
5. If the user says "Reset context", "Clear chat", "Start over", "Forget conversation" → intent is RESET_CONTEXT.
6. Confidence should be between 0.0 and 1.0.

EXAMPLE OUTPUT FORMAT:
{"intent":"TRACK_ORDER","entities":{"designNo":"E1-D01"},"confidence":0.97}"""


def build_system_prompt(context: dict = None) -> str:
    """Build the system prompt, appending conversation context if available."""
    prompt = INTENT_SYSTEM_PROMPT
    if context:
        ctx_lines = []
        if context.get("lastDesignNo"):
            ctx_lines.append(f"Current Design No: {context['lastDesignNo']}")
        if context.get("lastCustomer"):
            ctx_lines.append(f"Current Customer: {context['lastCustomer']}")
        if context.get("lastInvoiceNo"):
            ctx_lines.append(f"Current Invoice: {context['lastInvoiceNo']}")
        if context.get("lastChallanNo"):
            ctx_lines.append(f"Current Challan: {context['lastChallanNo']}")
        if context.get("lastPurchaseOrder"):
            ctx_lines.append(f"Current Purchase Order: {context['lastPurchaseOrder']}")
        if context.get("lastOrderList"):
            ctx_lines.append(f"Recent Order List: {', '.join(context['lastOrderList'])}")
        if context.get("lastIntent"):
            ctx_lines.append(f"Previous Intent: {context['lastIntent']}")

        if ctx_lines:
            prompt += (
                "\n\n==================================================\n"
                "CONVERSATION CONTEXT:\n"
                + "\n".join(ctx_lines)
                + "\n==================================================\n"
                "FOLLOW-UP RULES:\n"
                "1. If user asks 'Who is the customer?', 'Who is the buyer?', or 'Which customer placed it?' without mentioning a Design No, use the Current Design No from context to return intent GET_CUSTOMER with designNo.\n"
                "2. If user asks 'How many meters completed?', 'How much production?', or 'meters completed' without mentioning a Design No, use Current Design No to return intent TODAYS_PRODUCTION with designNo.\n"
                "3. If user asks 'Has it been dispatched?', 'Is it dispatched?', 'Is packing completed?', 'What stage is it in?', use Current Design No to return intent TRACK_ORDER with designNo.\n"
                "4. If user says 'Track the first one', 'Show the first one', or 'First one', use the first Design No from Recent Order List to return intent TRACK_ORDER.\n"
                "5. If user says 'Show invoice', 'Invoice details' without an invoice number, use Current Invoice or Current Design No to return intent SEARCH_INVOICE.\n"
                "6. If user says 'Show challan', 'Delivery details' without a challan number, use Current Challan or Current Design No to return intent SEARCH_CHALLAN.\n"
                "7. If user says 'Reset context', 'Clear chat', 'Start over', 'Forget conversation', return intent RESET_CONTEXT with confidence 1.0.\n"
                "8. If the user mentions a NEW Design No (e.g. 'Track E1-D05'), use that new entity.\n"
                "9. Never invent values not present in either the user message or the Conversation Context."
            )
    return prompt


class LLMService:
    """
    A reusable service for generating LLM responses via the Groq API.
    """

    def __init__(self, model: str = None):
        self._api_key = os.environ.get("GROQ_API_KEY")
        self._model = model or os.environ.get("GROQ_MODEL", "qwen/qwen3.6-27b")
        self._client = None

        if self._api_key:
            self._client = Groq(api_key=self._api_key)

    @property
    def is_configured(self) -> bool:
        """Check whether the API key is present and the client is ready."""
        return self._client is not None

    # ─── Module 1: Raw LLM pass-through ──────────────────────

    def generate(self, message: str) -> dict:
        """Send a plain user message to the Groq LLM and return the response."""
        if not message or not message.strip():
            return {"response": "", "error": "Empty message provided."}

        if not self.is_configured:
            return {"response": "", "error": "Groq API key not configured."}

        try:
            chat_completion = self._client.chat.completions.create(
                messages=[{"role": "user", "content": message}],
                model=self._model,
                temperature=0.7,
                max_tokens=1024,
            )
            return {
                "response": chat_completion.choices[0].message.content,
                "model": self._model,
                "usage": {
                    "prompt_tokens": chat_completion.usage.prompt_tokens,
                    "completion_tokens": chat_completion.usage.completion_tokens,
                    "total_tokens": chat_completion.usage.total_tokens,
                },
            }
        except Exception as e:
            logger.error("LLM API error during generate: %s", e)
            return {"response": "", "error": str(e)}

    # ─── Module 2 & 4: Intent detection with conversation memory ──

    def detect_intent(self, message: str, context: dict = None) -> dict:
        """
        Use the LLM to parse the user message into a structured intent,
        utilizing conversation context for follow-up query resolution.

        Returns:
            dict: { "intent": str, "entities": dict, "confidence": float,
                    "source": "llm" | "fallback" }
        """
        if context is None:
            context = {}

        if not message or not message.strip():
            result = rule_based_detect_intent(message, context=context)
            result["source"] = "fallback"
            return result

        normalized = re.sub(r"[.,?!:;\[\]{}\"']", "", message.strip()).strip()

        # 1. Fast deterministic check for reset commands
        if re.search(r"^(?:reset\s*context|clear\s*chat|start\s*over|forget\s*conversation|clear\s*context|reset\s*chat)$", normalized, re.I):
            return {
                "intent": "RESET_CONTEXT",
                "entities": {},
                "confidence": 1.0,
                "source": "llm",
            }

        # 2. Fast deterministic check for "Track the first one"
        if re.search(r"^(?:track\s+)?(?:the\s+)?first\s*(?:one|order)?$", normalized, re.I):
            order_list = context.get("lastOrderList", [])
            first_design = order_list[0] if order_list else context.get("lastDesignNo")
            if first_design:
                return {
                    "intent": "TRACK_ORDER",
                    "entities": {"designNo": first_design},
                    "confidence": 0.99,
                    "source": "llm",
                }

        # Guard: LLM not configured → fallback
        if not self.is_configured:
            logger.warning("LLM not configured (no GROQ_API_KEY). Using rule-based fallback.")
            result = rule_based_detect_intent(message, context=context)
            result["source"] = "fallback"
            return result

        system_prompt = build_system_prompt(context)

        try:
            chat_completion = self._client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": message.strip(),
                    },
                ],
                model=self._model,
                temperature=0.1,       # Low temperature for deterministic parsing
                max_tokens=1024,       # Accommodates thinking models
                timeout=10,            # 10-second hard timeout
            )

            raw_response = chat_completion.choices[0].message.content.strip()

            # Parse the JSON response from the LLM
            parsed = self._parse_intent_json(raw_response)

            if parsed is None:
                logger.warning(
                    "LLM returned unparseable response: %s. Falling back to rules.",
                    raw_response[:200],
                )
                result = rule_based_detect_intent(message, context=context)
                result["source"] = "fallback"
                return result

            # Validate required fields
            intent = parsed.get("intent", "UNKNOWN")
            entities = parsed.get("entities", {})
            confidence = parsed.get("confidence", 0.0)

            # Ensure intent is a known value
            valid_intents = {
                "TRACK_ORDER", "LIST_ALL_ORDERS", "CUSTOMER_ORDERS",
                "GET_CUSTOMER", "TODAYS_PRODUCTION", "PENDING_QC",
                "SEARCH_INVOICE", "SEARCH_CHALLAN", "SEARCH_YARN_RETURN",
                "SEARCH_PURCHASE_ORDER", "RUNNING_LOOMS", "IDLE_LOOMS",
                "RESET_CONTEXT", "HELP", "UNKNOWN",
            }
            if intent not in valid_intents:
                logger.warning("LLM returned unknown intent '%s'. Falling back.", intent)
                result = rule_based_detect_intent(message, context=context)
                result["source"] = "fallback"
                return result

            if not isinstance(entities, dict):
                entities = {}

            # Follow-up entity enrichment fallback if LLM omitted context entity
            if intent in ("GET_CUSTOMER", "TRACK_ORDER") and "designNo" not in entities and context.get("lastDesignNo"):
                entities["designNo"] = context["lastDesignNo"]

            if intent == "TODAYS_PRODUCTION" and "designNo" not in entities and context.get("lastDesignNo"):
                if re.search(r"how\s+many\s+meters|meters\s+completed|how\s+much\s+production", message, re.I):
                    entities["designNo"] = context["lastDesignNo"]

            if intent == "SEARCH_INVOICE" and "invoiceNo" not in entities and "designNo" not in entities:
                if context.get("lastInvoiceNo"):
                    entities["invoiceNo"] = context["lastInvoiceNo"]
                elif context.get("lastDesignNo"):
                    entities["designNo"] = context["lastDesignNo"]

            if intent == "SEARCH_CHALLAN" and "challanNo" not in entities and "designNo" not in entities:
                if context.get("lastChallanNo"):
                    entities["challanNo"] = context["lastChallanNo"]
                elif context.get("lastDesignNo"):
                    entities["designNo"] = context["lastDesignNo"]

            # Clamp confidence to [0.0, 1.0]
            try:
                confidence = max(0.0, min(1.0, float(confidence)))
            except (TypeError, ValueError):
                confidence = 0.5

            return {
                "intent": intent,
                "entities": entities,
                "confidence": confidence,
                "source": "llm",
            }

        except (AuthenticationError, RateLimitError, APITimeoutError,
                APIConnectionError, APIError) as e:
            logger.warning("LLM API error during intent detection: %s. Using fallback.", e)
            result = rule_based_detect_intent(message, context=context)
            result["source"] = "fallback"
            return result

        except Exception as e:
            logger.error("Unexpected error in LLM intent detection: %s. Using fallback.", e)
            result = rule_based_detect_intent(message, context=context)
            result["source"] = "fallback"
            return result

    @staticmethod
    def _parse_intent_json(raw: str) -> dict | None:
        """
        Robustly parse the LLM's JSON response.
        Handles cases where the LLM wraps JSON in:
          - <think>...</think> tags (Qwen models)
          - Markdown code fences (```json ... ```)
          - Extra text before/after the JSON
        """
        if not raw:
            return None

        # Strip <think>...</think> blocks
        cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()

        if not cleaned:
            cleaned = raw

        # Try direct parse first
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Strip markdown code fences
        stripped = cleaned.strip()
        if stripped.startswith("```"):
            first_newline = stripped.find("\n")
            if first_newline != -1:
                stripped = stripped[first_newline + 1:]
            if stripped.rstrip().endswith("```"):
                stripped = stripped.rstrip()[:-3].rstrip()
            try:
                return json.loads(stripped)
            except json.JSONDecodeError:
                pass

        # Try to extract the outermost JSON object
        json_match = re.search(r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", cleaned, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Greedy fallback
        json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        return None


# ─── Singleton Instance ───────────────────────────────────

_llm_service_instance = None


def get_llm_service() -> LLMService:
    """Return a cached LLMService singleton instance."""
    global _llm_service_instance
    if _llm_service_instance is None:
        _llm_service_instance = LLMService()
    return _llm_service_instance
