from database.repository import Repository

WORKFLOW_STAGES = [
    "Customer Order Received",
    "Purchase Order Received",
    "Order Verification",
    "Production Planning",
    "Warp Beam Received",
    "Warp Beam Inspection",
    "Loom Preparation",
    "Weaving",
    "In-Process Quality Inspection",
    "Grey Fabric Rolling",
    "Final Quality Inspection",
    "Packing",
    "Billing",
    "Dispatch"
]

def analyze_workflow(order, completed_mtr=None):
    """
    Given an order document, determines the workflow stage breakdown.
    Future implementation: Query actual production/QC records to determine stages.
    """
    order_mtr = order.get("orderMtr", 0) or 0
    # Production records are the source of truth for completed metres.  warpMtr
    # is an order-planning field and must not be presented as production.
    if completed_mtr is None:
        completed_mtr = Repository.get_production_totals_by_design_no(
            [order.get("designNo")]
        ).get(order.get("designNo"), 0)
    
    if order_mtr and order_mtr > 0:
        completion_pct = int((completed_mtr / order_mtr) * 100)
    else:
        completion_pct = 0
        
    # Temporary rules-based stage determination (to be replaced with DB queries)
    if completion_pct == 100:
        current_stage = "Dispatch"
    elif completion_pct > 80:
        current_stage = "Final Quality Inspection"
    elif completion_pct > 50:
        current_stage = "Weaving"
    elif completion_pct > 0:
        current_stage = "Loom Preparation"
    else:
        current_stage = "Order Verification"
        
    try:
        current_idx = WORKFLOW_STAGES.index(current_stage)
    except ValueError:
        current_idx = 0
        
    completed_stages = WORKFLOW_STAGES[:current_idx]
    remaining_stages = WORKFLOW_STAGES[current_idx + 1:]
    
    next_stage = remaining_stages[0] if remaining_stages else None
    previous_stage = completed_stages[-1] if completed_stages else None

    return {
        "currentStage": current_stage,
        "completedStages": completed_stages,
        "remainingStages": remaining_stages,
        "completionPercentage": completion_pct,
        "nextStage": next_stage,
        "previousStage": previous_stage,
        "completedMtr": completed_mtr,
        "orderMtr": order_mtr
    }

def get_workflow(design_no=None):
    """
    Returns the workflow UI card for the chatbot.
    """
    if not design_no:
        # Generic workflow mapping
        steps = [{"label": stage, "status": "info"} for stage in WORKFLOW_STAGES]
        return {
            "type": "workflow_card",
            "designNo": None,
            "customer": None,
            "steps": steps
        }
        
    from services.order_service import get_order
    return get_order(design_no)
