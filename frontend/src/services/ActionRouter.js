import { ApiService } from './ApiService';

export const ActionRouter = {
  /**
   * Route the detected intent to the appropriate API service.
   * 
   * @param {object} intentResult - { intent, confidence, entities }
   * @returns {Promise<any>} - Service data
   */
  async route(intentResult) {
    const { intent, entities } = intentResult;
    
    switch (intent) {
      case 'list_orders':
        return await ApiService.getAllOrders();
        
      case 'track_order':
        return await ApiService.getOrder(entities.designNo);
        
      case 'customer_orders':
        return await ApiService.getOrdersByCustomer(entities.customerName);
        
      case 'production_summary':
        return entities.designNo
          ? await ApiService.getProductionForDesign(entities.designNo)
          : await ApiService.getProductionSummary();
        
      case 'pending_orders':
        return await ApiService.getPendingOrders();
        
      case 'completed_orders':
        return await ApiService.getCompletedOrders();
        
      case 'pending_qc':
        return await ApiService.getPendingQC();
        
      case 'packing_status':
        return await ApiService.getPackingStatus();
        
      case 'dispatch_status':
        return await ApiService.getDispatchStatus();
        
      case 'search_invoice':
        return await ApiService.searchInvoice(entities.invoiceNumber);
        
      case 'search_delivery_challan':
        return await ApiService.searchDeliveryChallan(entities.challanNumber);
        
      case 'search_yarn_return':
        return await ApiService.searchYarnReturn(entities.yarnReturnNumber);
        
      case 'search_purchase_order':
        return await ApiService.searchPurchaseOrder(entities.purchaseOrderNumber);
        
      case 'running_looms':
        return await ApiService.getRunningLooms();
        
      case 'idle_looms':
        return await ApiService.getIdleLooms();
        
      case 'workflow_help':
        return await ApiService.getWorkflow(entities.designNo);
        
      case 'help':
        // No API call needed for static help
        return null;
        
      case 'unknown':
      default:
        return null;
    }
  }
};
