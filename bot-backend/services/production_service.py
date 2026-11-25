from database.repository import Repository
from datetime import datetime

def get_summary():
    productions = Repository.get_productions()
    
    # Filter for today's productions (simplification for the demo)
    # In reality, you'd filter by the actual date
    today = datetime.now()
    
    total_meters = 0
    active_looms = set()
    items = []
    
    for prod in productions:
        # Assuming we just sum up everything for the dashboard if it's a recent record
        meters = prod.get("todayMtrs", 0)
        total_meters += meters
        
        loom_no = prod.get("loomNo", "Unknown")
        active_looms.add(loom_no)
        
        items.append({
            "designNo": prod.get("designNo", "Unknown"),
            "loomNo": loom_no,
            "meters": meters,
            "status": "Running" if meters > 0 else "Idle"
        })
        
    return {
        "type": "production_card",
        "date": today.strftime("%d %b %Y"),
        "totalMeters": total_meters,
        "activeLooms": len(active_looms),
        "idleLooms": 20 - len(active_looms) if len(active_looms) < 20 else 0, # Assuming 20 looms total
        "efficiency": round((len(active_looms) / 20) * 100, 1) if len(active_looms) > 0 else 0,
        "items": items[:5] # Return top 5 for the card
    }

def get_production_by_design_no(design_no):
    """Get production data for a specific Design No."""
    productions = Repository.get_productions_by_design_no(design_no)

    if not productions:
        return {
            "type": "production_card",
            "designNo": design_no,
            "totalMeters": 0,
            "items": [],
            "message": f"No production records found for Design No. {design_no}."
        }

    # Daily records are authoritative.  Do not rely on the denormalised
    # totalMtrs value, which may be stale on older records.
    total_meters = sum(p.get("todayMtrs", 0) or 0 for p in productions)

    items = []
    for prod in productions[:10]:
        items.append({
            "designNo": prod.get("designNo", "Unknown"),
            "loomNo": prod.get("loomNo", "Unknown"),
            "meters": prod.get("todayMtrs", 0),
            "totalMtrs": prod.get("totalMtrs", 0),
            "date": str(prod.get("date", ""))[:10],
            "status": "Running" if prod.get("todayMtrs", 0) > 0 else "Idle"
        })

    return {
        "type": "production_card",
        "designNo": design_no,
        "totalMeters": total_meters,
        "items": items
    }
