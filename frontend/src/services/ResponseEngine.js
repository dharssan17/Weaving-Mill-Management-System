/**
 * ResponseEngine formats the data returned from business services
 * into the final chat response format { intent, response, data, contextUpdate }.
 */
export const ResponseEngine = {
  buildResponse: (intent, data, context) => {
    switch (intent) {
      case 'list_orders':
        return {
          intent: 'list_orders',
          response: data && data.totalCount > 0
            ? `Here are all current orders (${data.totalCount}):`
            : 'No orders found.',
          data: data && data.totalCount > 0 ? data : null,
          contextUpdate: {
            lastIntent: 'list_orders',
            lastDesignNo: data && data.items && data.items.length > 0 ? data.items[0].designNo : null
          }
        };

      case 'track_order':
        if (data && data.type === 'not_found') {
          return {
            intent: 'track_order',
            response: data.message || `No order found for Design No. ${data.designNo}`,
            data: null,
            contextUpdate: { lastIntent: 'track_order' },
          };
        }
        return {
          intent: 'track_order',
          response: `Here's the current status for **Design No. ${data.designNo}**:`,
          data: data,
          contextUpdate: {
            lastDesignNo: data.designNo,
            lastIntent: 'track_order',
            lastCustomer: data.customer
          },
        };

      case 'customer_orders':
        if (data && data.message && data.totalCount === 0) {
          return {
            intent: 'customer_orders',
            response: data.message,
            data: null,
            contextUpdate: {
              lastIntent: 'customer_orders',
              lastCustomer: data.cardTitle ? data.cardTitle.replace('Orders for ', '') : null
            },
          };
        }
        return {
          intent: 'customer_orders',
          response: data && data.totalCount > 0
            ? `Found ${data.totalCount} order(s) for **${data.cardTitle ? data.cardTitle.replace('Orders for ', '') : 'customer'}**:`
            : 'No orders found for this customer.',
          data: data && data.totalCount > 0 ? data : null,
          contextUpdate: {
            lastIntent: 'customer_orders',
            lastCustomer: data && data.cardTitle ? data.cardTitle.replace('Orders for ', '') : null,
            lastDesignNo: data && data.items && data.items.length > 0 ? data.items[0].designNo : null
          },
        };

      case 'production_summary':
        return {
          intent: 'production_summary',
          response: data && data.designNo
            ? `Production status for **Design No. ${data.designNo}**:`
            : "Here's today's production summary:",
          data: data,
          contextUpdate: {
            lastIntent: 'production_summary',
            lastDesignNo: data && data.designNo ? data.designNo : context.lastDesignNo
          },
        };

      case 'pending_orders':
        return {
          intent: 'pending_orders',
          response: data && data.totalCount > 0
            ? `The following ${data.totalCount} order(s) are behind schedule:`
            : 'No delayed orders found.',
          data: data && data.totalCount > 0 ? data : null,
          contextUpdate: { lastIntent: 'pending_orders' },
        };

      case 'completed_orders':
        return {
          intent: 'completed_orders',
          response: data && data.totalCount > 0
            ? `The following ${data.totalCount} order(s) have been completed:`
            : 'No completed orders found.',
          data: data && data.totalCount > 0 ? data : null,
          contextUpdate: { lastIntent: 'completed_orders' },
        };

      case 'pending_qc':
        return {
          intent: 'pending_qc',
          response: 'The following orders are pending quality check:',
          data: data,
          contextUpdate: { lastIntent: 'pending_qc' },
        };

      case 'packing_status':
        return {
          intent: 'packing_status',
          response: 'Current packing status overview:',
          data: data,
          contextUpdate: { lastIntent: 'packing_status' }
        };

      case 'dispatch_status':
        return {
          intent: 'dispatch_status',
          response: 'Current dispatch status overview:',
          data: data,
          contextUpdate: { lastIntent: 'dispatch_status' },
        };

      case 'search_invoice':
        return {
          intent: 'search_invoice',
          response: `Invoice **${data.invoiceId}** details:`,
          data: data,
          contextUpdate: { lastIntent: 'search_invoice' },
        };

      case 'search_delivery_challan':
        return {
          intent: 'search_delivery_challan',
          response: `Delivery Challan **${data.documentId}** details:`,
          data: data,
          contextUpdate: { lastIntent: 'search_delivery_challan' },
        };
        
      case 'search_yarn_return':
        return {
          intent: 'search_yarn_return',
          response: 'Recent yarn return slips:',
          data: data,
          contextUpdate: { lastIntent: 'search_yarn_return' },
        };

      case 'search_purchase_order':
        return {
          intent: 'search_purchase_order',
          response: `Purchase Order **${data.documentId}** details:`,
          data: data,
          contextUpdate: { lastIntent: 'search_purchase_order' },
        };

      case 'running_looms':
        return {
          intent: 'running_looms',
          response: 'Current loom status:',
          data: data,
          contextUpdate: { lastIntent: 'running_looms' },
        };

      case 'idle_looms':
        return {
          intent: 'idle_looms',
          response: 'Currently idle looms:',
          data: data,
          contextUpdate: { lastIntent: 'idle_looms' }
        };

      case 'workflow_help':
        return {
          intent: 'workflow_help',
          response: 'Here is the standard weaving production workflow:',
          data: data,
          contextUpdate: { lastIntent: 'workflow_help' },
        };

      case 'greeting':
        return {
          intent: 'greeting',
          response: "Hello! I'm **WeaveBot**, your textile mill assistant. I can help you track orders by Design No., check production status, search invoices, and more. What would you like to know?",
          data: null,
          contextUpdate: { lastIntent: 'greeting' },
        };

      case 'help':
        return {
          intent: 'help',
          response: "Here's what I can help you with:\n\n• **Track Design No.** — Check order workflow and progress\n• **List All Orders** — View all current orders\n• **Customer Orders** — Filter orders by customer name\n• **Today's Production** — View daily production summary\n• **Pending QC** — Orders awaiting quality check\n• **Dispatch Status** — Shipping and delivery overview\n• **Search Invoice** — Look up invoice details\n• **Search Delivery Challan** — Find challan information\n• **Delayed Orders** — View overdue orders\n• **Running Looms** — Check loom utilization\n• **Yarn Return Slip** — Recent yarn returns\n• **Search Purchase Order** — PO details\n\nJust type your question or use the quick actions below.",
          data: null,
          contextUpdate: { lastIntent: 'help' },
        };

      case 'unknown':
      default:
        return ResponseEngine.getUnknownResponse();
    }
  },

  getUnknownResponse: () => {
    return {
      intent: 'unknown',
      response: "I understand you're asking about something related to mill operations. Could you be more specific? You can try:\n\n• \"Track Design No. D1001\"\n• \"List all orders\"\n• \"Show orders from Export-1\"\n• \"Today's production\"\n• \"Pending QC\"\n• \"Search Invoice INV1054\"\n\nOr tap one of the quick actions below for common tasks.",
      data: null,
      contextUpdate: { lastIntent: 'unknown' },
    };
  }
};
