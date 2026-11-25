from database.db import get_db
from bson import ObjectId

class Repository:
    """
    Pure Data Access Layer for MongoDB.
    No business logic, no data transformations other than standardizing ObjectIds to strings.
    """
    
    @staticmethod
    def _sanitize(doc):
        """Convert ObjectId to string for JSON serialization."""
        if not doc:
            return None
        if '_id' in doc:
            doc['_id'] = str(doc['_id'])
        for key, value in doc.items():
            if isinstance(value, ObjectId):
                doc[key] = str(value)
        return doc
        
    @staticmethod
    def get_orders():
        db = get_db()
        # Materialise the small operational order set before doing any related
        # lookups.  A bounded server-side query prevents one stalled cursor from
        # making the chat request wait until the browser timeout.
        return [Repository._sanitize(doc) for doc in db.orders.find().max_time_ms(5000)]
        
    @staticmethod
    def get_order_by_design_no(design_no):
        db = get_db()
        return Repository._sanitize(db.orders.find_one({"designNo": design_no}))

    @staticmethod
    def get_order_by_id(order_id):
        db = get_db()
        try:
            return Repository._sanitize(db.orders.find_one({"_id": ObjectId(order_id)}))
        except:
            return None
            
    @staticmethod
    def get_customers():
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.customers.find()]

    @staticmethod
    def get_customers_by_ids(customer_ids):
        """Fetch the customers needed for an order list in one query."""
        db = get_db()
        object_ids = []
        for customer_id in customer_ids:
            try:
                object_ids.append(ObjectId(customer_id))
            except (TypeError, ValueError):
                continue
        if not object_ids:
            return {}
        customers = db.customers.find({"_id": {"$in": object_ids}}).max_time_ms(5000)
        return {
            str(customer["_id"]): Repository._sanitize(customer)
            for customer in customers
        }

    @staticmethod
    def get_customer(customer_id):
        db = get_db()
        try:
            return Repository._sanitize(db.customers.find_one({"_id": ObjectId(customer_id)}))
        except:
            return None
            
    @staticmethod
    def get_productions():
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.productions.find()]

    @staticmethod
    def get_productions_by_order(order_id):
        db = get_db()
        try:
            return [Repository._sanitize(doc) for doc in db.productions.find({"orderId": ObjectId(order_id)})]
        except:
            return []
            
    @staticmethod
    def get_productions_today(date_str):
        db = get_db()
        # Ensure proper date matching depending on how dates are stored in the DB
        # This acts as a generic matcher. The service layer should pass the correct date range.
        return [Repository._sanitize(doc) for doc in db.productions.find()]

    @staticmethod
    def get_invoices():
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.invoices.find()]
        
    @staticmethod
    def get_invoice_by_no(invoice_no):
        db = get_db()
        return Repository._sanitize(db.invoices.find_one({"invoiceNo": invoice_no}))

    @staticmethod
    def get_deliveries():
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.deliveries.find()]

    @staticmethod
    def get_delivery_by_dc_no(dc_no):
        db = get_db()
        return Repository._sanitize(db.deliveries.find_one({"dcNo": dc_no}))

    @staticmethod
    def get_yarn_returns():
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.yarnreturns.find()]

    @staticmethod
    def get_yarn_return_by_slip(slip_no):
        db = get_db()
        return Repository._sanitize(db.yarnreturns.find_one({"returnSlipNo": slip_no}))

    @staticmethod
    def get_yarn_purchases():
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.yarnpurchases.find()]

    @staticmethod
    def get_yarn_purchase_by_po(po_no):
        db = get_db()
        return Repository._sanitize(db.yarnpurchases.find_one({"poNumber": po_no}))

    # ─── Customer-based lookups ──────────────────────────────

    @staticmethod
    def get_customer_by_name(name):
        """Find a customer by buyerName (case-insensitive)."""
        db = get_db()
        import re
        pattern = re.compile(f"^{re.escape(name)}$", re.IGNORECASE)
        return Repository._sanitize(db.customers.find_one({"buyerName": pattern}))

    @staticmethod
    def get_orders_by_customer_id(customer_id):
        """Get all orders for a given customer ObjectId."""
        db = get_db()
        try:
            return [Repository._sanitize(doc) for doc in db.orders.find({"customerId": ObjectId(customer_id)})]
        except:
            return []

    # ─── Design No. based lookups ────────────────────────────

    @staticmethod
    def get_productions_by_design_no(design_no):
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.productions.find({"designNo": design_no}).sort("date", -1)]

    @staticmethod
    def get_production_totals_by_design_no(design_nos):
        """Return authoritative produced metres (sum of daily todayMtrs)."""
        db = get_db()
        design_nos = [design_no for design_no in design_nos if design_no]
        if not design_nos:
            return {}
        totals = db.productions.aggregate([
            {"$match": {"designNo": {"$in": design_nos}}},
            {"$group": {"_id": "$designNo", "producedMtrs": {"$sum": "$todayMtrs"}}},
        ], maxTimeMS=5000)
        return {row["_id"]: row["producedMtrs"] for row in totals}

    @staticmethod
    def get_deliveries_by_design_no(design_no):
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.deliveries.find({"designNo": design_no}).sort("date", -1)]

    @staticmethod
    def get_invoices_by_design_no(design_no):
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.invoices.find({"designNo": design_no}).sort("date", -1)]

    @staticmethod
    def get_yarn_returns_by_design_no(design_no):
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.yarnreturns.find({"designNo": design_no}).sort("date", -1)]

    @staticmethod
    def get_yarn_purchases_by_design_no(design_no):
        db = get_db()
        return [Repository._sanitize(doc) for doc in db.yarnpurchases.find({"designNo": design_no}).sort("date", -1)]
