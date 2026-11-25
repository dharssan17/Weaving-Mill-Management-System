import React from 'react';

const QUICK_ACTIONS = [
  { label: 'List All Orders', message: 'List all orders' },
  { label: 'Track Design No.', message: 'Track D1001' },
  { label: "Today's Production", message: "Today's production" },
  { label: 'Pending QC', message: 'Pending QC' },
  { label: 'Dispatch Status', message: 'Dispatch status' },
  { label: 'Search Invoice', message: 'Search Invoice INV1054' },
  { label: 'Search Delivery Challan', message: 'Search Delivery Challan DC1023' },
  { label: 'Production Workflow', message: 'Production workflow' },
  { label: 'Delayed Orders', message: 'Show delayed orders' },
  { label: 'Running Looms', message: 'Running looms' },
  { label: 'Yarn Return Slip', message: 'Show yarn return slip' },
  { label: 'Search Purchase Order', message: 'Search PO PO2048' },
];

const QuickActions = ({ onAction }) => {
  return (
    <div className="wb-quick-actions">
      <div className="wb-quick-actions__list">
        {QUICK_ACTIONS.map((action) => (
          <button
            type="button"
            key={action.label}
            className="wb-chip"
            onClick={() => onAction(action.message)}
          >
            {action.label}
          </button>
        ))}
      </div>
    </div>
  );
};

export default QuickActions;
