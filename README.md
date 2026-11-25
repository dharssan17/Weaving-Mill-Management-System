# Weaving Mill Management System & WeaveBot AI Assistant

> **Document Purpose**: This README serves as both the primary repository documentation and a complete knowledge/context reference for generating formal project documents (SRS, Architecture/HLD/LLD, API Reference, Database Design, User Manual, and Project Reports). Every module, schema, endpoint, file path, and integration detail below reflects the current codebase.

---

## 1. Project Overview

The **Weaving Mill Management System** is a full-stack ERP web application built for textile weaving mill operations (branded in print/PDF templates as **SELLIAMMAN TEXTILES**). It manages the complete mill lifecycle—from customer onboarding and fabric order specifications to daily loom production tracking, fabric delivery slips, GST tax invoicing, yarn procurement/returns, executive analytics, and an integrated AI assistant (**WeaveBot**).

### System Components

The repository is organized into three independent runtime services sharing a single MongoDB database (`weaving_mill_db`):

1. **`frontend/` — React 18 SPA (Port `3000`)**: Bootstrap 5 UI with role-aware views, Recharts analytics dashboard, A4 Tax Invoice & Delivery Slip print/PDF generation, and the slide-out **WeaveBot** chat panel.
2. **`backend/` — Node.js / Express REST API (Port `5000`)**: Core transactional ERP backend with Mongoose ODM, JWT authentication, and Role-Based Access Control (RBAC).
3. **`bot-backend/` — Python / Flask Microservice (Port `5001`)**: Dedicated **WeaveBot** AI assistant API powered by Groq LLM intent parsing, in-memory multi-turn conversation context, a 14-stage weaving workflow engine, rule-based fallback, and direct PyMongo read access.

---

## 2. High-Level Architecture

```text
┌───────────────────────────────────────────────────────────────────────────┐
│                         React Frontend (:3000)                            │
│  ERP Pages (Dashboard, Orders, Production, Delivery, Billing, Yarn, etc.) │
│  WeaveBot Panel (chatService.js -> ApiService.js)                         │
└───────────────┬───────────────────────────────────┬───────────────────────┘
                │ HTTP + JWT (/api/*)               │ HTTP (/api/bot/*)
                ▼                                   ▼
┌───────────────────────────────┐   ┌───────────────────────────────────────┐
│  Node.js / Express (:5000)    │   │  Python / Flask Microservice (:5001)  │
│  - Auth & RBAC (JWT + bcrypt) │   │  - POST /api/bot/chat                 │
│  - CRUD Controllers           │   │  - LLMService (Groq) + Fallback Rules │
│  - Mongoose Models & Hooks    │   │  - ConversationService (Memory)       │
│  - Server Entry: server.js    │   │  - ActionRouter & ResponseEngine      │
└───────────────┬───────────────┘   │  - 14-Stage Workflow Engine           │
                │                   │  - Repository (PyMongo Read Layer)    │
                │                   └───────────────────┬───────────────────┘
                │                                       │
                └───────────────┬───────────────────────┘
                                ▼
                ┌───────────────────────────────┐
                │   MongoDB (weaving_mill_db)   │
                │   Local or MongoDB Atlas      │
                └───────────────────────────────┘
```

### Key Architectural Principles

- **Database as Single Source of Truth**: In WeaveBot, the LLM (`LLMService`) **only** performs structured intent and entity extraction (returning JSON). It never fabricates or answers operational metrics directly—all data comes from MongoDB via `Repository` and the service layer.
- **Microservice Isolation**: AI/NLP dependencies (`groq`, Python, Flask) are isolated in `bot-backend/` on port `5001`, separate from the core transactional Node.js ERP backend on port `5000`.
- **Resilient Intent Pipeline**: If `GROQ_API_KEY` is missing, times out (`10s`), or returns unparseable output, `LLMService.detect_intent()` transparently falls back to deterministic regex rules in `bot-backend/services/intent_service.py`.

---

## 3. Tech Stack

| Layer | Technologies & Libraries |
| :--- | :--- |
| **Frontend** | React `18.2.0`, React Router DOM `6.20.1`, React Bootstrap `2.9.1`, Bootstrap `5.3.2`, Axios `1.6.2`, Recharts `3.8.1`, Lucide React `0.577.0`, `html2pdf.js` `0.14.0`, `jspdf` `2.5.2`, Create React App (`react-scripts` `5.0.1`) |
| **Core Backend** | Node.js, Express `4.18.2`, Mongoose `8.0.3`, `jsonwebtoken` `9.0.2`, `bcryptjs` `2.4.3`, `cors` `2.8.5`, `dotenv` `16.3.1`, `nodemon` `3.0.2` |
| **Bot Backend** | Python 3.12, Flask `3.0.3`, Flask-Cors `4.0.0`, PyMongo `4.6.3`, `groq>=0.11.0`, `python-dotenv` `1.0.1`, Gunicorn `22.0.0` |
| **Database** | MongoDB (`weaving_mill_db` via Mongoose in `backend/` and PyMongo in `bot-backend/`) |
| **LLM Provider** | Groq Cloud API (default model `qwen/qwen3.6-27b`, configurable via `GROQ_MODEL`) |

---

## 4. Repository Directory Structure

```text
consults/
├── README.md                              # Complete project documentation & context
├── walkthrough.md                         # WeaveBot workflow engine notes
├── walkthrough1, 2, 3, 5                  # Historical WeaveBot refactoring walkthroughs
│
├── backend/                               # Node.js + Express ERP API (Port 5000)
│   ├── server.js                          # Express entrypoint, middleware, route mounting
│   ├── package.json
│   ├── .env.example                       # Template for PORT, MONGODB_URI, JWT_SECRET, NODE_ENV
│   ├── test-connection.js                 # Standalone MongoDB connectivity check
│   ├── config/
│   │   └── database.js                    # Mongoose connection setup & diagnostics
│   ├── middleware/
│   │   └── auth.js                        # JWT `protect` & role-based `authorize(...roles)`
│   ├── models/
│   │   ├── User.js                        # Auth users (admin, data_entry)
│   │   ├── Customer.js                    # Buyer master
│   │   ├── Order.js                       # Fabric orders & weaving specs (keyed by designNo)
│   │   ├── Production.js                  # Daily loom production entries + totalMtrs hooks
│   │   ├── Delivery.js                    # Multi-row fabric delivery slips
│   │   ├── Invoice.js                     # Tax invoices with 18% GST auto-calculation
│   │   ├── YarnSupplier.js                # Yarn supplier master
│   │   ├── YarnPurchase.js                # Yarn purchase entries + totalAmount hook
│   │   └── YarnReturn.js                  # Yarn return / delivery memo entries
│   ├── controllers/                       # MVC business & validation logic per model
│   │   ├── authController.js
│   │   ├── customerController.js
│   │   ├── orderController.js
│   │   ├── productionController.js
│   │   ├── deliveryController.js
│   │   ├── invoiceController.js
│   │   ├── yarnSupplierController.js
│   │   ├── yarnPurchaseController.js
│   │   └── yarnReturnController.js
│   ├── routes/                            # Express route definitions with auth middleware
│   │   ├── authRoutes.js
│   │   ├── customerRoutes.js
│   │   ├── orderRoutes.js
│   │   ├── productionRoutes.js
│   │   ├── deliveryRoutes.js
│   │   ├── invoiceRoutes.js
│   │   ├── yarnSupplierRoutes.js
│   │   ├── yarnPurchaseRoutes.js
│   │   └── yarnReturnRoutes.js
│   └── scripts/
│       ├── setupDatabase.js               # Seeds default admin user & inspects collections
│       ├── resetAdminPassword.js          # Resets admin@example.com password
│       ├── migrateUserRoles.js            # Backfills missing user roles to 'data_entry'
│       └── testAll.js                     # Sanity-loads models, controllers, and routes
│
├── bot-backend/                           # Python + Flask WeaveBot API (Port 5001)
│   ├── app.py                             # Flask app factory, CORS, /health, /api/bot blueprint
│   ├── config.py                          # Flask Config
│   ├── requirements.txt
│   ├── .env.example                       # Template for GROQ_API_KEY & GROQ_MODEL
│   ├── database/
│   │   ├── db.py                          # PyMongo singleton (reads backend/.env MONGODB_URI)
│   │   └── repository.py                  # Pure MongoDB read layer + ObjectId stringification
│   ├── routes/
│   │   └── chatbot.py                     # /api/bot/* endpoints & /chat orchestration
│   ├── services/
│   │   ├── llm_service.py                 # Groq LLM intent/entity parser + JSON cleaner + fallback
│   │   ├── intent_service.py              # Regex rule-based intent & entity fallback engine
│   │   ├── conversation_service.py        # In-memory multi-turn context & history manager
│   │   ├── action_router.py               # Maps 15 intents to domain service calls
│   │   ├── response_engine.py             # Formats chat text, UI cards, and context updates
│   │   ├── workflow_service.py            # 14-stage weaving workflow analyzer
│   │   ├── order_service.py               # Order tracking, filtering, delay calculation
│   │   ├── production_service.py          # Production summaries & design-wise breakdown
│   │   ├── quality_service.py             # Pending QC queue (derived from workflow stage)
│   │   ├── packing_service.py             # Packing status (90%-99% completion)
│   │   ├── dispatch_service.py            # Dispatch status summary from deliveries
│   │   ├── document_service.py            # Invoice, Challan, Yarn Return, PO lookups
│   │   └── loom_service.py                # Running & idle loom status (20-loom model)
│   ├── test_module2.py                    # LLM + rule-based intent detection test script
│   ├── test_module3_integration.py        # Live POST /api/bot/chat integration test suite
│   └── test_module4_memory.py             # Multi-turn conversation memory verification suite
│
└── frontend/                              # React 18 SPA (Port 3000)
    ├── package.json                       # Includes proxy -> http://localhost:5000
    ├── public/index.html
    └── src/
        ├── App.js                         # Route configuration
        ├── index.js
        ├── index.css
        ├── components/
        │   ├── Layout.js                  # Sidebar navigation, top navbar, WeaveBot drawer toggle
        │   ├── PrivateRoute.js            # JWT check + /auth/me verification
        │   ├── Toast.js                   # Notification toast component
        │   └── WeaveBot/                  # Slide-out AI assistant UI
        │       ├── WeaveBot.jsx
        │       ├── WeaveBot.css
        │       ├── ChatHeader.jsx
        │       ├── ChatWindow.jsx         # Welcome screen with 10 suggested prompts
        │       ├── MessageBubble.jsx
        │       ├── QuickActions.jsx       # 12 quick-action prompt chips
        │       ├── TypingIndicator.jsx
        │       ├── ChatInput.jsx
        │       └── WorkflowCard.jsx       # Renders 7 rich card types
        ├── pages/                         # Active routed pages
        │   ├── Login.js
        │   ├── Dashboard.js               # KPIs, Recharts Bar/Pie charts, Yarn summary, Recent tables
        │   ├── CustomerList.js
        │   ├── AddCustomer.js
        │   ├── EditCustomer.js
        │   ├── OrderList.js               # Order creation/edit/view/delete + sample image upload
        │   ├── Production.js              # Daily production entry & status table
        │   ├── Delivery.js                # Multi-row delivery slip + A4 Print / PDF export
        │   ├── Billing.js                 # Admin Tax Invoice generator + A4 Print / PDF export
        │   ├── YarnSuppliers.js
        │   ├── YarnPurchases.js
        │   ├── YarnReturns.js             # Yarn return log + Delivery Memo PDF export
        │   ├── ProductionEntry.js         # [Legacy/Unrouted] Older separate entry page
        │   ├── ProductionList.js          # [Legacy/Unrouted] Older list page
        │   └── EditProduction.js          # [Legacy/Unrouted] Older edit page
        └── services/
            ├── api.js                     # Axios instance for Express backend (:5000/api)
            ├── ApiService.js              # Axios instance for Flask WeaveBot (:5001/api/bot)
            ├── chatService.js             # Active WeaveBot frontend service (calls ApiService)
            ├── authService.js
            ├── customerService.js
            ├── orderService.js
            ├── productionService.js
            ├── deliveryService.js
            ├── invoiceService.js
            ├── yarnSupplierService.js
            ├── yarnPurchaseService.js
            ├── yarnReturnService.js
            └── [Legacy Bot/Mock Services] # IntentService.js, ActionRouter.js, ResponseEngine.js,
                                           # Bot*Service.js, DispatchService.js, DocumentService.js,
                                           # HelpService.js, LoomService.js, PackingService.js,
                                           # QualityService.js, WorkflowService.js (superseded by bot-backend)
```

---

## 5. User Roles & Access Control

Authentication uses **JWT** (`Authorization: Bearer <token>`, 30-day expiration) with passwords hashed via `bcryptjs` (10 salt rounds).

| Role | Capabilities |
| :--- | :--- |
| **`admin`** | Full system access across all modules, including creating/editing/deleting Invoices, Yarn Suppliers, Yarn Purchases, and Yarn Returns, plus deleting Customers, Orders, Production logs, and Deliveries. |
| **`data_entry`** | Default registration role. Can view Dashboard, manage Customers (create/read/update), Orders (create/read/update), Production (create/read/update), and Deliveries (create/read/update), and read Invoices and Yarn records. Cannot delete records or mutate Billing/Yarn Master records. |

---

## 6. Database Models & Schemas (`backend/models/`)

All schemas enable `{ timestamps: true }` (`createdAt`, `updatedAt`).

### 6.1 `User` (`users`)
- `username`: `String` (required, unique, trimmed, min 3 chars)
- `email`: `String` (required, unique, lowercase, trimmed, email regex)
- `password`: `String` (required, min 6 chars, `select: false`, bcrypt-hashed in `pre('save')`)
- `role`: `String` (`enum: ['admin', 'data_entry']`, default `'data_entry'`)
- `isActive`: `Boolean` (default `true`)

### 6.2 `Customer` (`customers`)
- `buyerName`: `String` (required, unique, trimmed)
- `address`: `String` (required, trimmed)
- `gstNo`: `String` (optional, default `''`)
- `phone`: `String` (required, trimmed; controller enforces 10 digits `/^[0-9]{10}$/`)
- `email`: `String` (optional, lowercase, email regex)
- `city`: `String` (optional, default `''`)

### 6.3 `Order` (`orders`)
- `date`: `Date` (required)
- `designNo`: `String` (required, unique, trimmed) — primary business identifier across the ERP
- `customerId`: `ObjectId` (ref `'Customer'`, required, indexed)
- `fabricConstruction`: `String` (required, trimmed)
- `warpCount`, `weftCount`: `String`
- `totalEnds`, `reed`, `pick`: `Number` (controller validates positive if supplied)
- `greige`, `width`: `String`
- `loomNos`, `beamNos`: `[String]`
- `warping`, `sizing`: `String`
- `orderMtr`: `Number` (required; controller validates > 0)
- `warpMtr`: `Number` (optional; controller validates > 0 if supplied)
- `description`: `String`
- `designSampleImage`: `String` (stored as Base64 data URL from image upload; Express body limit is `10mb`)

### 6.4 `Production` (`productions`)
- `orderId`: `ObjectId` (ref `'Order'`, required, indexed)
- `designNo`: `String` (required, indexed)
- `date`: `Date` (required, indexed descending)
- `loomNo`: `String` (required)
- `dcNo`: `String`
- `pieces`: `Number`
- `todayMtrs`: `Number` (required, min 0; controller requires > 0)
- `totalMtrs`: `Number` (default 0) — automatically recalculated across all records sharing `designNo` via Mongoose `post('save')` and `post(['findOneAndDelete', 'findOneAndRemove'])` hooks and controller aggregations
- `remarks`: `String`

### 6.5 `Delivery` (`deliveries`)
- `customerId`: `ObjectId` (ref `'Customer'`, required, indexed)
- `orderId`: `ObjectId` (ref `'Order'`, optional backward-compatibility ref)
- `designNo`: `String` (required, indexed)
- `buyerName`: `String`
- `date`: `Date` (required, indexed descending)
- `quality`: `String` (required)
- `vehicleNo`: `String`
- `rows`: Array of `{ loomNo: String, kg: Number (>=0), mts: Number (>=0), cm: Number }`
- `totalMts`: `Number` (required, sum of `rows[].mts`)
- `totalPcs`: `Number` (required, count of `rows`)
- Legacy compatibility fields: `loomNo`, `kg`, `mtrs`, `cm`, `totalMtrs`

### 6.6 `Invoice` (`invoices`)
- `orderId`: `ObjectId` (ref `'Order'`, required, indexed)
- `designNo`: `String` (required, indexed)
- `customerName`: `String` (required)
- `date`: `Date` (required, indexed descending)
- `ratePerMeter`: `Number` (required, min 0)
- `description`: `String` (required)
- `hsnCode`: `String`
- `deliveredMtrs`: `Number` (required, min 0)
- `subTotal`: `Number` (auto-computed in `pre('save')`: `deliveredMtrs * ratePerMeter`)
- `gstAmount`: `Number` (auto-computed in `pre('save')`: `subTotal * 0.18`, split into 9% CGST + 9% SGST on printed invoice)
- `grandTotal`: `Number` (auto-computed in `pre('save')`: `subTotal + gstAmount`)
- `pdfPath`: `String`
- `status`: `String` (`enum: ['draft', 'sent', 'paid', 'cancelled']`, default `'draft'`)

### 6.7 `YarnSupplier` (`yarnsuppliers`)
- `supplierName`: `String` (required)
- `address`: `String`
- `phone`: `String` (optional; schema validates 10 digits `/^\d{10}$/`)
- `gstNumber`: `String`

### 6.8 `YarnPurchase` (`yarnpurchases`)
- `date`: `Date` (required)
- `supplierId`: `ObjectId` (ref `'YarnSupplier'`, required, indexed)
- `designNo`: `String` (required, indexed)
- `yarnType`: `String`
- `quantity`: `Number` (required, min `0.0001`)
- `rate`: `Number` (default `0`, min `0`)
- `totalAmount`: `Number` (auto-computed in `pre('save')`: `quantity * (rate || 0)`)
- `description`: `String`

### 6.9 `YarnReturn` (`yarnreturns`)
- `date`: `Date` (required)
- `supplierId`: `ObjectId` (ref `'YarnSupplier'`, required, indexed)
- `designNo`: `String` (required, indexed)
- `description`: `String` (required)
- `quantity`: `Number` (required, min `0.0001`)
- `vehicleNo`: `String`
- `time`: `String`

---

## 7. Core ERP API Reference (`backend/` — Port `5000`)

Base URL: `http://localhost:5000/api`

All protected routes require `Authorization: Bearer <token>`.

### Health & Authentication
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Public | Server health check (`{ status: 'OK', message: 'Server is running' }`) |
| `POST` | `/api/auth/register` | Public | Register user (`username`, `email`, `password`, optional `role`) -> returns user & JWT |
| `POST` | `/api/auth/login` | Public | Login (`email`, `password`) -> returns user & JWT |
| `GET` | `/api/auth/me` | Protected | Get currently authenticated user profile |

### Customers (`/api/customers`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/customers` | Protected | List all customers sorted by `buyerName` |
| `GET` | `/api/customers/dropdown` | Protected | Minimal `{ id, buyerName }` list for dropdowns |
| `GET` | `/api/customers/:id` | Protected | Get single customer |
| `POST` | `/api/customers` | Protected | Create customer (validates unique `buyerName`, 10-digit `phone`) |
| `PUT` | `/api/customers/:id` | Protected | Update customer |
| `DELETE` | `/api/customers/:id` | Admin | Delete customer |

### Orders (`/api/orders`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/orders` | Protected | List orders with populated `customerId.buyerName` |
| `GET` | `/api/orders/dropdown` | Protected | Minimal `{ id, designNo }` list sorted by `designNo` |
| `GET` | `/api/orders/:id/details` | Protected | Populated order specs + `buyerName` for Production/Delivery/Billing |
| `GET` | `/api/orders/:id` | Protected | Get single order |
| `POST` | `/api/orders` | Protected | Create order (enforces unique `designNo` and positive numeric specs) |
| `PUT` | `/api/orders/:id` | Protected | Update order |
| `DELETE` | `/api/orders/:id` | Admin | Delete order |

### Production (`/api/productions`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/productions` | Protected | Paginated production logs (`?designNo=&page=1&limit=50`) with order & customer info |
| `GET` | `/api/productions/:id` | Protected | Get single production entry |
| `POST` | `/api/productions` | Protected | Create daily production entry & recalculate `totalMtrs` for `designNo` |
| `PUT` | `/api/productions/:id` | Protected | Update production entry & recalculate `totalMtrs` for old/new `designNo` |
| `DELETE` | `/api/productions/:id` | Admin | Delete production entry & recalculate `totalMtrs` |

### Deliveries (`/api/deliveries`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/deliveries` | Protected | List all delivery slips sorted by date descending |
| `GET` | `/api/deliveries/design/:designNo` | Protected | Sum total delivered meters for a `designNo` |
| `GET` | `/api/deliveries/:id` | Protected | Get single delivery slip |
| `POST` | `/api/deliveries` | Protected | Create multi-row delivery slip (`rows: [{ loomNo, kg, mts, cm }]`) |
| `PUT` | `/api/deliveries/:id` | Protected | Update delivery slip and recompute `totalMts`/`totalPcs` |
| `DELETE` | `/api/deliveries/:id` | Admin | Delete delivery slip |

### Invoices / Billing (`/api/invoices`)
| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/invoices` | Protected | List all invoices |
| `GET` | `/api/invoices/:id` | Protected | Get single invoice |
| `POST` | `/api/invoices` | Admin | Create invoice (auto-computes `subTotal`, 18% `gstAmount`, `grandTotal`) |
| `PUT` | `/api/invoices/:id` | Admin | Update invoice (recomputes totals) |
| `DELETE` | `/api/invoices/:id` | Admin | Delete invoice |

### Yarn Management (`/api/yarn-suppliers`, `/api/yarn-purchases`, `/api/yarn-returns`)
| Module | Endpoints | Access Rules |
| :--- | :--- | :--- |
| **Yarn Suppliers** | `GET /`, `GET /dropdown`, `GET /:id`, `POST /`, `PUT /:id`, `DELETE /:id` | `GET` Protected; `POST`/`PUT`/`DELETE` Admin only |
| **Yarn Purchases** | `GET /`, `GET /:id`, `POST /`, `PUT /:id`, `DELETE /:id` | `GET` Protected; `POST`/`PUT`/`DELETE` Admin only |
| **Yarn Returns** | `GET /`, `GET /:id`, `POST /`, `PUT /:id`, `DELETE /:id` | `GET` Protected; `POST`/`PUT`/`DELETE` Admin only |

---

## 8. WeaveBot AI Assistant (`bot-backend/` — Port `5001`)

### 8.1 Conversational Chat Flow (`POST /api/bot/chat`)

1. **Receive Request**: `{ "conversationId": "...", "message": "..." }`.
2. **Load Context**: `ConversationService.get_context(conversationId)` retrieves `lastDesignNo`, `lastCustomer`, `lastInvoiceNo`, `lastChallanNo`, `lastPurchaseOrder`, `lastIntent`, `lastResponseType`, and `lastOrderList`.
3. **Intent & Entity Extraction (`LLMService.detect_intent`)**:
   - Fast deterministic checks handle reset commands (`"reset context"`, `"clear chat"`, `"start over"`) and ordinal list references (`"track the first one"`).
   - Otherwise calls Groq API (`GROQ_MODEL`, default `qwen/qwen3.6-27b`, `temperature=0.1`, `timeout=10s`) with `INTENT_SYSTEM_PROMPT` + conversation context & follow-up rules.
   - Strips `<think>...</think>` tags and markdown fences via `_parse_intent_json()`, clamps confidence, enriches missing follow-up entities from context, and falls back to regex `intent_service.py` on any error.
4. **Action Routing (`action_router.py`)**: Dispatches the intent to domain services (`order_service`, `production_service`, `quality_service`, `document_service`, `loom_service`, etc.), which read MongoDB via `Repository`.
5. **Response & Card Building (`response_engine.py`)**: Produces conversational text, a structured UI card payload, and `context_update` fields.
6. **Persist State**: Updates `ConversationService` context and history and returns:
   ```json
   {
     "success": true,
     "message": "Chat processed successfully",
     "data": {
       "intent": "TRACK_ORDER",
       "response": "Here's the current status for **Design No. E1-D01**:",
       "data": { "type": "workflow_card", "...": "..." },
       "confidence": 0.97,
       "entities": { "designNo": "E1-D01" },
       "source": "llm"
     }
   }
   ```

### 8.2 Supported Intents & Entities

- **Intents (15)**: `TRACK_ORDER`, `LIST_ALL_ORDERS`, `CUSTOMER_ORDERS`, `GET_CUSTOMER`, `TODAYS_PRODUCTION`, `PENDING_QC`, `SEARCH_INVOICE`, `SEARCH_CHALLAN`, `SEARCH_YARN_RETURN`, `SEARCH_PURCHASE_ORDER`, `RUNNING_LOOMS`, `IDLE_LOOMS`, `RESET_CONTEXT`, `HELP`, `UNKNOWN`. *(Note: `response_engine.py` also has formatters for `PACKING_STATUS`, `DISPATCH_STATUS`, and `WORKFLOW_HELP` used by direct REST/card flows.)*
- **Entities**: `designNo`, `customer`, `invoiceNo`, `challanNo`, `purchaseOrderNo`, `yarnReturnNo`, `loomNo`, `date`.

### 8.3 14-Stage Production Workflow Engine (`services/workflow_service.py`)

`analyze_workflow(order, completed_mtr)` calculates `completionPercentage = int((completed_mtr / orderMtr) * 100)` using summed `todayMtrs` from `productions` and maps progress across 14 standard mill stages:

1. Customer Order Received
2. Purchase Order Received
3. Order Verification *(assigned at 0%)*
4. Production Planning
5. Warp Beam Received
6. Warp Beam Inspection
7. Loom Preparation *(assigned at 1%–50%)*
8. Weaving *(assigned at 51%–80%)*
9. In-Process Quality Inspection
10. Grey Fabric Rolling
11. Final Quality Inspection *(assigned at 81%–99%)*
12. Packing
13. Billing
14. Dispatch *(assigned at 100%)*

### 8.4 WeaveBot UI Card Types (`frontend/src/components/WeaveBot/WorkflowCard.jsx`)

| `data.type` | Rendered Card | Used For |
| :--- | :--- | :--- |
| `workflow_card` | Vertical 14-stage timeline + completion progress bar | Order tracking (`TRACK_ORDER`, `GET_CUSTOMER`, `/workflow`) |
| `order_list_card` | Tabular list (`designNo`, `customer`, `meters`, `delayDays`, `stage`) | All orders, customer orders, delayed/completed/packing orders |
| `production_card` | Summary KPIs, loom efficiency, loom/design breakdown table | Today's production, design production, running/idle looms |
| `quality_card` | Pending QC queue with priority badges (`High` / `Medium`) | `PENDING_QC` |
| `dispatch_card` | Ready / In Transit / Delivered counters + delivery table | `/dispatch/status` |
| `invoice_card` | Customer, design, meters, rate, grand total, status badge | `SEARCH_INVOICE` |
| `document_card` | Delivery Challan, Purchase Order, or Yarn Return Slip details/table | `SEARCH_CHALLAN`, `SEARCH_PURCHASE_ORDER`, `SEARCH_YARN_RETURN` |

### 8.5 Flask Endpoints (`bot-backend/app.py` & `routes/chatbot.py`)

- `GET /health` — Service health check
- `GET /api/bot/health` — Detailed health check (`repository`, `workflow`, `conversation`)
- `GET /api/bot/test` — Sample payloads from all services
- `POST /api/bot/test-llm` — Direct Groq LLM connectivity test (`{ "message": "..." }`)
- `POST /api/bot/chat` — Main conversational endpoint
- `GET /api/bot/orders` (`?customer=<name>`), `GET /api/bot/orders/count`, `GET /api/bot/orders/<design_no|pending|completed>`
- `GET /api/bot/production/summary`, `GET /api/bot/production/<design_no>`
- `GET /api/bot/quality/pending`, `GET /api/bot/packing/status`, `GET /api/bot/dispatch/status`
- `GET /api/bot/invoices/<invoice_number>`, `GET /api/bot/challans/<challan_number>`
- `GET /api/bot/yarn-returns/<reference_number>`, `GET /api/bot/purchase-orders/<po_number>`
- `GET /api/bot/looms/<running|idle>`
- `GET /api/bot/workflow`, `GET /api/bot/workflow/<design_no>`

---

## 9. Frontend Features & Pages (`frontend/src/`)

- **Dashboard (`/dashboard`)**:
  - 5 KPI cards: Total Orders, Total Production (`Mts`), Total Delivered (`Mts`), Pending (`Mts`), Revenue (`₹`, excluding `cancelled` invoices).
  - Recharts BarChart: *Production vs Delivery (Last 7 Active Days)*.
  - Recharts PieChart: *Order Status* (`Completed`, `In Progress`, `Pending`).
  - Yarn Summary card: Purchased, Returned, Balance (`Kg`).
  - Recent Activity tables: Recent 5 Orders, Deliveries, and Invoices.
- **Customer Master (`/customers`, `/customers/add`, `/customers/edit/:id`)**: Searchable buyer directory with GST, address, city, and 10-digit phone validation.
- **Order Management (`/orders`)**: Create/edit/view/delete fabric orders with construction specs (`warpCount`, `weftCount`, `totalEnds`, `reed`, `pick`, `greige`, `width`, `warping`, `sizing`, `orderMtr`, `warpMtr`), multi-tag `loomNos` & `beamNos`, and Base64 sample image upload.
- **Production Management (`/production`)**: Log daily production by Design No. and Loom No., auto-updating cumulative `totalMtrs` per design.
- **Delivery Management (`/delivery`)**: Multi-row delivery slip builder (`loomNo`, `kg`, `mts`, `cm`) validating against remaining produced-minus-delivered meters, plus printable A4 Delivery Slip and `html2pdf.js` PDF download.
- **Billing / Invoice Management (`/billing`)**: Admin-only invoice generator auto-populating delivered meters and calculating 18% GST (`9% CGST + 9% SGST`), Indian Rupee amount-in-words converter, A4 Tax Invoice print view, and PDF export.
- **Yarn Management (`/yarn-suppliers`, `/yarn-purchases`, `/yarn-returns`)**: Manage yarn suppliers, log yarn purchases (auto-computing `totalAmount`), and record yarn returns with printable/PDF Delivery Memo generation.

---

## 10. Environment Configuration & Setup

### Prerequisites
- **Node.js** (v14+ recommended) and **npm**
- **Python** (3.10–3.12 recommended) and **pip**
- **MongoDB** (local `mongod` or MongoDB Atlas cluster)
- **Groq API Key** (optional; WeaveBot falls back to rule-based detection if omitted)

### 1. Core Backend Setup (`backend/`)

```bash
cd backend
npm install
```

Create `backend/.env` (see `backend/.env.example`):
```env
PORT=5000
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-url>/weaving_mill_db?retryWrites=true&w=majority
JWT_SECRET=your_super_secret_jwt_key_change_this_in_production
NODE_ENV=development
FRONTEND_URL=http://localhost:3000
```

Test DB connectivity and seed the default admin account (`admin@example.com` / `admin123`):
```bash
node test-connection.js
node scripts/setupDatabase.js
npm run dev   # or: npm start
```
> **Security Note**: Change the default seeded admin password after first login (`scripts/resetAdminPassword.js` can also reset it).

### 2. WeaveBot Microservice Setup (`bot-backend/`)

```bash
cd bot-backend
pip install -r requirements.txt
```

Create `bot-backend/.env` (see `bot-backend/.env.example`):
```env
GROQ_API_KEY=your_groq_api_key_here
# Optional model override (code defaults to qwen/qwen3.6-27b)
# GROQ_MODEL=qwen/qwen3.6-27b
```
> Note: `bot-backend/database/db.py` automatically loads `MONGODB_URI` from `../backend/.env`.

Start the Flask server on port `5001`:
```bash
python app.py
```

### 3. Frontend Setup (`frontend/`)

```bash
cd frontend
npm install
```

Optional `frontend/.env`:
```env
REACT_APP_API_URL=http://localhost:5000/api
REACT_APP_BOT_API_URL=http://localhost:5001/api/bot
```

Start the React app on port `3000`:
```bash
npm start
```

---

## 11. Utility Scripts & Tests

### `backend/` Scripts
- `node test-connection.js` — Verifies `MONGODB_URI` connection and lists collections.
- `node scripts/setupDatabase.js` — Creates default admin user (`admin@example.com` / `admin123`) if absent and prints collection counts.
- `node scripts/resetAdminPassword.js` — Resets `admin@example.com` password.
- `node scripts/migrateUserRoles.js` — Assigns `'data_entry'` to users missing a `role` field.
- `node scripts/testAll.js` — Requires all models, controllers, and routes to catch syntax/import issues.

### `bot-backend/` Verification Scripts
- `python test_module2.py` — Tests rule-based fallback and `LLMService.detect_intent()` + `ActionRouter`.
- `python test_module3_integration.py` — Runs end-to-end HTTP queries against `http://localhost:5001/api/bot/chat`.
- `python test_module4_memory.py` — Verifies multi-turn follow-up chains, list selection (`"Track the first one"`), context replacement, and `"Reset context"`.

---

## 12. Technical Notes & Known Implementation Details (For Documentation Accuracy)

When generating technical documentation, SRS, or gap-analysis notes from this codebase, keep the following real-world implementation nuances in mind:

1. **Simulated Loom & Delay Metrics in `bot-backend/`**:
   - `loom_service.py` and `production_service.py` assume a fixed fleet of **20 looms** (`L-01` to `L-20`) and mark looms with `todayMtrs > 0` in `productions` as `"Running"` with a placeholder `"220 RPM"` speed (pending machine sensor integration).
   - `order_service.py` calculates `delayDays` as `max(0, (now - order.date).days - 30)` (implicit 30-day lead time) and returns `dueDate: "N/A"`.
   - `quality_service.py` and `packing_service.py` infer QC/Packing status from `workflow_service.analyze_workflow()` completion percentage thresholds rather than dedicated QC/Packing MongoDB collections.
2. **Schema Field Differences Between `backend/` (Mongoose) and `bot-backend/` (`Repository` / Services)**:
   - `Invoice.js` stores `orderId`, `designNo`, `customerName`, `deliveredMtrs`, `ratePerMeter`, `subTotal`, `gstAmount`, `grandTotal`, whereas `bot-backend` `repository.py` / `document_service.py` query `invoiceNo`, `customerId`, `totalAmount`, `totalMeters`, and `rate`.
   - `Delivery.js` stores `rows`, `totalMts`, `totalPcs` (and does not store `dcNo` or `status`), whereas `bot-backend` `repository.py` / `dispatch_service.py` / `document_service.py` query `dcNo`, `status`, and `totalMeters`.
   - `YarnPurchase.js` and `YarnReturn.js` reference `YarnSupplier` (`yarnsuppliers` collection) and do not define `poNumber` or `returnSlipNo`, whereas `bot-backend` `document_service.py` queries `poNumber` / `returnSlipNo` and looks up suppliers via `Repository.get_customer()`.
3. **Minor Frontend Field Naming Quirks**:
   - `Customer.js` defines `gstNo` and `buyerName`, whereas `Billing.js` / `Delivery.js` print templates read `gstin` and `Delivery.js` dropdowns/fallback read `c.name`.
   - `Billing.js` and `Delivery.js` hardcode company header/bank details (`SELLIAMMAN TEXTILES`, placeholder GSTIN `33XXXXXXXXXXXXX`, HDFC bank details) in their HTML print templates.
4. **Legacy Files Retained in `frontend/src/`**:
   - `pages/ProductionEntry.js`, `pages/ProductionList.js`, and `pages/EditProduction.js` are unrouted legacy pages replaced by `pages/Production.js`.
   - `services/IntentService.js`, `ActionRouter.js`, `ResponseEngine.js`, and `Bot*Service.js` / `DispatchService.js` / `DocumentService.js` / `HelpService.js` / `LoomService.js` / `PackingService.js` / `QualityService.js` / `WorkflowService.js` are legacy client-side chatbot modules superseded by `bot-backend/` via `chatService.js` + `ApiService.js`.
5. **In-Memory Conversation State**:
   - `ConversationService` (`bot-backend/services/conversation_service.py`) stores session context and message history in a process-local Python dictionary (`_store`), so conversation memory resets when the Flask process restarts.

---

## License

ISC

admin@example.com
admin123