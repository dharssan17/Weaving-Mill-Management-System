export const BotWorkflowService = {
  getWorkflow: async () => {
    return {
      type: 'workflow_card',
      orderId: null,
      customer: null,
      steps: [
        { label: 'Customer Order Received', status: 'info' },
        { label: 'Purchase Order Received', status: 'info' },
        { label: 'Order Verification', status: 'info' },
        { label: 'Production Planning', status: 'info' },
        { label: 'Warp Beam Received', status: 'info' },
        { label: 'Warp Beam Inspection', status: 'info' },
        { label: 'Loom Preparation', status: 'info' },
        { label: 'Weaving', status: 'info' },
        { label: 'In-Process QC', status: 'info' },
        { label: 'Grey Fabric Rolling', status: 'info' },
        { label: 'Final QC', status: 'info' },
        { label: 'Packing', status: 'info' },
        { label: 'Billing', status: 'info' },
        { label: 'Dispatch', status: 'info' },
      ],
    };
  }
};
