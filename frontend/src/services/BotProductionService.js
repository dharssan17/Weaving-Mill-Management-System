export const BotProductionService = {
  getSummary: async () => {
    return {
      type: 'production_card',
      date: new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }),
      totalMeters: 12450,
      activeLooms: 18,
      idleLooms: 2,
      efficiency: 87.5,
      items: [
        { designNo: 'DES-4412', loomNo: 'L-03', meters: 2800, status: 'Running' },
        { designNo: 'DES-4415', loomNo: 'L-07', meters: 3200, status: 'Running' },
        { designNo: 'DES-4408', loomNo: 'L-11', meters: 1950, status: 'Running' },
        { designNo: 'DES-4420', loomNo: 'L-14', meters: 2700, status: 'Running' },
        { designNo: 'DES-4401', loomNo: 'L-18', meters: 1800, status: 'Beam Change' },
      ],
    };
  }
};
