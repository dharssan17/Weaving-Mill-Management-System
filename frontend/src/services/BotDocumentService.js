export const BotDocumentService = {
  searchInvoice: async (invoiceNumber) => {
    const iid = invoiceNumber || 'INV1054';
    return {
      type: 'invoice_card',
      invoiceId: iid,
      customer: 'ABC Textiles',
      designNo: 'DES-4412',
      date: '28 Jul 2026',
      meters: 2500,
      rate: 85.00,
      amount: 212500,
      gst: 38250,
      grandTotal: 250750,
      status: 'Pending',
    };
  },
  searchDeliveryChallan: async (challanNumber) => {
    const cid = challanNumber || 'DC1023';
    return {
      type: 'document_card',
      documentType: 'Delivery Challan',
      documentId: cid,
      customer: 'XYZ Fabrics',
      designNo: 'DES-4415',
      date: '05 Aug 2026',
      meters: 1800,
      rolls: 6,
      vehicle: 'TN-38-AB-1234',
      driver: 'Rajesh Kumar',
      status: 'Dispatched',
    };
  },
  searchYarnReturn: async (yarnReturnNumber) => {
    return {
      type: 'document_card',
      documentType: 'Yarn Return Slip',
      items: [
        { slipNo: yarnReturnNumber || 'YRS-0412', supplier: 'Vardhman Yarns', yarnType: '40s Cotton', quantity: '250 Kg', date: '05 Aug 2026', reason: 'Shade Variation' },
        { slipNo: 'YRS-0410', supplier: 'Nahar Spinning', yarnType: '60s Poly-Cotton', quantity: '180 Kg', date: '03 Aug 2026', reason: 'Count Mismatch' },
      ],
    };
  },
  searchPurchaseOrder: async (purchaseOrderNumber) => {
    const pid = purchaseOrderNumber || 'PO2048';
    return {
      type: 'document_card',
      documentType: 'Purchase Order',
      documentId: pid,
      supplier: 'Vardhman Yarns',
      yarnType: '40s Combed Cotton',
      quantity: '500 Kg',
      rate: '₹320/Kg',
      totalAmount: '₹1,60,000',
      date: '01 Aug 2026',
      deliveryDate: '08 Aug 2026',
      status: 'Confirmed',
    };
  }
};
