import React from 'react';
import {
  Factory, FileText, Truck, Search, ClipboardCheck,
  AlertTriangle
} from 'lucide-react';

/**
 * WorkflowCard — renders structured response cards based on data.type
 * 
 * Supported types:
 *   workflow_card, production_card, quality_card,
 *   dispatch_card, invoice_card, document_card, order_list_card
 */

const WorkflowCard = ({ data }) => {
  if (!data) return null;

  switch (data.type) {
    case 'workflow_card':
      return <WorkflowTimeline data={data} />;
    case 'production_card':
      return <ProductionCard data={data} />;
    case 'quality_card':
      return <QualityCard data={data} />;
    case 'dispatch_card':
      return <DispatchCard data={data} />;
    case 'invoice_card':
      return <InvoiceCard data={data} />;
    case 'document_card':
      return <DocumentCard data={data} />;
    case 'order_list_card':
      return <OrderListCard data={data} />;
    default:
      return null;
  }
};

/* ─── Workflow Timeline ───────────────────────────────────── */

const WorkflowTimeline = ({ data }) => (
  <div className="wb-workflow-card">
    {data.designNo && (
      <div className="wb-workflow-card__header">
        <p className="wb-workflow-card__order-id">Design No.: {data.designNo}</p>
        {data.customer && (
          <p className="wb-workflow-card__customer">Customer: {data.customer}</p>
        )}
      </div>
    )}
    <div className="wb-workflow-card__body">
      <div className="wb-timeline">
        {data.steps.map((step, i) => (
          <div
            key={i}
            className={`wb-timeline__item wb-timeline__item--${step.status}`}
          >
            {step.status === 'completed' && '✔ '}
            {step.status === 'active' && '● '}
            {step.label}
          </div>
        ))}
      </div>
    </div>
    {data.completionPct !== undefined && (
      <div className="wb-workflow-card__footer">
        <div className="wb-workflow-card__stat">
          <p className="wb-workflow-card__stat-label">Completion</p>
          <p className="wb-workflow-card__stat-value">{data.completionPct}%</p>
          <div className="wb-progress">
            <div
              className="wb-progress__bar"
              style={{ width: `${data.completionPct}%` }}
            />
          </div>
        </div>
        {data.estimatedCompletion && (
          <div className="wb-workflow-card__stat">
            <p className="wb-workflow-card__stat-label">Est. Completion</p>
            <p className="wb-workflow-card__stat-value">
              {data.estimatedCompletion}
            </p>
          </div>
        )}
      </div>
    )}
  </div>
);

/* ─── Production Card ─────────────────────────────────────── */

const ProductionCard = ({ data }) => (
  <div className="wb-response-card">
    <div className="wb-response-card__header">
      <div
        className="wb-response-card__header-icon"
        style={{ background: '#D1FAE5', color: '#065F46' }}
      >
        <Factory size={14} />
      </div>
      <p className="wb-response-card__header-title">
        {data.orderId ? `Production — ${data.orderId}` : 'Production Summary'}
      </p>
    </div>
    <div className="wb-response-card__body">
      {data.date && (
        <div className="wb-response-card__row">
          <span className="wb-response-card__label">Date</span>
          <span className="wb-response-card__value">{data.date}</span>
        </div>
      )}
      {data.totalMeters !== undefined && (
        <div className="wb-response-card__row">
          <span className="wb-response-card__label">Total Meters</span>
          <span className="wb-response-card__value">
            {data.totalMeters.toLocaleString()} Mts
          </span>
        </div>
      )}
      {data.totalOrdered !== undefined && (
        <>
          <div className="wb-response-card__row">
            <span className="wb-response-card__label">Ordered</span>
            <span className="wb-response-card__value">
              {data.totalOrdered.toLocaleString()} Mts
            </span>
          </div>
          <div className="wb-response-card__row">
            <span className="wb-response-card__label">Completed</span>
            <span className="wb-response-card__value" style={{ color: '#10B981' }}>
              {data.completedMtr.toLocaleString()} Mts
            </span>
          </div>
          <div className="wb-response-card__row">
            <span className="wb-response-card__label">Remaining</span>
            <span className="wb-response-card__value" style={{ color: '#F59E0B' }}>
              {data.remainingMtr.toLocaleString()} Mts
            </span>
          </div>
          {data.completionPct !== undefined && (
            <div style={{ marginTop: 8 }}>
              <div className="wb-progress">
                <div
                  className="wb-progress__bar"
                  style={{ width: `${data.completionPct}%` }}
                />
              </div>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginTop: 4,
                  fontSize: 10,
                  color: '#9CA3AF',
                }}
              >
                <span>{data.completionPct}% complete</span>
                {data.estimatedDays && (
                  <span>~{data.estimatedDays} days remaining</span>
                )}
              </div>
            </div>
          )}
        </>
      )}
      {data.activeLooms !== undefined && (
        <>
          <div className="wb-response-card__row">
            <span className="wb-response-card__label">Active Looms</span>
            <span className="wb-response-card__value">
              <span className="wb-badge wb-badge--success">{data.activeLooms}</span>
            </span>
          </div>
          <div className="wb-response-card__row">
            <span className="wb-response-card__label">Idle Looms</span>
            <span className="wb-response-card__value">
              <span className="wb-badge wb-badge--warning">{data.idleLooms}</span>
            </span>
          </div>
        </>
      )}
      {data.efficiency !== undefined && (
        <div className="wb-response-card__row">
          <span className="wb-response-card__label">Efficiency</span>
          <span className="wb-response-card__value">{data.efficiency}%</span>
        </div>
      )}
      {data.items && data.items.length > 0 && (
        <table className="wb-card-table" style={{ marginTop: 8 }}>
          <thead>
            <tr>
              {data.items[0].loomNo && <th>Loom</th>}
              {data.items[0].designNo && <th>Design</th>}
              <th>Meters</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((item, i) => (
              <tr key={i}>
                {item.loomNo && <td>{item.loomNo}</td>}
                {item.designNo && <td>{item.designNo}</td>}
                <td>{item.meters}</td>
                <td>
                  <span
                    className={`wb-badge ${
                      item.status === 'Running' || item.status === 'Completed'
                        ? 'wb-badge--success'
                        : item.status === 'Idle'
                        ? 'wb-badge--warning'
                        : 'wb-badge--neutral'
                    }`}
                  >
                    {item.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  </div>
);

/* ─── Quality Card ────────────────────────────────────────── */

const QualityCard = ({ data }) => (
  <div className="wb-response-card">
    <div className="wb-response-card__header">
      <div
        className="wb-response-card__header-icon"
        style={{ background: '#FEF3C7', color: '#92400E' }}
      >
        <ClipboardCheck size={14} />
      </div>
      <p className="wb-response-card__header-title">
        Pending QC — {data.totalPending} items
      </p>
    </div>
    <div className="wb-response-card__body" style={{ padding: 0 }}>
      <table className="wb-card-table">
        <thead>
          <tr>
            <th>Design No.</th>
            <th>Meters</th>
            <th>Stage</th>
            <th>Priority</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((item, i) => (
            <tr key={i}>
              <td>
                <div style={{ fontWeight: 600 }}>{item.designNo}</div>
                <div style={{ fontSize: 10, color: '#9CA3AF' }}>
                  {item.designNo}
                </div>
              </td>
              <td>{item.meters}</td>
              <td style={{ fontSize: 11 }}>{item.stage}</td>
              <td>
                <span
                  className={`wb-badge ${
                    item.priority === 'High'
                      ? 'wb-badge--error'
                      : item.priority === 'Medium'
                      ? 'wb-badge--warning'
                      : 'wb-badge--neutral'
                  }`}
                >
                  {item.priority}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </div>
);

/* ─── Dispatch Card ───────────────────────────────────────── */

const DispatchCard = ({ data }) => (
  <div className="wb-response-card">
    <div className="wb-response-card__header">
      <div
        className="wb-response-card__header-icon"
        style={{ background: '#DBEAFE', color: '#1E40AF' }}
      >
        <Truck size={14} />
      </div>
      <p className="wb-response-card__header-title">Dispatch Overview</p>
    </div>
    <div className="wb-response-card__body">
      <div style={{ display: 'flex', gap: 8, marginBottom: 10 }}>
        <div
          style={{
            flex: 1,
            padding: '8px 10px',
            background: '#FEF3C7',
            borderRadius: 8,
            textAlign: 'center',
          }}
        >
          <div style={{ fontSize: 16, fontWeight: 700, color: '#92400E' }}>
            {data.readyToDispatch}
          </div>
          <div style={{ fontSize: 10, color: '#92400E' }}>Ready</div>
        </div>
        <div
          style={{
            flex: 1,
            padding: '8px 10px',
            background: '#DBEAFE',
            borderRadius: 8,
            textAlign: 'center',
          }}
        >
          <div style={{ fontSize: 16, fontWeight: 700, color: '#1E40AF' }}>
            {data.inTransit}
          </div>
          <div style={{ fontSize: 10, color: '#1E40AF' }}>In Transit</div>
        </div>
        <div
          style={{
            flex: 1,
            padding: '8px 10px',
            background: '#D1FAE5',
            borderRadius: 8,
            textAlign: 'center',
          }}
        >
          <div style={{ fontSize: 16, fontWeight: 700, color: '#065F46' }}>
            {data.deliveredToday}
          </div>
          <div style={{ fontSize: 10, color: '#065F46' }}>Delivered</div>
        </div>
      </div>
      <table className="wb-card-table">
        <thead>
          <tr>
            <th>Design No.</th>
            <th>Meters</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((item, i) => (
            <tr key={i}>
              <td>
                <div style={{ fontWeight: 600 }}>{item.designNo || item.orderId}</div>
                <div style={{ fontSize: 10, color: '#9CA3AF' }}>
                  {item.customer}
                </div>
              </td>
              <td>{item.meters}</td>
              <td>
                <span
                  className={`wb-badge ${
                    item.status === 'Delivered'
                      ? 'wb-badge--success'
                      : item.status === 'In Transit'
                      ? 'wb-badge--info'
                      : 'wb-badge--warning'
                  }`}
                >
                  {item.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </div>
);

/* ─── Invoice Card ────────────────────────────────────────── */

const InvoiceCard = ({ data }) => (
  <div className="wb-response-card">
    <div className="wb-response-card__header">
      <div
        className="wb-response-card__header-icon"
        style={{ background: '#FEE2E2', color: '#991B1B' }}
      >
        <FileText size={14} />
      </div>
      <p className="wb-response-card__header-title">
        Invoice {data.invoiceId}
      </p>
    </div>
    <div className="wb-response-card__body">
      <div className="wb-response-card__row">
        <span className="wb-response-card__label">Customer</span>
        <span className="wb-response-card__value">{data.customer}</span>
      </div>
      <div className="wb-response-card__row">
        <span className="wb-response-card__label">Design</span>
        <span className="wb-response-card__value">{data.designNo}</span>
      </div>
      <div className="wb-response-card__row">
        <span className="wb-response-card__label">Date</span>
        <span className="wb-response-card__value">{data.date}</span>
      </div>
      <div className="wb-response-card__row">
        <span className="wb-response-card__label">Meters</span>
        <span className="wb-response-card__value">{data.meters} Mts</span>
      </div>
      <div className="wb-response-card__row">
        <span className="wb-response-card__label">Rate</span>
        <span className="wb-response-card__value">₹{data.rate}/Mt</span>
      </div>
      <div
        className="wb-response-card__row"
        style={{
          background: '#F9FAFB',
          margin: '4px -14px 0',
          padding: '8px 14px',
          borderTop: '1px solid #E5E7EB',
        }}
      >
        <span className="wb-response-card__label" style={{ fontWeight: 600 }}>
          Grand Total
        </span>
        <span
          className="wb-response-card__value"
          style={{ fontSize: 14, color: '#1B7F5A' }}
        >
          ₹{data.grandTotal.toLocaleString()}
        </span>
      </div>
      <div style={{ marginTop: 8, textAlign: 'right' }}>
        <span
          className={`wb-badge ${
            data.status === 'Paid' ? 'wb-badge--success' : 'wb-badge--warning'
          }`}
        >
          {data.status}
        </span>
      </div>
    </div>
  </div>
);

/* ─── Document Card ───────────────────────────────────────── */

const DocumentCard = ({ data }) => (
  <div className="wb-response-card">
    <div className="wb-response-card__header">
      <div
        className="wb-response-card__header-icon"
        style={{ background: '#DBEAFE', color: '#1E40AF' }}
      >
        <Search size={14} />
      </div>
      <p className="wb-response-card__header-title">{data.documentType}</p>
    </div>
    <div className="wb-response-card__body">
      {/* Single document */}
      {data.documentId && (
        <>
          <div className="wb-response-card__row">
            <span className="wb-response-card__label">Document ID</span>
            <span className="wb-response-card__value">{data.documentId}</span>
          </div>
          {data.customer && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Customer</span>
              <span className="wb-response-card__value">{data.customer}</span>
            </div>
          )}
          {data.supplier && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Supplier</span>
              <span className="wb-response-card__value">{data.supplier}</span>
            </div>
          )}
          {data.designNo && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Design</span>
              <span className="wb-response-card__value">{data.designNo}</span>
            </div>
          )}
          {data.yarnType && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Yarn Type</span>
              <span className="wb-response-card__value">{data.yarnType}</span>
            </div>
          )}
          {data.quantity && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Quantity</span>
              <span className="wb-response-card__value">{data.quantity}</span>
            </div>
          )}
          {data.meters && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Meters</span>
              <span className="wb-response-card__value">{data.meters} Mts</span>
            </div>
          )}
          {data.date && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Date</span>
              <span className="wb-response-card__value">{data.date}</span>
            </div>
          )}
          {data.status && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Status</span>
              <span className="wb-response-card__value">
                <span
                  className={`wb-badge ${
                    data.status === 'Dispatched' || data.status === 'Confirmed'
                      ? 'wb-badge--success'
                      : data.status === 'Pending'
                      ? 'wb-badge--warning'
                      : 'wb-badge--neutral'
                  }`}
                >
                  {data.status}
                </span>
              </span>
            </div>
          )}
          {data.totalAmount && (
            <div className="wb-response-card__row">
              <span className="wb-response-card__label">Total Amount</span>
              <span className="wb-response-card__value" style={{ color: '#1B7F5A' }}>
                {data.totalAmount}
              </span>
            </div>
          )}
        </>
      )}

      {/* List of documents (e.g. yarn return slips) */}
      {data.items && data.items.length > 0 && (
        <table className="wb-card-table">
          <thead>
            <tr>
              <th>Slip</th>
              <th>Supplier</th>
              <th>Qty</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((item, i) => (
              <tr key={i}>
                <td>
                  <div style={{ fontWeight: 600 }}>{item.slipNo}</div>
                  <div style={{ fontSize: 10, color: '#9CA3AF' }}>
                    {item.date}
                  </div>
                </td>
                <td>{item.supplier}</td>
                <td>{item.quantity}</td>
                <td>
                  <span className="wb-badge wb-badge--warning">
                    {item.reason}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  </div>
);

/* ─── Order List Card ─────────────────────────────────────── */

const OrderListCard = ({ data }) => (
  <div className="wb-response-card">
    <div className="wb-response-card__header">
      <div
        className="wb-response-card__header-icon"
        style={{ background: '#FEE2E2', color: '#991B1B' }}
      >
        <AlertTriangle size={14} />
      </div>
      <p className="wb-response-card__header-title">
        {data.cardTitle} — {data.totalCount}
      </p>
    </div>
    <div className="wb-response-card__body" style={{ padding: 0 }}>
      <table className="wb-card-table">
        <thead>
          <tr>
            <th>Design No.</th>
            <th>Meters</th>
            <th>Delay</th>
            <th>Stage</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((item, i) => (
            <tr key={i}>
              <td>
                <div style={{ fontWeight: 600 }}>{item.designNo}</div>
                <div style={{ fontSize: 10, color: '#9CA3AF' }}>
                  {item.customer}
                </div>
              </td>
              <td style={{ fontSize: 11 }}>{item.meters}</td>
              <td>
                <span className="wb-badge wb-badge--error">
                  {item.delayDays}d
                </span>
              </td>
              <td style={{ fontSize: 11 }}>{item.stage}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </div>
);

export default WorkflowCard;
