from database.repository import Repository

def get_running_looms():
    productions = Repository.get_productions()
    
    # Very basic simulation of current running looms based on recent productions
    # In reality, this requires a specific active session flag in DB
    items = []
    loom_set = set()
    
    for prod in productions:
        loom_no = prod.get("loomNo")
        if loom_no and loom_no not in loom_set and prod.get("todayMtrs", 0) > 0:
            loom_set.add(loom_no)
            items.append({
                "loomNo": loom_no,
                "designNo": prod.get("designNo", "Unknown"),
                "status": "Running",
                "speed": "220 RPM", # Calculated or fetched from sensor DB
                "meters": prod.get("todayMtrs", 0)
            })
            
    active_count = len(items)
    
    return {
        "type": "production_card",
        "activeLooms": active_count,
        "idleLooms": max(0, 20 - active_count),
        "totalLooms": 20,
        "efficiency": round((active_count / 20) * 100, 1) if active_count > 0 else 0,
        "items": items
    }

def get_idle_looms():
    # If a loom isn't in running, it's idle. Since we don't have a master loom table in MongoDB 
    # based on the models, we simulate the difference.
    running_data = get_running_looms()
    active_looms = [item["loomNo"] for item in running_data["items"]]
    
    # Assume looms are L-01 to L-20
    items = []
    for i in range(1, 21):
        loom_str = f"L-{i:02d}"
        if loom_str not in active_looms:
            items.append({
                "loomNo": loom_str,
                "designNo": "—",
                "status": "Idle",
                "speed": "—",
                "meters": 0
            })
            
    return {
        "type": "production_card",
        "activeLooms": running_data["activeLooms"],
        "idleLooms": running_data["idleLooms"],
        "totalLooms": 20,
        "efficiency": running_data["efficiency"],
        "items": items[:5] # Return top 5 idle
    }
