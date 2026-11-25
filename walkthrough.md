# WeaveBot — Implementation Walkthrough

Enterprise AI assistant panel integrated into the Textile Weaving Mill Progress Management System.

---

## Architecture (Workflow Engine)

The system now operates a centralized Workflow Engine, completely eliminating duplicated logic and strictly managing production tracking.

```mermaid
graph TD
    A["Raw MongoDB Document"] --> B["Repository"]
    B -->|"{ order }"| C["Order Service"]
    B -->|"{ order }"| D["Quality Service"]
    B -->|"{ order }"| E["Packing Service"]
    
    C --> F["Workflow Engine (workflow_service.py)"]
    D --> F
    E --> F
    
    F -->|"{ currentStage, nextStage, completionPercentage }"| C
    F -->|"{ currentStage, nextStage, completionPercentage }"| D
    F -->|"{ currentStage, nextStage, completionPercentage }"| E
    
    C --> G["JSON Response Wrapper"]
```

---

## 1. Centralized Engine (`workflow_service.py`)
Created a dedicated module to track the 14 standard mill workflow steps (from *Customer Order Received* to *Dispatch*). 
- Exposes an `analyze_workflow(order)` method that receives a raw MongoDB document and calculates the production progress safely.
- Returns a rich diagnostic object detailing the `currentStage`, `completedStages`, `remainingStages`, `completionPercentage`, `nextStage`, and `previousStage`.
- Designed specifically to be upgraded later when physical machine sensors or ERP checkpoints populate the DB.

## 2. Service Refactoring
Strictly removed the local `_calculate_order_progress` method from `order_service.py`. 
- **`order_service.py`**: Now delegates entirely to `analyze_workflow`.
- **`quality_service.py`**: Defers to the engine to determine if an order has reached `"In-Process Quality Inspection"` or `"Final Quality Inspection"`.
- **`packing_service.py`**: Defers to the engine to determine if an order has reached the `"Packing"` threshold.

## Verification
- Hot-reloaded the Flask Microservice.
- Confirmed the API still successfully returns the expected JSON data payloads (`GET /api/bot/orders`).
- Fully honored the strict architectural rule: the `repository.py` layer was untouched and contains zero business logic, solely passing raw JSON queries to the services.
