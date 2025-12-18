import React from 'react';
import './DataDisplay.css';

const DataDisplay = ({ data }) => {
  if (!data || !data.success) {
    return null;
  }

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    try {
      const d = new Date(dateStr);
      return d.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      });
    } catch (e) {
      return dateStr;
    }
  };

  const formatAmount = (amt) => {
    if (!amt) return 'N/A';
    return `₹${amt.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  const d = data.data || {};

  return (
    <div className="data-display">
      <h2 className="data-title">Extracted Information</h2>
      <div className="data-grid">
        <div className="data-item">
          <span className="data-label">Issuer:</span>
          <span className="data-value">{d.issuer || 'N/A'}</span>
        </div>
        
        <div className="data-item">
          <span className="data-label">Card Last 4 Digits:</span>
          <span className="data-value">{d.card_last_4_digits || 'N/A'}</span>
        </div>
        
        <div className="data-item">
          <span className="data-label">Billing Cycle:</span>
          <span className="data-value">{d.billing_cycle || 'N/A'}</span>
        </div>
        
        <div className="data-item">
          <span className="data-label">Total Amount Due:</span>
          <span className="data-value amount">{formatAmount(d.total_amount_due)}</span>
        </div>
        
        <div className="data-item">
          <span className="data-label">Payment Due Date:</span>
          <span className="data-value">{formatDate(d.payment_due_date)}</span>
        </div>
        
        {d.credit_limit && (
          <div className="data-item">
            <span className="data-label">Credit Limit:</span>
            <span className="data-value">{formatAmount(d.credit_limit)}</span>
          </div>
        )}
      </div>
      
      <div className="parser-info">
        <small>Parsed using: {data.parser}</small>
      </div>
    </div>
  );
};

export default DataDisplay;

