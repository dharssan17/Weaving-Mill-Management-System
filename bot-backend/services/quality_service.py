from database.repository import Repository
from services.order_service import _calculate_delay
from services.workflow_service import analyze_workflow

def get_pending_qc():
    orders = Repository.get_orders()
    items = []
    
    for order in orders:
        wf = analyze_workflow(order)
        delay_days = _calculate_delay(order)
        stage = wf['currentStage']
        
        if stage in ["In-Process Quality Inspection", "Final Quality Inspection"]:
            priority = "High" if delay_days > 0 else "Medium"
            
            items.append({
                "orderId": order.get("designNo", "Unknown"),
                "designNo": order.get("designNo", "Unknown"),
                "meters": wf['completedMtr'],
                "stage": stage,
                "priority": priority
            })
            
    return {
        "type": "quality_card",
        "totalPending": len(items),
        "items": items
    }
