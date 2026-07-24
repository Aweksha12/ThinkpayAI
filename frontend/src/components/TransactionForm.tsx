import React, { useState } from 'react';
import { TransactionPayload } from '../services/api';

interface TransactionFormProps {
  onSubmit: (payload: TransactionPayload) => void;
  isLoading: boolean;
}

const TransactionForm: React.FC<TransactionFormProps> = ({ onSubmit, isLoading }) => {
  const [formData, setFormData] = useState<Partial<TransactionPayload>>({
    amount: 0,
    recipient_upi: '',
    recipient_account_age_days: 30,
    payer_id: 'payer_default',
    payer_baseline_spending: 5000,
    payer_baseline_frequency: 5,
    transaction_hour: new Date().getHours(),
    transaction_day_of_week: (new Date().getDay() + 6) % 7,
    is_first_time_payment: true,
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    let parsedValue: string | number | boolean;
    if (type === 'number' || name === 'transaction_hour' || name === 'transaction_day_of_week') {
      parsedValue = parseFloat(value);
      if (isNaN(parsedValue)) parsedValue = 0;
    } else if (type === 'checkbox') {
      parsedValue = (e.target as HTMLInputElement).checked;
    } else {
      parsedValue = value;
    }
    setFormData(prev => ({
      ...prev,
      [name]: parsedValue,
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    console.log("=== TRANSACTION FORM SUBMIT ===");
    console.log("Form data:", JSON.stringify(formData, null, 2));
    if (!formData.recipient_upi || !formData.amount) {
      alert('Please fill in amount and recipient UPI handle');
      return;
    }
    console.log("Form validation passed, calling onSubmit");
    onSubmit(formData as TransactionPayload);
  };

  return (
    <form onSubmit={handleSubmit} className="transaction-form">
      <h2>Transaction Details</h2>

      <div className="form-group">
        <label htmlFor="amount">Amount (₹) *</label>
        <input
          type="number"
          id="amount"
          name="amount"
          value={formData.amount || ''}
          onChange={handleChange}
          placeholder="Enter amount"
          required
          min="1"
        />
      </div>

      <div className="form-group">
        <label htmlFor="recipient_upi">Recipient UPI Handle *</label>
        <input
          type="text"
          id="recipient_upi"
          name="recipient_upi"
          value={formData.recipient_upi || ''}
          onChange={handleChange}
          placeholder="e.g., abcinternship2027@upi"
          required
        />
      </div>

      <div className="form-group">
        <label htmlFor="recipient_account_age_days">Recipient Account Age (Days)</label>
        <input
          type="number"
          id="recipient_account_age_days"
          name="recipient_account_age_days"
          value={formData.recipient_account_age_days || 30}
          onChange={handleChange}
          min="1"
        />
        <small>Days since recipient account was created</small>
      </div>

      <div className="form-group">
        <label htmlFor="payment_purpose">Payment Purpose / Narration <span style={{color: '#9ca3af'}}>(optional, auto-detected)</span></label>
        <textarea
          id="payment_purpose"
          name="payment_purpose"
          value={formData.payment_purpose || ''}
          onChange={handleChange}
          placeholder="e.g., Internship Registration Fee (auto-detected from UPI if blank)"
          rows={3}
        />
      </div>

      <div className="form-group">
        <label htmlFor="payer_baseline_spending">Your Baseline Spending (₹)</label>
        <input
          type="number"
          id="payer_baseline_spending"
          name="payer_baseline_spending"
          value={formData.payer_baseline_spending || 5000}
          onChange={handleChange}
          min="0"
        />
        <small>Your typical transaction amount for comparison</small>
      </div>

      <div className="form-group">
        <label htmlFor="payer_baseline_frequency">Weekly Transaction Frequency</label>
        <input
          type="number"
          id="payer_baseline_frequency"
          name="payer_baseline_frequency"
          value={formData.payer_baseline_frequency || 5}
          onChange={handleChange}
          min="0"
        />
        <small>Typical number of transactions per week</small>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="transaction_hour">Transaction Hour</label>
          <select
            id="transaction_hour"
            name="transaction_hour"
            value={formData.transaction_hour || 12}
            onChange={handleChange}
          >
            {Array.from({ length: 24 }, (_, i) => (
              <option key={i} value={i}>{i.toString().padStart(2, '0')}:00</option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="transaction_day_of_week">Day of Week</label>
          <select
            id="transaction_day_of_week"
            name="transaction_day_of_week"
            value={formData.transaction_day_of_week || 0}
            onChange={handleChange}
          >
            <option value={0}>Monday</option>
            <option value={1}>Tuesday</option>
            <option value={2}>Wednesday</option>
            <option value={3}>Thursday</option>
            <option value={4}>Friday</option>
            <option value={5}>Saturday</option>
            <option value={6}>Sunday</option>
          </select>
        </div>
      </div>

      <div className="form-group checkbox-group">
        <label>
          <input
            type="checkbox"
            name="is_first_time_payment"
            checked={formData.is_first_time_payment || false}
            onChange={handleChange}
          />
          This is my first payment to this recipient
        </label>
      </div>

      <button type="submit" disabled={isLoading} className="submit-btn">
        {isLoading ? 'Analyzing...' : 'Analyze Transaction Risk'}
      </button>
    </form>
  );
};

export default TransactionForm;
