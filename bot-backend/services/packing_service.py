from database.repository import Repository
from services.order_service import _calculate_delay
from services.workflow_service import analyze_workflow

def get_packing_status():
    orders = Repository.get_orders()
    items = []
    
    for order in orders:
        wf = analyze_workflow(order)
        delay_days = _calculate_delay(order)
        completion_pct = wf['completionPercentage']
        
        if completion_pct >= 90 and completion_pct < 100:
            customer = Repository.get_customer(order.get("customerId"))
            customer_name = customer.get("buyerName", "Unknown") if customer else "Unknown"
            
            items.append({
                "orderId": order.get("designNo", "Unknown"),
                "designNo": order.get("designNo", "Unknown"),
                "customer": customer_name,
                "dueDate": "N/A",
                "delayDays": delay_days,
                "meters": f"{wf['completedMtr']}/{wf['orderMtr']}",
                "stage": "Packing"
            })
            
    return {
        "type": "order_list_card",
        "cardTitle": "Packing Status",
        "totalCount": len(items),
        "items": items
    }
