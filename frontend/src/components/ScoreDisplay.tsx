import React from 'react';
import { ScoringResponse } from '../services/api';

interface ScoreDisplayProps {
  result: ScoringResponse | null;
  onReset: () => void;
}

const ScoreDisplay: React.FC<ScoreDisplayProps> = ({ result, onReset }) => {
  if (!result) return null;

  const getScoreColor = (score: number): string => {
    if (score >= 90) return '#dc2626';
    if (score >= 70) return '#f59e0b';
    if (score >= 40) return '#3b82f6';
    return '#22c55e';
  };

  const getRiskTierColor = (tier: string): string => {
    if (tier.includes('HIGH')) return '#dc2626';
    if (tier.includes('MEDIUM')) return '#f59e0b';
    if (tier.includes('LOW')) return '#3b82f6';
    return '#22c55e';
  };

  const getFrictionStyle = (action: string): React.CSSProperties => {
    if (action === 'TEMPORARY HOLD') {
      return {
        backgroundColor: '#fef2f2',
        borderColor: '#dc2626',
        color: '#dc2626'
      };
    }
    if (action === 'SOFT WARNING') {
      return {
        backgroundColor: '#fffbeb',
        borderColor: '#f59e0b',
        color: '#92400e'
      };
    }
    return {
      backgroundColor: '#f0fdf4',
      borderColor: '#22c55e',
      color: '#166534'
    };
  };

  return (
    <div className="score-display">
      <div className="score-header">
        <button onClick={onReset} className="reset-btn">← New Transaction</button>
      </div>

      <div className="score-main">
        <div className="regret-score-section">
          <h3>Regret Score</h3>
          <div
            className="score-circle"
            style={{ borderColor: getScoreColor(result.regret_score) }}
          >
            <span className="score-value" style={{ color: getScoreColor(result.regret_score) }}>
              {result.regret_score}
            </span>
            <span className="score-label">/ 100</span>
          </div>
          <div
            className="risk-tier"
            style={{ backgroundColor: getRiskTierColor(result.risk_tier) }}
          >
            {result.risk_tier}
          </div>
        </div>

        <div className="trust-score-section">
          <h3>Recipient Trust Score</h3>
          <div className="trust-value">
            {(result.recipient_trust_score * 100).toFixed(1)}%
          </div>
          <div className="trust-bar">
            <div
              className="trust-fill"
              style={{
                width: `${result.recipient_trust_score * 100}%`,
                backgroundColor: result.recipient_trust_score < 0.3 ? '#dc2626' :
                                result.recipient_trust_score < 0.5 ? '#f59e0b' : '#22c55e'
              }}
            />
          </div>
        </div>
      </div>

      <div className="friction-section" style={getFrictionStyle(result.friction_decision.action)}>
        <div className="friction-header">
          <span className="friction-icon">
            {result.friction_decision.action === 'TEMPORARY HOLD' ? '⏸️' :
             result.friction_decision.action === 'SOFT WARNING' ? '⚠️' : '✓'}
          </span>
          <span className="friction-action">{result.friction_decision.action}</span>
        </div>
        <p className="friction-message">{result.friction_decision.message}</p>
        {result.friction_decision.can_override && (
          <button className="override-btn">
            Override after {result.friction_decision.wait_minutes} minutes
          </button>
        )}
      </div>

      <div className="factors-section">
        <h3>Top Contributing Factors</h3>
        <div className="factors-list">
          {result.contributing_factors.map((factor, index) => (
            <div key={index} className="factor-item">
              <div className="factor-info">
                <span className="factor-name">{factor.factor}</span>
                <span className="factor-category">{factor.category}</span>
              </div>
              <span className="factor-contribution" style={{ color: '#dc2626' }}>
                +{factor.contribution}
              </span>
            </div>
          ))}
        </div>
      </div>

      <div className="signals-grid">
        <div className="signal-card">
          <h4>Context Intelligence</h4>
          <ul>
            {Object.entries(result.context_signals).map(([key, value]) => (
              <li key={key}>
                <span className="signal-key">{key.replace(/_/g, ' ')}:</span>
                <span className={`signal-value ${value ? 'true' : 'false'}`}>
                  {typeof value === 'boolean' ? (value ? 'Yes' : 'No') : String(value)}
                </span>
              </li>
            ))}
          </ul>
        </div>
        <div className="signal-card">
          <h4>Behavioral Signals</h4>
          <ul>
            {Object.entries(result.behavioral_signals).map(([key, value]) => (
              <li key={key}>
                <span className="signal-key">{key.replace(/_/g, ' ')}:</span>
                <span className={`signal-value ${value ? 'true' : 'false'}`}>
                  {typeof value === 'boolean' ? (value ? 'Yes' : 'No') : String(value)}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="disclaimer">
        <p>
          <strong>Note:</strong> This is a demonstration interface using synthetic data.
          Production deployment would require real PSP/NPCI-level data integration.
        </p>
      </div>
    </div>
  );
};

export default ScoreDisplay;
