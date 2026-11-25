from database.repository import Repository

def get_dispatch_status():
    deliveries = Repository.get_deliveries()
    
    items = []
    ready = 0
    in_transit = 0
    delivered = 0
    
    for delivery in deliveries:
        customer = Repository.get_customer(delivery.get("customerId"))
        customer_name = customer.get("buyerName", "Unknown") if customer else "Unknown"
        
        status = delivery.get("status", "Unknown")
        if status.lower() == "ready":
            ready += 1
        elif status.lower() == "dispatched":
            in_transit += 1
        elif status.lower() == "delivered":
            delivered += 1
            
        items.append({
            "orderId": delivery.get("dcNo", "Unknown"), # We use dcNo since we don't have direct order string
            "customer": customer_name,
            "meters": delivery.get("totalMeters", 0),
            "status": status,
            "vehicle": delivery.get("vehicleNo", "Unknown"),
            "dispatchDate": delivery.get("date", "N/A")
        })
        
    return {
        "type": "dispatch_card",
        "readyToDispatch": ready,
        "inTransit": in_transit,
        "deliveredToday": delivered,
        "items": items
    }
