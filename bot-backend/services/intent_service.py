"""Local WeaveBot commands, semantic matching and conversation context."""

import logging
import re

# ─── Supported Intents ────────────────────────────────────

INTENTS = {
    "TRACK_ORDER":          "TRACK_ORDER",
    "LIST_ALL_ORDERS":      "LIST_ALL_ORDERS",
    "CUSTOMER_ORDERS":      "CUSTOMER_ORDERS",
    "GET_CUSTOMER":         "GET_CUSTOMER",
    "TODAYS_PRODUCTION":    "TODAYS_PRODUCTION",
    "PENDING_QC":           "PENDING_QC",
    "DISPATCH_STATUS":      "DISPATCH_STATUS",
    "PACKING_STATUS":       "PACKING_STATUS",
    "WORKFLOW_HELP":        "WORKFLOW_HELP",
    "SEARCH_INVOICE":       "SEARCH_INVOICE",
    "SEARCH_CHALLAN":       "SEARCH_CHALLAN",
    "SEARCH_YARN_RETURN":   "SEARCH_YARN_RETURN",
    "SEARCH_PURCHASE_ORDER":"SEARCH_PURCHASE_ORDER",
    "RUNNING_LOOMS":        "RUNNING_LOOMS",
    "IDLE_LOOMS":           "IDLE_LOOMS",
    "RESET_CONTEXT":        "RESET_CONTEXT",
    "HELP":                 "HELP",
    "UNKNOWN":              "UNKNOWN",
}

# ─── Intent Rules ─────────────────────────────────────────

_INTENT_RULES = [
    # ── Reset Context ──
    (INTENTS["RESET_CONTEXT"], 1.0, [
        re.compile(r"^(?:reset\s*context|clear\s*chat|start\s*over|forget\s*conversation|clear\s*context|reset\s*chat)$", re.I),
    ]),

    # ── List All Orders ──
    (INTENTS["LIST_ALL_ORDERS"], 0.96, [
        re.compile(r"^(?:show|list|display|get|view)\s+(?:all\s+)?(?:the\s+)?orders?$", re.I),
        re.compile(r"^(?:all\s+)?orders?$", re.I),
        re.compile(r"^orders?\s*(?:list|overview)$", re.I),
        re.compile(r"^show\s*orders$", re.I),
        re.compile(r"^list\s*orders$", re.I),
        re.compile(r"^all\s*orders$", re.I),
        re.compile(r"^list\s+all\s+orders$", re.I),
        re.compile(r"^show\s+every\s+order$", re.I),
        re.compile(r"^get\s+all\s+orders$", re.I),
    ]),

    # ── Customer Orders ──
    (INTENTS["CUSTOMER_ORDERS"], 0.95, [
        re.compile(r"^what\s+(?:did|has)\s+(.+?)\s+(?:order|ordered|buy|bought)$", re.I),
        re.compile(r"(?:list|show|display|get|view|find)\s+(?:all\s+)?orders?\s+(?:from|for|of|by|belonging\s+to)\s+(.+)", re.I),
        re.compile(r"(?:list|show|display|get|view|find)\s+(?!all\s+the|all|delayed\b)(.+?)\s+orders", re.I),
        re.compile(r"orders?\s+(?:from|for|of|by)\s+(.+)", re.I),
        re.compile(r"how\s+many\s+orders?\s+(?:does|do|has|have|for|from)\s+(.+?)(?:\s+have)?$", re.I),
    ]),

    # ── Get Customer (who is the customer of …) ──
    (INTENTS["GET_CUSTOMER"], 0.95, [
        re.compile(r"\b(?:who|which (?:buyer|customer|client))\s+(?:bought|placed|ordered)\b", re.I),
        re.compile(r"who\s+is\s+(?:the\s+)?customer\s+(?:of|for)\s*(.*)", re.I),
        re.compile(r"who\s+is\s+(?:the\s+)?customer\??$", re.I),
        re.compile(r"who\s+is\s+(?:the\s+)?buyer\??$", re.I),
        re.compile(r"customer\s+(?:of|for)\s*(.*)", re.I),
        re.compile(r"which\s+customer\s+(?:is|has|owns?|placed|ordered)\s*(.*)", re.I),
        re.compile(r"whose\s+(?:order|design)\s+is\s*(.*)", re.I),
    ]),

    # ── Track Order ──
    (INTENTS["TRACK_ORDER"], 0.93, [
        re.compile(r"track\s+(?:the\s+)?(?:first\s*(?:one|order)?|1st\s*(?:one|order)?)$", re.I),
        re.compile(r"track\s+(?:design\s*(?:no\.?|number)\s*)?(.+)", re.I),
        re.compile(r"(?:show|get|view|check|find|display)\s+(?:order|design)\s+(.+)", re.I),
        re.compile(r"(?:has\s+it\s+been\s+dispatched|is\s+it\s+dispatched|is\s+packing\s+completed|what\s+stage\s+is\s+it\s+in)\??$", re.I),
        re.compile(r"(?:status|details?|info)\s+(?:of|for)\s+(.+)", re.I),
        re.compile(r"where\s+is\s+(.+)", re.I),
        re.compile(r"order\s+status\s+(.+)", re.I),
    ]),

    # ── Production ──
    (INTENTS["TODAYS_PRODUCTION"], 0.93, [
        re.compile(r"how\s+many\s+meters?\s*(?:are\s*)?(?:completed|produced|done)\??$", re.I),
        re.compile(r"how\s+much\s+production\??$", re.I),
        re.compile(r"today'?s?\s*production", re.I),
        re.compile(r"production\s*(?:today|summary|report|status|overview)", re.I),
        re.compile(r"current\s*production", re.I),
        re.compile(r"daily\s*production", re.I),
        re.compile(r"how\s*(?:much|many)\s*(?:is\s*)?produc", re.I),
        re.compile(r"total\s*production", re.I),
    ]),

    # ── Quality Control ──
    (INTENTS["PENDING_QC"], 0.93, [
        re.compile(r"pending\s*qc", re.I),
        re.compile(r"qc\s*(?:pending|status|report)", re.I),
        re.compile(r"quality\s*(?:check|control|report)", re.I),
        re.compile(r"awaiting\s*qc", re.I),
        re.compile(r"inspection\s*pending", re.I),
        re.compile(r"fabric\s*inspection", re.I),
    ]),

    (INTENTS["DISPATCH_STATUS"], 0.95, [
        re.compile(r"\bdispatch\s+(?:status|overview|report)\b", re.I),
    ]),
    (INTENTS["PACKING_STATUS"], 0.95, [
        re.compile(r"\bpacking\s+(?:status|overview|report)\b", re.I),
    ]),
    (INTENTS["WORKFLOW_HELP"], 0.95, [
        re.compile(r"\b(?:weaving|production)\s+workflow\b", re.I),
    ]),

    # ── Document Search ──
    (INTENTS["SEARCH_INVOICE"], 0.95, [
        re.compile(r"^(?:show|get|view|search|find)\s+invoice$", re.I),
        re.compile(r"^invoice\s*details?$", re.I),
        re.compile(r"(?:search|find|show|get|look\s*up)\s*invoice", re.I),
        re.compile(r"invoice\s*(inv[- ]?\d+|#?\d{3,})", re.I),
        re.compile(r"inv[- ]?\d+", re.I),
        re.compile(r"invoice\s*(?:details?|search)", re.I),
    ]),

    (INTENTS["SEARCH_CHALLAN"], 0.95, [
        re.compile(r"^(?:show|get|view|search|find)\s+(?:delivery\s*)?challan$", re.I),
        re.compile(r"^challan\s*details?$", re.I),
        re.compile(r"(?:search|find|show|get)\s*(?:delivery\s*)?challan", re.I),
        re.compile(r"delivery\s*challan", re.I),
        re.compile(r"challan\s*(dc[- ]?\d+|#?\d{3,})", re.I),
        re.compile(r"dc[- ]?\d+", re.I),
    ]),

    (INTENTS["SEARCH_YARN_RETURN"], 0.94, [
        re.compile(r"yarn\s*return", re.I),
        re.compile(r"return\s*slip", re.I),
        re.compile(r"(?:search|find|show)\s*yarn\s*return", re.I),
        re.compile(r"yrs[- ]?\d+", re.I),
    ]),

    (INTENTS["SEARCH_PURCHASE_ORDER"], 0.94, [
        re.compile(r"purchase\s*order", re.I),
        re.compile(r"(?:search|find|show)\s*p\.?o\.?", re.I),
        re.compile(r"po[- ]?\d+", re.I),
    ]),

    # ── Looms ──
    (INTENTS["RUNNING_LOOMS"], 0.92, [
        re.compile(r"running\s*looms?", re.I),
        re.compile(r"active\s*looms?", re.I),
        re.compile(r"loom\s*(?:status|report|overview)", re.I),
        re.compile(r"looms?\s*(?:running|active)", re.I),
        re.compile(r"(?:which|how\s*many)\s*looms?\s*(?:are\s*)?running", re.I),
    ]),

    (INTENTS["IDLE_LOOMS"], 0.93, [
        re.compile(r"idle\s*looms?", re.I),
        re.compile(r"looms?\s*idle", re.I),
        re.compile(r"(?:stopped|free|available|inactive)\s*looms?", re.I),
        re.compile(r"(?:which|how\s*many)\s*looms?\s*(?:(?:is|are)\s*)?idle", re.I),
        re.compile(r"looms?\s*(?:not|aren'?t)\s*running", re.I),
    ]),

    # ── Help ──
    (INTENTS["HELP"], 0.88, [
        re.compile(r"^help$", re.I),
        re.compile(r"what\s*can\s*you\s*do", re.I),
        re.compile(r"^hi$", re.I),
        re.compile(r"^hello$", re.I),
        re.compile(r"^hey$", re.I),
        re.compile(r"how\s*can\s*you\s*help", re.I),
        re.compile(r"what\s*do\s*you\s*do", re.I),
        re.compile(r"^menu$", re.I),
    ]),
]


# ─── Entity Extraction ────────────────────────────────────

def _extract_design_no(message):
    """Extract Design No. from the message."""
    # "design no D1001", "design no. E1-D01"
    m = re.search(r"design\s*(?:no\.?|number)\s*(\S+)", message, re.I)
    if m:
        return m.group(1).strip()

    # Standalone alphanumeric IDs like E1-D01, D1001
    words = re.sub(r"[.,?!:;\[\]{}\"']", "", message).strip().split()
    skip_words = {
        "the", "for", "from", "with", "show", "track", "find", "get",
        "view", "check", "display", "list", "all", "order", "orders",
        "design", "no", "number", "details", "status", "is", "where",
        "of", "who", "customer", "what", "which", "whose", "how",
        "it", "has", "been", "dispatched", "completed", "first", "one",
    }
    for word in words:
        upper = word.upper()
        if re.match(r"^(INV|DC|PO|YRS|L)\d", upper, re.I):
            continue
        if re.match(r"^\d+$", upper):
            continue
        if word.lower() in skip_words:
            continue
        if re.match(r"^[A-Z]{1,4}[-]?\d{1,}[-]?[A-Z]?\d*$", upper):
            return word
    return None


def _extract_customer(message):
    """Extract customer name from the message."""
    patterns = [
        re.compile(r"what\s+(?:did|has)\s+(.+?)\s+(?:order|ordered|buy|bought)$", re.I),
        re.compile(r"(?:orders?|designs?)\s+(?:from|for|of|by)\s+(.+?)$", re.I),
        re.compile(r"(?:show|list|display|get|view|find)\s+(.+?)\s+orders?$", re.I),
        re.compile(r"^(.+?)\s+orders?$", re.I),
        re.compile(r"(?:customer|buyer|party|client)\s+(?:name\s+)?(?:is\s+)?(.+?)$", re.I),
        re.compile(r"how\s+many\s+orders?\s+(?:does|do|has|have)\s+(.+?)(?:\s+have)?$", re.I),
    ]
    skip_names = {"all", "show", "list", "pending", "completed", "delayed",
                  "display", "get", "view", "find", "the", "every"}
    for pat in patterns:
        m = pat.search(message)
        if m:
            name = m.group(1).strip()
            if name.lower() not in skip_names:
                return name
    return None


def _extract_invoice_no(message):
    m = re.search(r"\b(inv[- ]?\d{3,})\b", message, re.I)
    if m:
        return re.sub(r"[-\s]", "", m.group(1)).upper()
    m = re.search(r"(?:invoice|bill)\s+(?:number\s+|no\.?\s*)?#?(\d{3,})", message, re.I)
    if m:
        return f"INV{m.group(1)}"
    return None


def _extract_challan_no(message):
    m = re.search(r"\b(dc[- ]?\d{3,})\b", message, re.I)
    if m:
        return re.sub(r"[-\s]", "", m.group(1)).upper()
    m = re.search(r"(?:challan|delivery note)\s+(?:number\s+|no\.?\s*)?#?(\d{3,})", message, re.I)
    if m:
        return f"DC{m.group(1)}"
    return None


def _extract_po_no(message):
    m = re.search(r"\b(po[- ]?\d{3,})\b", message, re.I)
    if m:
        return re.sub(r"[-\s]", "", m.group(1)).upper()
    m = re.search(r"purchase\s*order\s+#?(\d{3,})", message, re.I)
    if m:
        return f"PO{m.group(1)}"
    return None


def _extract_yarn_return_no(message):
    m = re.search(r"\b(yrs[- ]?\d{3,})\b", message, re.I)
    if m:
        return re.sub(r"[-\s]", "", m.group(1)).upper()
    return None


def _extract_loom_no(message):
    m = re.search(r"\b(l[- ]?\d{1,3})\b", message, re.I)
    if m:
        raw = re.sub(r"[-\s]", "", m.group(1)).upper()
        num = raw.replace("L", "")
        return f"L-{num}"
    m = re.search(r"loom\s+#?(\d{1,3})", message, re.I)
    if m:
        return f"L-{m.group(1)}"
    return None


# ─── Core Detection ───────────────────────────────────────

def detect_intent(message, context=None):
    """
    Rule-based intent detection with conversation context follow-up resolution.

    Returns:
        dict: { "intent": str, "entities": dict, "confidence": float }
    """
    if context is None:
        context = {}

    if not message or not message.strip():
        return {"intent": INTENTS["UNKNOWN"], "entities": {}, "confidence": 0.0}

    normalized = re.sub(r"[.,?!:;\[\]{}\"']", "", message.strip()).strip()
    normalized = re.sub(r"\s+", " ", normalized)

    # 1. Check explicit reset
    if re.search(r"^(?:reset\s*context|clear\s*chat|start\s*over|forget\s*conversation|clear\s*context|reset\s*chat)$", normalized, re.I):
        return {"intent": INTENTS["RESET_CONTEXT"], "entities": {}, "confidence": 1.0}

    # 2. Check "track the first one"
    if re.search(r"^(?:track\s+)?(?:the\s+)?first\s*(?:one|order)?$", normalized, re.I):
        order_list = context.get("lastOrderList", [])
        first_design = order_list[0] if order_list else context.get("lastDesignNo")
        if first_design:
            return {
                "intent": INTENTS["TRACK_ORDER"],
                "entities": {"designNo": first_design},
                "confidence": 0.99,
            }

    best_match = None

    for intent, confidence, patterns in _INTENT_RULES:
        for pattern in patterns:
            if pattern.search(normalized):
                if best_match is None or confidence > best_match["confidence"]:
                    best_match = {
                        "intent": intent,
                        "entities": {},
                        "confidence": confidence,
                    }
                break

    if best_match:
        best_match["entities"] = extract_entities(best_match["intent"], message, context)
        return best_match

    # Fallback: standalone Design No. → TRACK_ORDER
    dn = _extract_design_no(message)
    if dn:
        return {
            "intent": INTENTS["TRACK_ORDER"],
            "entities": {"designNo": dn},
            "confidence": 0.75,
        }

    return {"intent": INTENTS["UNKNOWN"], "entities": {}, "confidence": 0.30}


def extract_entities(intent, message, context):
    entities = {}
    message = message.strip().rstrip("?.!")
    if intent in (INTENTS["TRACK_ORDER"], INTENTS["GET_CUSTOMER"]):
        dn = _extract_design_no(message)
        if dn:
            entities["designNo"] = dn
        elif context.get("lastDesignNo"):
            # Inherit from context for follow-up queries like "Who is the customer?"
            entities["designNo"] = context["lastDesignNo"]

    elif intent == INTENTS["CUSTOMER_ORDERS"]:
        cust = _extract_customer(message)
        if cust:
            entities["customer"] = cust
        elif context.get("lastCustomer"):
            entities["customer"] = context["lastCustomer"]

    elif intent == INTENTS["TODAYS_PRODUCTION"]:
        dn = _extract_design_no(message)
        if dn:
            entities["designNo"] = dn
        elif (context.get("lastDesignNo") and "today" not in message.lower()
              and re.search(r"how\s+many\s+met(?:er|re)s|met(?:er|re)s\s+completed|how\s+much\s+production", message, re.I)):
            entities["designNo"] = context["lastDesignNo"]

    elif intent == INTENTS["SEARCH_INVOICE"]:
        inv = _extract_invoice_no(message)
        if inv:
            entities["invoiceNo"] = inv
        elif context.get("lastInvoiceNo"):
            entities["invoiceNo"] = context["lastInvoiceNo"]
        elif context.get("lastDesignNo"):
            entities["designNo"] = context["lastDesignNo"]

    elif intent == INTENTS["SEARCH_CHALLAN"]:
        ch = _extract_challan_no(message)
        if ch:
            entities["challanNo"] = ch
        elif context.get("lastChallanNo"):
            entities["challanNo"] = context["lastChallanNo"]
        elif context.get("lastDesignNo"):
            entities["designNo"] = context["lastDesignNo"]

    elif intent == INTENTS["SEARCH_YARN_RETURN"]:
        slip = _extract_yarn_return_no(message)
        if slip:
            entities["yarnReturnNo"] = slip

    elif intent == INTENTS["SEARCH_PURCHASE_ORDER"]:
        po = _extract_po_no(message)
        if po:
            entities["purchaseOrderNo"] = po
        elif context.get("lastPurchaseOrder"):
            entities["purchaseOrderNo"] = context["lastPurchaseOrder"]

    elif intent in (INTENTS["RUNNING_LOOMS"], INTENTS["IDLE_LOOMS"]):
        ln = _extract_loom_no(message)
        if ln:
            entities["loomNo"] = ln

    return entities


def detect_local(message, context=None):
    """Keep exact commands fast. A design number alone doesn't identify a question."""
    context = context or {}
    result = detect_intent(message, context)
    result["source"] = "local"
    text = message.strip().rstrip("?.!")
    if re.search(r"\b(?:yesterday|tomorrow|last week|last month|delete|cancel|remove|edit|price|cost|salary)\b", text, re.I):
        return {"intent": "UNKNOWN", "entities": {}, "source": "local", "confidence": 0.0}
    if result["confidence"] >= 0.88 or text == result["entities"].get("designNo"):
        return result

    try:
        from services.semantic_intent import match
        design = result["entities"].get("designNo")
        query = text.replace(design, "this order") if design else text
        intent, score = match(query)
    except Exception:
        logging.exception("Offline model unavailable. Using command matching.")
        return {"intent": "UNKNOWN", "entities": {}, "confidence": 0.0, "source": "local"}

    if intent == "SEARCH_YARN_RETURN" and not re.search(r"\b(?:return\w*|slip|sent back)\b", text, re.I):
        intent = "UNKNOWN"
    if intent == "UNKNOWN":
        return {"intent": intent, "entities": {}, "confidence": 0.0, "source": "semantic"}
    entities = extract_entities(intent, text, context)
    return {"intent": intent, "entities": entities, "confidence": round(score, 3),
            "source": "semantic"}
