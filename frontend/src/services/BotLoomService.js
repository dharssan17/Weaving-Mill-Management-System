export const BotLoomService = {
  getRunningLooms: async () => {
    return {
      type: 'production_card',
      activeLooms: 18,
      idleLooms: 2,
      totalLooms: 20,
      efficiency: 90,
      items: [
        { loomNo: 'L-05', designNo: 'DES-4412', status: 'Running', speed: '220 RPM', meters: 450 },
        { loomNo: 'L-09', designNo: 'DES-4415', status: 'Running', speed: '210 RPM', meters: 320 },
        { loomNo: 'L-16', designNo: 'DES-4420', status: 'Running', speed: '215 RPM', meters: 280 },
      ],
    };
  },
  getIdleLooms: async () => {
    return {
      type: 'production_card',
      activeLooms: 18,
      idleLooms: 2,
      totalLooms: 20,
      efficiency: 90,
      items: [
        { loomNo: 'L-12', designNo: '—', status: 'Idle', speed: '—', meters: 0 },
        { loomNo: 'L-19', designNo: '—', status: 'Idle', speed: '—', meters: 0 },
      ],
    };
  }
};
