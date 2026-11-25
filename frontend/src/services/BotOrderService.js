export const BotOrderService = {
  getAllOrders: async () => {
    return {
      type: 'order_list_card',
      cardTitle: 'All Orders',
      totalCount: 2,
      items: [
        { orderId: 'ORD1025', designNo: 'DES-4412', customer: 'ABC Textiles', dueDate: '15 Aug 2026', delayDays: 0, meters: '3100/5000', stage: 'Weaving' },
        { orderId: 'ORD1026', designNo: 'DES-4415', customer: 'XYZ Fabrics', dueDate: '20 Aug 2026', delayDays: 0, meters: '1000/3000', stage: 'Loom Preparation' }
      ]
    };
  },
  getOrder: async (orderNumber) => {
    const oid = orderNumber || 'ORD1025';
    return {
      type: 'workflow_card',
      orderId: oid,
      customer: 'ABC Textiles',
      designNo: 'DES-4412',
      orderMtr: 5000,
      completedMtr: 3100,
      completionPct: 62,
      estimatedCompletion: 'Tomorrow',
      steps: [
        { label: 'Customer Order Received', status: 'completed' },
        { label: 'Purchase Order Received', status: 'completed' },
        { label: 'Order Verification', status: 'completed' },
        { label: 'Production Planning', status: 'completed' },
        { label: 'Warp Beam Received', status: 'completed' },
        { label: 'Warp Beam Inspection', status: 'completed' },
        { label: 'Loom Preparation', status: 'completed' },
        { label: 'Weaving', status: 'active' },
        { label: 'In-Process QC', status: 'pending' },
        { label: 'Grey Fabric Rolling', status: 'pending' },
        { label: 'Final QC', status: 'pending' },
        { label: 'Packing', status: 'pending' },
        { label: 'Billing', status: 'pending' },
        { label: 'Dispatch', status: 'pending' },
      ],
    };
  },
  getPendingOrders: async () => {
    return {
      type: 'order_list_card',
      cardTitle: 'Delayed Orders',
      totalCount: 3,
      items: [
        { orderId: 'ORD1012', designNo: 'DES-4395', customer: 'MNO Textiles', dueDate: '01 Aug 2026', delayDays: 5, meters: '1200/3000', stage: 'Weaving' },
        { orderId: 'ORD1008', designNo: 'DES-4388', customer: 'GHI Fabrics', dueDate: '30 Jul 2026', delayDays: 7, meters: '800/2500', stage: 'Final QC' },
        { orderId: 'ORD1005', designNo: 'DES-4380', customer: 'DEF Mills', dueDate: '28 Jul 2026', delayDays: 9, meters: '2000/4000', stage: 'Packing' },
      ],
    };
  },
  getCompletedOrders: async () => {
    return {
      type: 'order_list_card',
      cardTitle: 'Completed Orders',
      totalCount: 1,
      items: [
        { orderId: 'ORD1001', designNo: 'DES-4300', customer: 'LMN Mills', dueDate: '01 Jul 2026', delayDays: 0, meters: '4000/4000', stage: 'Dispatched' },
      ],
    };
  }
};
