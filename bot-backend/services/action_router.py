"""
ActionRouter — Routes structured intent JSON to the correct service functions.

Receives the output from the local intent detector
and calls the appropriate service to fetch data from MongoDB via the Repository.

Does NOT generate user-facing text — that is ResponseEngine's job.
Does NOT access MongoDB directly — it delegates to service modules.
"""

from services import (
    order_service,
    production_service,
    quality_service,
    packing_service,
    dispatch_service,
    document_service,
    loom_service,
    workflow_service,
)


def route(intent_result):
    """
    Route a structured intent to the correct service function.

    Args:
        intent_result: dict with keys "intent", "entities", "confidence"

    Returns:
        dict: The service data to be formatted by the ResponseEngine.
              Returns None for intents that don't require a DB lookup (HELP, UNKNOWN).
    """
    intent = intent_result.get("intent", "UNKNOWN")
    entities = intent_result.get("entities", {})

    # ── Order intents ────────────────────────────────────────

    if intent == "TRACK_ORDER":
        design_no = entities.get("designNo")
        if design_no:
            return {
                "source_intent": intent,
                "data": order_service.get_order(design_no),
            }
        return {
            "source_intent": intent,
            "data": {
                "type": "error",
                "message": "Please specify a Design No. to track (e.g. 'Track E1-D01').",
            },
        }

    if intent == "LIST_ALL_ORDERS":
        return {
            "source_intent": intent,
            "data": order_service.get_all_orders(),
        }

    if intent == "CUSTOMER_ORDERS":
        customer = entities.get("customer")
        if customer:
            return {
                "source_intent": intent,
                "data": order_service.get_orders_by_customer(customer),
            }
        return {
            "source_intent": intent,
            "data": {
                "type": "error",
                "message": "Please specify a customer name (e.g. 'Show Export-1 orders').",
            },
        }

    if intent == "GET_CUSTOMER":
        design_no = entities.get("designNo")
        if design_no:
            # Reuse the order tracker — it includes the customer name
            return {
                "source_intent": intent,
                "data": order_service.get_order(design_no),
            }
        return {
            "source_intent": intent,
            "data": {
                "type": "error",
                "message": "Please specify a Design No. to look up the customer.",
            },
        }

    # ── Production ───────────────────────────────────────────

    if intent == "TODAYS_PRODUCTION":
        design_no = entities.get("designNo")
        if design_no:
            return {
                "source_intent": intent,
                "data": production_service.get_production_by_design_no(design_no),
            }
        return {
            "source_intent": intent,
            "data": production_service.get_summary(),
        }

    # ── Quality ──────────────────────────────────────────────

    if intent == "PENDING_QC":
        return {
            "source_intent": intent,
            "data": quality_service.get_pending_qc(),
        }

    # ── Documents ────────────────────────────────────────────

    if intent == "SEARCH_INVOICE":
        invoice_no = entities.get("invoiceNo")
        design_no = entities.get("designNo")
        if invoice_no:
            return {
                "source_intent": intent,
                "data": document_service.search_invoice(invoice_no),
            }
        elif design_no:
            return {
                "source_intent": intent,
                "data": document_service.search_invoice_by_design(design_no),
            }
        return {
            "source_intent": intent,
            "data": {
                "type": "error",
                "message": "Please specify an invoice number (e.g. 'Search Invoice INV101') or track a Design No. first.",
            },
        }

    if intent == "SEARCH_CHALLAN":
        challan_no = entities.get("challanNo")
        design_no = entities.get("designNo")
        if challan_no:
            return {
                "source_intent": intent,
                "data": document_service.search_delivery_challan(challan_no),
            }
        elif design_no:
            return {
                "source_intent": intent,
                "data": document_service.search_delivery_challan_by_design(design_no),
            }
        return {
            "source_intent": intent,
            "data": {
                "type": "error",
                "message": "Please specify a challan number (e.g. 'Search Challan DC101') or track a Design No. first.",
            },
        }

    if intent == "RESET_CONTEXT":
        return {
            "source_intent": intent,
            "data": {
                "type": "reset",
                "message": "Conversation context has been reset. What would you like to know?",
            },
        }

    if intent == "WORKFLOW_HELP":
        return {"source_intent": intent, "data": workflow_service.get_workflow()}

    if intent == "DISPATCH_STATUS":
        return {"source_intent": intent, "data": dispatch_service.get_dispatch_status()}

    if intent == "PACKING_STATUS":
        return {"source_intent": intent, "data": packing_service.get_packing_status()}

    if intent == "SEARCH_YARN_RETURN":
        yarn_return_no = entities.get("yarnReturnNo")
        if yarn_return_no:
            return {
                "source_intent": intent,
                "data": document_service.search_yarn_return(yarn_return_no),
            }
        # List recent yarn returns if no specific slip number given
        return {
            "source_intent": intent,
            "data": document_service.search_yarn_return(""),
        }

    if intent == "SEARCH_PURCHASE_ORDER":
        po_no = entities.get("purchaseOrderNo")
        if po_no:
            return {
                "source_intent": intent,
                "data": document_service.search_purchase_order(po_no),
            }
        return {
            "source_intent": intent,
            "data": {
                "type": "error",
                "message": "Please specify a PO number (e.g. 'Search PO PO101').",
            },
        }

    # ── Looms ────────────────────────────────────────────────

    if intent == "RUNNING_LOOMS":
        return {
            "source_intent": intent,
            "data": loom_service.get_running_looms(),
        }

    if intent == "IDLE_LOOMS":
        return {
            "source_intent": intent,
            "data": loom_service.get_idle_looms(),
        }

    # ── Help ─────────────────────────────────────────────────

    if intent == "HELP":
        return {
            "source_intent": intent,
            "data": {
                "type": "help_card",
                "message": (
                    "I can help you with:\n"
                    "• Track Design No. — Check order workflow and progress\n"
                    "• List All Orders — View all current orders\n"
                    "• Customer Orders — Filter orders by customer name\n"
                    "• Today's Production — View daily production summary\n"
                    "• Pending QC — Orders awaiting quality check\n"
                    "• Search Invoice — Look up invoice details\n"
                    "• Search Challan — Find delivery challan information\n"
                    "• Search Yarn Return — Yarn return slip details\n"
                    "• Search Purchase Order — PO details\n"
                    "• Running Looms — Check loom utilization\n"
                    "• Idle Looms — View idle looms\n"
                ),
            },
        }

    # ── Unknown / fallback ───────────────────────────────────

    return {
        "source_intent": "UNKNOWN",
        "data": {
            "type": "unknown",
            "message": (
                "I'm not sure what you're asking. You can try:\n"
                "• 'Track E1-D01'\n"
                "• 'List all orders'\n"
                "• 'Show Export-1 orders'\n"
                "• 'Today's production'\n"
                "• 'Pending QC'\n"
                "• 'Search Invoice INV101'\n"
                "• 'Running looms'\n"
            ),
        },
    }
