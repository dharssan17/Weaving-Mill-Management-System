from database.repository import Repository

def search_invoice(invoice_number):
    invoice = Repository.get_invoice_by_no(invoice_number)
    
    if not invoice:
        # Fallback to an empty schema if not found to prevent UI crash
        return {
            "type": "invoice_card",
            "invoiceId": invoice_number,
            "customer": "Not Found",
            "date": "N/A",
            "meters": 0,
            "rate": 0,
            "amount": 0,
            "gst": 0,
            "grandTotal": 0,
            "status": "Unknown"
        }
        
    customer = Repository.get_customer(invoice.get("customerId"))
    customer_name = customer.get("buyerName", "Unknown") if customer else "Unknown"
    
    amount = invoice.get("totalAmount", 0)
    # GST calculation if missing (assuming 18%)
    gst = invoice.get("cgst", 0) + invoice.get("sgst", 0) + invoice.get("igst", 0)
    if gst == 0 and amount > 0:
        gst = amount * 0.18
        
    return {
        "type": "invoice_card",
        "invoiceId": invoice.get("invoiceNo", invoice_number),
        "customer": customer_name,
        "designNo": invoice.get("designNo", "N/A"),
        "date": invoice.get("date", "N/A"),
        "meters": invoice.get("totalMeters", 0),
        "rate": invoice.get("rate", 0), # Fallback if missing
        "amount": amount,
        "gst": gst,
        "grandTotal": amount + gst,
        "status": invoice.get("status", "Pending")
    }

def search_delivery_challan(challan_number):
    delivery = Repository.get_delivery_by_dc_no(challan_number)
    
    if not delivery:
        return {
            "type": "document_card",
            "documentType": "Delivery Challan",
            "documentId": challan_number,
            "customer": "Not Found",
            "status": "Unknown"
        }
        
    customer = Repository.get_customer(delivery.get("customerId"))
    customer_name = customer.get("buyerName", "Unknown") if customer else "Unknown"
    
    return {
        "type": "document_card",
        "documentType": "Delivery Challan",
        "documentId": delivery.get("dcNo", challan_number),
        "customer": customer_name,
        "designNo": delivery.get("designNo", "N/A"),
        "date": delivery.get("date", "N/A"),
        "meters": delivery.get("totalMeters", 0),
        "rolls": delivery.get("rolls", 0),
        "vehicle": delivery.get("vehicleNo", "N/A"),
        "driver": delivery.get("driverName", "N/A"),
        "status": delivery.get("status", "Dispatched")
    }

def search_yarn_return(reference_number):
    # Depending on how the user searches, we might search by returnSlipNo
    yr = Repository.get_yarn_return_by_slip(reference_number)
    
    if not yr:
        # Check if they just want a list of recent ones
        returns = Repository.get_yarn_returns()
        if returns:
            items = []
            for item in returns[:5]:
                supplier = Repository.get_customer(item.get("supplierId")) # Assuming supplier is in customer collection or similar
                items.append({
                    "slipNo": item.get("returnSlipNo", "Unknown"),
                    "supplier": supplier.get("name", "Unknown") if supplier else "Unknown",
                    "yarnType": item.get("yarnType", "Unknown"),
                    "quantity": item.get("quantity", "Unknown"),
                    "date": item.get("date", "Unknown"),
                    "reason": item.get("reason", "Unknown")
                })
            return {
                "type": "document_card",
                "documentType": "Yarn Return Slip",
                "items": items
            }
        
        return {
            "type": "document_card",
            "documentType": "Yarn Return Slip",
            "items": []
        }
        
    # Single return
    supplier = Repository.get_customer(yr.get("supplierId"))
    return {
        "type": "document_card",
        "documentType": "Yarn Return Slip",
        "items": [{
            "slipNo": yr.get("returnSlipNo", reference_number),
            "supplier": supplier.get("name", "Unknown") if supplier else "Unknown",
            "yarnType": yr.get("yarnType", "Unknown"),
            "quantity": yr.get("quantity", "Unknown"),
            "date": yr.get("date", "Unknown"),
            "reason": yr.get("reason", "Unknown")
        }]
    }

def search_purchase_order(po_number):
    po = Repository.get_yarn_purchase_by_po(po_number)
    
    if not po:
        return {
            "type": "document_card",
            "documentType": "Purchase Order",
            "documentId": po_number,
            "status": "Not Found"
        }
        
    supplier = Repository.get_customer(po.get("supplierId"))
    
    return {
        "type": "document_card",
        "documentType": "Purchase Order",
        "documentId": po.get("poNumber", po_number),
        "supplier": supplier.get("name", "Unknown") if supplier else "Unknown",
        "yarnType": po.get("yarnType", "Unknown"),
        "quantity": po.get("quantity", "Unknown"),
        "rate": po.get("rate", "Unknown"),
        "totalAmount": po.get("totalAmount", "Unknown"),
        "date": po.get("date", "Unknown"),
        "deliveryDate": po.get("deliveryDate", "Unknown"),
        "status": po.get("status", "Confirmed")
    }

def search_invoice_by_design(design_no):
    """Find invoice for a specific Design No (used during follow-up queries like 'Show invoice')."""
    invoices = Repository.get_invoices_by_design_no(design_no)
    if not invoices and isinstance(design_no, str):
        invoices = (
            Repository.get_invoices_by_design_no(design_no.lower())
            or Repository.get_invoices_by_design_no(design_no.upper())
        )
    if invoices and len(invoices) > 0:
        return search_invoice(invoices[0].get("invoiceNo"))
    return {
        "type": "invoice_card",
        "invoiceId": "N/A",
        "customer": "Not Found",
        "designNo": design_no,
        "date": "N/A",
        "meters": 0,
        "rate": 0,
        "amount": 0,
        "gst": 0,
        "grandTotal": 0,
        "status": f"No invoice found for Design No. {design_no}"
    }

def search_delivery_challan_by_design(design_no):
    """Find delivery challan for a specific Design No (used during follow-up queries like 'Show challan')."""
    deliveries = Repository.get_deliveries_by_design_no(design_no)
    if not deliveries and isinstance(design_no, str):
        deliveries = (
            Repository.get_deliveries_by_design_no(design_no.lower())
            or Repository.get_deliveries_by_design_no(design_no.upper())
        )
    if deliveries and len(deliveries) > 0:
        return search_delivery_challan(deliveries[0].get("dcNo"))
    return {
        "type": "document_card",
        "documentType": "Delivery Challan",
        "documentId": "N/A",
        "customer": "Not Found",
        "designNo": design_no,
        "status": f"No challan found for Design No. {design_no}"
    }

