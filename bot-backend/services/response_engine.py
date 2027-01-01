"""
ResponseEngine — Formats the data returned from business services into the final chat response:
{
    "intent": str,
    "response": str,       # Human-readable markdown text for the bubble
    "data": dict | None,   # Structured card data for WorkflowCard UI
    "context_update": dict # Context updates to store in ConversationService
}
"""


def build_response(intent, service_data, entities=None, context=None):
    """
    Format service data into human-readable text and UI card data,
    and compute lightweight conversation context updates.
    """
    if context is None:
        context = {}
    if entities is None:
        entities = {}

    data = (
        service_data.get("data")
        if isinstance(service_data, dict) and "data" in service_data
        else service_data
    )

    if isinstance(data, dict) and data.get("type") == "error":
        return {
            "intent": intent,
            "response": data["message"],
            "data": None,
            "context_update": {"last_intent": intent},
        }

    if intent == "RESET_CONTEXT":
        return {
            "intent": intent,
            "response": "Conversation context has been reset. What would you like to know?",
            "data": None,
            "context_update": {
                "reset": True,
            },
        }

    if intent == "LIST_ALL_ORDERS":
        total = data.get("totalCount", 0) if isinstance(data, dict) else 0
        items = data.get("items", []) if isinstance(data, dict) else []
        order_list = [item.get("designNo") for item in items if item.get("designNo")]
        if total > 0:
            return {
                "intent": intent,
                "response": f"Here are all current orders ({total}):",
                "data": data,
                "context_update": {
                    "last_intent": intent,
                    "last_response_type": "order_list_card",
                    "last_order_list": order_list,
                    "last_design_no": order_list[0] if order_list else None,
                },
            }
        return {
            "intent": intent,
            "response": "No orders found.",
            "data": None,
            "context_update": {"last_intent": intent},
        }

    if intent == "TRACK_ORDER":
        if isinstance(data, dict) and (
            data.get("type") == "not_found" or data.get("type") == "error"
        ):
            msg = data.get("message") or f"No order found for Design No. {entities.get('designNo', 'specified')}"
            return {
                "intent": intent,
                "response": msg,
                "data": None,
                "context_update": {
                    "last_intent": intent,
                    "last_design_no": entities.get("designNo"),
                },
            }
        design_no = (
            data.get("designNo")
            if isinstance(data, dict) and data.get("designNo")
            else entities.get("designNo", "specified")
        )
        customer = data.get("customer") if isinstance(data, dict) else None
        return {
            "intent": intent,
            "response": f"Here's the current status for **Design No. {design_no}**:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "workflow_card",
                "last_design_no": design_no,
                "last_customer": customer if customer and customer != "Unknown" else None,
            },
        }

    if intent == "GET_CUSTOMER":
        if isinstance(data, dict) and (
            data.get("type") == "not_found" or data.get("type") == "error"
        ):
            msg = data.get("message") or f"No order found for Design No. {entities.get('designNo', 'specified')}"
            return {
                "intent": intent,
                "response": msg,
                "data": None,
                "context_update": {
                    "last_intent": intent,
                    "last_design_no": entities.get("designNo"),
                },
            }
        design_no = (
            data.get("designNo")
            if isinstance(data, dict) and data.get("designNo")
            else entities.get("designNo", "specified")
        )
        customer = (
            data.get("customer", "Unknown") if isinstance(data, dict) else "Unknown"
        )
        return {
            "intent": intent,
            "response": f"The customer for Design No. **{design_no}** is **{customer}**.",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "workflow_card",
                "last_design_no": design_no,
                "last_customer": customer if customer != "Unknown" else None,
            },
        }

    if intent == "CUSTOMER_ORDERS":
        if isinstance(data, dict):
            total = data.get("totalCount", 0)
            title = data.get("cardTitle", "")
            cust_name = (
                title.replace("Orders for ", "")
                if title
                else entities.get("customer", "customer")
            )
            items = data.get("items", [])
            order_list = [item.get("designNo") for item in items if item.get("designNo")]
            if total == 0 or (data.get("message") and total == 0):
                msg = data.get("message") or f"No orders found for customer {cust_name}."
                return {
                    "intent": intent,
                    "response": msg,
                    "data": None,
                    "context_update": {
                        "last_intent": intent,
                        "last_customer": cust_name,
                    },
                }
            return {
                "intent": intent,
                "response": f"Found {total} order(s) for **{cust_name}**:",
                "data": data,
                "context_update": {
                    "last_intent": intent,
                    "last_response_type": "order_list_card",
                    "last_customer": cust_name,
                    "last_order_list": order_list,
                    "last_design_no": order_list[0] if order_list else None,
                },
            }
        return {
            "intent": intent,
            "response": "No orders found for this customer.",
            "data": None,
            "context_update": {"last_intent": intent},
        }

    if intent == "TODAYS_PRODUCTION":
        if isinstance(data, dict) and data.get("designNo"):
            return {
                "intent": intent,
                "response": f"Production status for **Design No. {data.get('designNo')}**:",
                "data": data,
                "context_update": {
                    "last_intent": intent,
                    "last_response_type": "production_card",
                    "last_design_no": data.get("designNo"),
                },
            }
        return {
            "intent": intent,
            "response": "Here's today's production summary:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "production_card",
            },
        }

    if intent == "PENDING_QC":
        return {
            "intent": intent,
            "response": "The following orders are pending quality check:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "quality_card",
            },
        }

    if intent == "PACKING_STATUS":
        return {
            "intent": intent,
            "response": "Current packing status overview:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "order_list_card",
            },
        }

    if intent == "DISPATCH_STATUS":
        return {
            "intent": intent,
            "response": "Current dispatch status overview:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "dispatch_card",
            },
        }

    if intent == "SEARCH_INVOICE":
        inv_id = (
            data.get("invoiceId")
            if isinstance(data, dict)
            else entities.get("invoiceNo", "")
        )
        customer = data.get("customer") if isinstance(data, dict) else None
        design_no = data.get("designNo") if isinstance(data, dict) else entities.get("designNo")
        return {
            "intent": intent,
            "response": f"Invoice **{inv_id}** details:" if inv_id and inv_id != "N/A" else (
                data.get("status") if isinstance(data, dict) and data.get("status") else "Invoice details:"
            ),
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "invoice_card",
                "last_invoice_no": inv_id if inv_id and inv_id != "N/A" else None,
                "last_customer": customer if customer and customer != "Not Found" else None,
                "last_design_no": design_no if design_no and design_no != "N/A" else None,
            },
        }

    if intent == "SEARCH_CHALLAN":
        doc_id = (
            data.get("documentId")
            if isinstance(data, dict)
            else entities.get("challanNo", "")
        )
        customer = data.get("customer") if isinstance(data, dict) else None
        design_no = data.get("designNo") if isinstance(data, dict) else entities.get("designNo")
        return {
            "intent": intent,
            "response": f"Delivery Challan **{doc_id}** details:" if doc_id and doc_id != "N/A" else (
                data.get("status") if isinstance(data, dict) and data.get("status") else "Delivery Challan details:"
            ),
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "document_card",
                "last_challan_no": doc_id if doc_id and doc_id != "N/A" else None,
                "last_customer": customer if customer and customer != "Not Found" else None,
                "last_design_no": design_no if design_no and design_no != "N/A" else None,
            },
        }

    if intent == "SEARCH_YARN_RETURN":
        return {
            "intent": intent,
            "response": "Recent yarn return slips:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "document_card",
            },
        }

    if intent == "SEARCH_PURCHASE_ORDER":
        doc_id = (
            data.get("documentId")
            if isinstance(data, dict)
            else entities.get("purchaseOrderNo", "")
        )
        return {
            "intent": intent,
            "response": f"Purchase Order **{doc_id}** details:" if doc_id and doc_id != "N/A" else "Purchase Order details:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "document_card",
                "last_purchase_order": doc_id if doc_id and doc_id != "N/A" else None,
            },
        }

    if intent == "RUNNING_LOOMS":
        return {
            "intent": intent,
            "response": "Current loom status:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "production_card",
            },
        }

    if intent == "IDLE_LOOMS":
        return {
            "intent": intent,
            "response": "Currently idle looms:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "production_card",
            },
        }

    if intent == "WORKFLOW_HELP":
        return {
            "intent": intent,
            "response": "Here is the standard weaving production workflow:",
            "data": data,
            "context_update": {
                "last_intent": intent,
                "last_response_type": "workflow_card",
            },
        }

    if intent == "HELP":
        msg = (
            "Here's what I can help you with:\n\n"
            "• **Track Design No.** — Check order workflow and progress\n"
            "• **List All Orders** — View all current orders\n"
            "• **Customer Orders** — Filter orders by customer name\n"
            "• **Today's Production** — View daily production summary\n"
            "• **Pending QC** — Orders awaiting quality check\n"
            "• **Dispatch Status** — Shipping and delivery overview\n"
            "• **Search Invoice** — Look up invoice details\n"
            "• **Search Delivery Challan** — Find challan information\n"
            "• **Packing Status** — View packing progress\n"
            "• **Running Looms** — Check loom utilization\n"
            "• **Yarn Return Slip** — Recent yarn returns\n"
            "• **Search Purchase Order** — PO details\n\n"
            "Just type your question or use the quick actions below."
        )
        return {
            "intent": intent,
            "response": msg,
            "data": None,
            "context_update": {"last_intent": intent},
        }

    # UNKNOWN / default
    msg = (
        "I understand you're asking about something related to mill operations. Could you be more specific? You can try:\n\n"
        "• \"Track Design No. D1001\"\n"
        "• \"List all orders\"\n"
        "• \"Show orders from Export-1\"\n"
        "• \"Today's production\"\n"
        "• \"Pending QC\"\n"
        "• \"Search Invoice INV1054\"\n\n"
        "Or tap one of the quick actions below for common tasks."
    )
    return {
        "intent": "UNKNOWN",
        "response": msg,
        "data": None,
        "context_update": {"last_intent": "UNKNOWN"},
    }
