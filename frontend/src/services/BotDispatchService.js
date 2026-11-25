export const BotDispatchService = {
  getDispatchStatus: async () => {
    return {
      type: 'dispatch_card',
      readyToDispatch: 3,
      inTransit: 2,
      deliveredToday: 5,
      items: [
        { orderId: 'ORD1018', customer: 'XYZ Fabrics', meters: 2500, status: 'Ready', dispatchDate: 'Today' },
        { orderId: 'ORD1020', customer: 'PQR Textiles', meters: 1800, status: 'In Transit', vehicle: 'TN-38-AB-1234' },
        { orderId: 'ORD1015', customer: 'LMN Mills', meters: 3000, status: 'Delivered', deliveredAt: '10:30 AM' },
      ],
    };
  }
};
