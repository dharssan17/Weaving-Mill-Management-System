export const BotPackingService = {
  getPackingStatus: async () => {
    return {
      type: 'order_list_card',
      cardTitle: 'Packing Status',
      totalCount: 2,
      items: [
        { orderId: 'ORD1040', designNo: 'DES-4430', customer: 'Alpha Textiles', dueDate: '10 Aug 2026', delayDays: 0, meters: '2500/2500', stage: 'Packing' },
        { orderId: 'ORD1041', designNo: 'DES-4431', customer: 'Beta Fabrics', dueDate: '11 Aug 2026', delayDays: 0, meters: '1500/1500', stage: 'Ready to Pack' }
      ]
    };
  }
};
