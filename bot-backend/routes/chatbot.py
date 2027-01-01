import json
import re
from http.client import HTTPConnection, HTTPException
from flask import Blueprint, current_app, g, jsonify, request
from services.intent_service import detect_local
from services import (
    order_service,
    production_service,
    quality_service,
    packing_service,
    dispatch_service,
    document_service,
    loom_service,
    workflow_service
)
from services.conversation_service import conversation_manager

bp = Blueprint('chatbot', __name__)

def success_response(data, message="Success"):
    return jsonify({
        "success": True,
        "message": message,
        "data": data
    })

def error_response(message, status_code=400):
    return jsonify({
        "success": False,
        "message": message,
        "data": None
    }), status_code

@bp.before_request
def require_admin():
    """Validate each request against the same active account as the ERP."""
    if request.method == "OPTIONS" or request.endpoint == "chatbot.get_health":
        return None
    token = request.headers.get("Authorization", "")
    if not token.startswith("Bearer "):
        return error_response("Administrator login required", 401)

    api = HTTPConnection("127.0.0.1", current_app.config["API_PORT"], timeout=5)
    try:
        api.request("GET", "/api/auth/me", headers={"Authorization": token})
        response = api.getresponse()
        if response.status in (401, 403):
            return error_response("Administrator login required", 401)
        if response.status != 200:
            return error_response("Unable to verify session", 503)
        user = json.loads(response.read())["data"]["user"]
        if user["role"] != "admin":
            return error_response("Administrator access required", 403)
        g.admin_id = user["id"]
    except (OSError, HTTPException, ValueError, KeyError, TypeError):
        return error_response("Unable to verify session", 503)
    finally:
        api.close()


@bp.route('/chat', methods=['POST'])
def handle_chat():
    """
    Main chat endpoint with local intent detection and conversation memory.

    Flow:
        User message
            → Retrieve Previous Context from ConversationService
            → Detect intent and entities using previous context
            → ActionRouter.route()          (calls existing services → Repository → MongoDB)
            → ResponseEngine.build_response() (builds response string & card data & context updates)
            → Update Conversation Context
            → Structured response           (returned to the React frontend)

    MongoDB remains the sole source of truth for all data.
    """
    from services.action_router import route as action_route
    from services.response_engine import build_response

    data = request.get_json() or {}
    conversation_id = g.admin_id + ":" + (data.get("conversationId") or "default_conversation")
    message = data.get("message", "").strip()

    if not message:
        return error_response("Missing 'message' in request body", 400)

    # ── Retrieve Previous Context ──
    prev_context = conversation_manager.get_context(conversation_id)

    # ── Debug Logging: Incoming message & Previous Context ──
    print(f"\n[Backend] ==================================================")
    print(f"[Backend] Incoming message:  \"{message}\"")
    print(f"[Backend] Conversation ID:   {conversation_id}")
    print(f"[Backend] Previous Context:    lastDesignNo={prev_context.get('lastDesignNo')}, lastCustomer={prev_context.get('lastCustomer')}, lastInvoice={prev_context.get('lastInvoiceNo')}, lastIntent={prev_context.get('lastIntent')}")

    # Store user message in conversation history
    conversation_manager.add_message(conversation_id, "user", message)

    intent_result = detect_local(message, context=prev_context)
    intent = intent_result.get("intent", "UNKNOWN")
    entities = intent_result.get("entities", {})

    # Detect if this was resolved from previous context (follow-up)
    is_follow_up = False
    if intent in ("GET_CUSTOMER", "TRACK_ORDER", "TODAYS_PRODUCTION", "SEARCH_INVOICE", "SEARCH_CHALLAN"):
        if not re.search(r"\b[A-Z]{1,4}[-]?\d{1,}[-]?[A-Z]?\d*\b", message, re.I) and entities:
            is_follow_up = True

    # ── Debug Logging: Resolved Context & Follow-up ──
    print(f"[Backend] Resolved Follow-up:  is_follow_up={is_follow_up}")
    print(f"[Backend] Resolved Context:    intent={intent}, entities={entities}, conf={intent_result.get('confidence', 0.0)} (source: {intent_result.get('source', 'unknown')})")
    print(f"[Backend] Selected action:     action_route({intent})")
    print(f"[Backend] MongoDB query:       Executing Repository query for intent={intent} with entities={entities}")

    # ── Step 2: Route to the correct service via ActionRouter ──
    service_result = action_route(intent_result)

    # ── Step 3: Build response via ResponseEngine ──
    built = build_response(intent, service_result, entities=entities, context=prev_context)

    response_payload = {
        "intent": intent,
        "response": built.get("response", ""),
        "data": built.get("data"),
        "confidence": intent_result.get("confidence", 0.0),
        "entities": entities,
        "source": intent_result.get("source", "unknown"),
    }

    # ── Step 4: Update Conversation Context ──
    context_updates = built.get("context_update", {})
    updated_context = conversation_manager.update_context(conversation_id, context_updates)

    # ── Debug Logging: Updated Context & Returned response ──
    print(f"[Backend] Updated Context:     lastDesignNo={updated_context.get('lastDesignNo')}, lastCustomer={updated_context.get('lastCustomer')}, lastInvoice={updated_context.get('lastInvoiceNo')}, lastIntent={updated_context.get('lastIntent')}")
    print(f"[Backend] Returned response:   \"{response_payload.get('response')[:80]}...\" (has_data: {response_payload.get('data') is not None})")
    print(f"[Backend] ==================================================\n")

    # Store assistant response in history
    conversation_manager.add_message(
        conversation_id,
        "assistant",
        response_payload.get("response", ""),
        intent=intent,
    )

    return success_response(response_payload, "Chat processed successfully")

# ─── Diagnostics ─────────────────────────────────────────

@bp.route('/health', methods=['GET'])
def get_health():
    from datetime import datetime
    return jsonify({
        "status": "healthy",
        "database": "connected",
        "services": {
            "repository": True,
            "workflow": True,
            "conversation": True
        },
        "timestamp": datetime.now().isoformat()
    })

@bp.route('/test', methods=['GET'])
def get_test_responses():
    """Returns sample responses from every service without requiring a seeded database."""
    return jsonify({
        "order_list": order_service.get_all_orders(),
        "order_workflow": order_service.get_order("SAMPLE-123"),
        "production": production_service.get_summary(),
        "quality": quality_service.get_pending_qc(),
        "packing": packing_service.get_packing_status(),
        "dispatch": dispatch_service.get_dispatch_status(),
        "invoice": document_service.search_invoice("INV-999"),
        "looms_running": loom_service.get_running_looms(),
        "looms_idle": loom_service.get_idle_looms(),
        "workflow": workflow_service.get_workflow()
    })

# ─── Orders ──────────────────────────────────────────────

@bp.route('/orders', methods=['GET'])
def get_all_orders():
    customer = request.args.get('customer')
    if customer:
        data = order_service.get_orders_by_customer(customer)
        return success_response(data, f"Orders for customer {customer} retrieved successfully")
    data = order_service.get_all_orders()
    return success_response(data, "All orders retrieved successfully")

@bp.route('/orders/count', methods=['GET'])
def get_order_count():
    customer = request.args.get('customer')
    if not customer:
        data = order_service.get_all_orders()
        return success_response({"count": data["totalCount"], "message": f"There are {data['totalCount']} order(s) in total."}, "Order count retrieved")
    data = order_service.get_order_count_by_customer(customer)
    return success_response(data, f"Order count for {customer} retrieved")

@bp.route('/orders/<design_no>', methods=['GET'])
def get_order(design_no):
    if design_no in ['pending', 'completed', 'count']:
        if design_no == 'pending':
            data = order_service.get_pending_orders()
            return success_response(data, "Pending orders retrieved successfully")
        elif design_no == 'completed':
            data = order_service.get_completed_orders()
            return success_response(data, "Completed orders retrieved successfully")
        elif design_no == 'count':
            return get_order_count()
            
    data = order_service.get_order(design_no)
    return success_response(data, f"Design No. {design_no} retrieved successfully")

@bp.route('/production/summary', methods=['GET'])
def get_production_summary():
    data = production_service.get_summary()
    return success_response(data, "Production summary retrieved successfully")

@bp.route('/production/<design_no>', methods=['GET'])
def get_production_for_design(design_no):
    data = production_service.get_production_by_design_no(design_no)
    return success_response(data, f"Production for Design No. {design_no} retrieved successfully")

@bp.route('/quality/pending', methods=['GET'])
def get_quality_pending():
    data = quality_service.get_pending_qc()
    return success_response(data, "Pending QC retrieved successfully")

@bp.route('/packing/status', methods=['GET'])
def get_packing_status():
    data = packing_service.get_packing_status()
    return success_response(data, "Packing status retrieved successfully")

@bp.route('/dispatch/status', methods=['GET'])
def get_dispatch_status():
    data = dispatch_service.get_dispatch_status()
    return success_response(data, "Dispatch status retrieved successfully")

@bp.route('/invoices/<invoice_number>', methods=['GET'])
def search_invoice(invoice_number):
    data = document_service.search_invoice(invoice_number)
    return success_response(data, f"Invoice {invoice_number} retrieved successfully")

@bp.route('/challans/<challan_number>', methods=['GET'])
def search_challan(challan_number):
    data = document_service.search_delivery_challan(challan_number)
    return success_response(data, f"Challan {challan_number} retrieved successfully")

@bp.route('/yarn-returns/<reference_number>', methods=['GET'])
def search_yarn_return(reference_number):
    data = document_service.search_yarn_return(reference_number)
    return success_response(data, f"Yarn return {reference_number} retrieved successfully")

@bp.route('/purchase-orders/<po_number>', methods=['GET'])
def search_purchase_order(po_number):
    data = document_service.search_purchase_order(po_number)
    return success_response(data, f"Purchase order {po_number} retrieved successfully")

@bp.route('/looms/<status>', methods=['GET'])
def get_looms(status):
    if status == 'running':
        data = loom_service.get_running_looms()
        return success_response(data, "Running looms retrieved successfully")
    elif status == 'idle':
        data = loom_service.get_idle_looms()
        return success_response(data, "Idle looms retrieved successfully")
    return jsonify({"success": False, "message": "Invalid loom status"}), 400

@bp.route('/workflow', methods=['GET'])
def get_workflow_general():
    data = workflow_service.get_workflow()
    return success_response(data, "General workflow retrieved successfully")

@bp.route('/workflow/<design_no>', methods=['GET'])
def get_workflow_order(design_no):
    data = workflow_service.get_workflow(design_no)
    return success_response(data, f"Workflow for Design No. {design_no} retrieved successfully")
