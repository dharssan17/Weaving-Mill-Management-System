from database.repository import Repository
from datetime import datetime
from services.workflow_service import analyze_workflow

def _calculate_delay(order):
    delay_days = 0
    if order.get("date"):
        try:
            order_date = datetime.strptime(str(order["date"]).split(" ")[0], "%Y-%m-%d")
            elapsed = (datetime.now() - order_date).days
            if elapsed > 30:
                delay_days = elapsed - 30
        except:
            pass
    return delay_days

def _build_order_item(order, customer=None, completed_mtr=None):
    """Build a standardized order item dict for list responses."""
    if customer is None:
        customer = Repository.get_customer(order.get("customerId"))
    customer_name = customer.get("buyerName", "Unknown") if customer else "Unknown"

    wf = analyze_workflow(order, completed_mtr)
    delay_days = _calculate_delay(order)

    return {
        "designNo": order.get("designNo", "Unknown"),
        "customer": customer_name,
        "dueDate": "N/A",
        "delayDays": delay_days,
        "meters": f"{wf['completedMtr']}/{wf['orderMtr']}",
        "stage": wf['currentStage']
    }

def get_all_orders():
    orders = Repository.get_orders()
    customers = Repository.get_customers_by_ids(
        [order.get("customerId") for order in orders]
    )
    production_totals = Repository.get_production_totals_by_design_no(
        [order.get("designNo") for order in orders]
    )
    items = [
        _build_order_item(
            order,
            customers.get(str(order.get("customerId"))),
            production_totals.get(order.get("designNo"), 0),
        )
        for order in orders
    ]

    return {
        "type": "order_list_card",
        "cardTitle": "All Orders",
        "totalCount": len(items),
        "items": items
    }

def get_order(design_no):
    order = Repository.get_order_by_design_no(design_no)
    if not order and isinstance(design_no, str):
        order = Repository.get_order_by_design_no(design_no.lower()) or Repository.get_order_by_design_no(design_no.upper())

    if not order:
        return {
            "type": "not_found",
            "designNo": design_no,
            "message": f"No order found for Design No. {design_no}"
        }

    customer = Repository.get_customer(order.get("customerId"))
    customer_name = customer.get("buyerName", "Unknown") if customer else "Unknown"

    completed_mtr = Repository.get_production_totals_by_design_no(
        [order.get("designNo")]
    ).get(order.get("designNo"), 0)
    wf = analyze_workflow(order, completed_mtr)

    # Map engine stages to UI card steps
    steps = []

    for stage in wf['completedStages']:
        steps.append({"label": stage, "status": "completed"})

    steps.append({"label": wf['currentStage'], "status": "active" if wf['completionPercentage'] < 100 else "completed"})

    for stage in wf['remainingStages']:
        steps.append({"label": stage, "status": "pending"})

    return {
        "type": "workflow_card",
        "designNo": order.get("designNo"),
        "customer": customer_name,
        "orderMtr": wf['orderMtr'],
        "completedMtr": wf['completedMtr'],
        "completionPct": wf['completionPercentage'],
        "currentStage": wf['currentStage'],
        "nextStage": wf['nextStage'],
        "estimatedCompletion": "Calculated based on speed",
        "steps": steps
    }

def get_pending_orders():
    all_orders = get_all_orders()
    items = [item for item in all_orders["items"] if item["delayDays"] > 0 and item["stage"] != "Dispatch"]

    return {
        "type": "order_list_card",
        "cardTitle": "Delayed Orders",
        "totalCount": len(items),
        "items": items
    }

def get_completed_orders():
    all_orders = get_all_orders()
    items = [item for item in all_orders["items"] if item["stage"] == "Dispatch"]

    return {
        "type": "order_list_card",
        "cardTitle": "Completed Orders",
        "totalCount": len(items),
        "items": items
    }

def get_orders_by_customer(customer_name):
    """Get all orders filtered by customer name."""
    customer = Repository.get_customer_by_name(customer_name)

    if not customer:
        return {
            "type": "order_list_card",
            "cardTitle": f"Orders for {customer_name}",
            "totalCount": 0,
            "items": [],
            "message": f"No orders found for customer {customer_name}."
        }

    orders = Repository.get_orders_by_customer_id(customer.get("_id"))
    production_totals = Repository.get_production_totals_by_design_no(
        [order.get("designNo") for order in orders]
    )
    items = [
        _build_order_item(order, customer, production_totals.get(order.get("designNo"), 0))
        for order in orders
    ]

    return {
        "type": "order_list_card",
        "cardTitle": f"Orders for {customer.get('buyerName', customer_name)}",
        "totalCount": len(items),
        "items": items,
        "message": f"No orders found for customer {customer_name}." if len(items) == 0 else None
    }

def get_order_count_by_customer(customer_name):
    """Get the count of orders for a customer."""
    result = get_orders_by_customer(customer_name)
    return {
        "type": "count_card",
        "customer": customer_name,
        "count": result["totalCount"],
        "message": f"{customer_name} has {result['totalCount']} order(s)." if result["totalCount"] > 0 else f"No orders found for customer {customer_name}."
    }
