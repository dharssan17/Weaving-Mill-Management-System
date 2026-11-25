export const BotQualityService = {
  getPendingQC: async () => {
    return {
      type: 'quality_card',
      totalPending: 4,
      items: [
        { orderId: 'ORD1031', designNo: 'DES-4420', meters: 1500, stage: 'In-Process QC', priority: 'High' },
        { orderId: 'ORD1028', designNo: 'DES-4408', meters: 3200, stage: 'Final QC', priority: 'Medium' },
        { orderId: 'ORD1035', designNo: 'DES-4425', meters: 800, stage: 'In-Process QC', priority: 'Low' },
        { orderId: 'ORD1022', designNo: 'DES-4401', meters: 4000, stage: 'Final QC', priority: 'High' },
      ],
    };
  }
};
