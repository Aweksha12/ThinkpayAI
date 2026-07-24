import React, { useState, useEffect } from 'react';
import TransactionForm from './components/TransactionForm';
import ScoreDisplay from './components/ScoreDisplay';
import { TransactionPayload, ScoringResponse, checkHealth, submitTransaction } from './services/api';
import './App.css';

const App: React.FC = () => {
  const [result, setResult] = useState<ScoringResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [apiStatus, setApiStatus] = useState<'checking' | 'online' | 'offline'>('checking');

  useEffect(() => {
    const pingAPI = async () => {
      try {
        await checkHealth();
        setApiStatus('online');
      } catch {
        setApiStatus('offline');
      }
    };
    pingAPI();
    const interval = setInterval(pingAPI, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleSubmit = async (payload: TransactionPayload) => {
    console.log("=== FORM SUBMIT TRIGGERED ===");
    console.log("Payload:", JSON.stringify(payload, null, 2));
    setIsLoading(true);
    setError(null);
    try {
      const data = await submitTransaction(payload);
      console.log("SUCCESS - Full response:", JSON.stringify(data, null, 2));
      console.log("Regret score from response:", data.regret_score);
      console.log("Friction action from response:", data.friction_decision.action);
      setResult(data);
    } catch (err) {
      console.error("=== SUBMIT ERROR ===");
      console.error("Error type:", typeof err);
      console.error("Error message:", err);
      if (err instanceof Error) {
        console.error("Error name:", err.name);
        console.error("Error stack:", err.stack);
      }
      setError(err instanceof Error ? err.message : 'Failed to analyze transaction');
    } finally {
      setIsLoading(false);
      console.log("=== SUBMIT COMPLETE ===");
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1>ThinkPay AI</h1>
          <p>Explainable Fraud-Risk Scoring for Digital Payments</p>
        </div>
        <div className="api-status">
          <span className={`status-dot ${apiStatus}`}></span>
          <span>API: {apiStatus === 'checking' ? 'Checking...' : apiStatus}</span>
        </div>
      </header>

      <main className="app-main">
        {apiStatus === 'offline' && (
          <div className="api-warning">
            <p>⚠️ Backend API is not running. Please start the FastAPI server:</p>
            <code>cd backend && pip install -r requirements.txt && uvicorn main:app --reload</code>
          </div>
        )}

        {error && (
          <div className="error-message">
            <p>Error: {error}</p>
            <button onClick={handleReset}>Try Again</button>
          </div>
        )}

        {result ? (
          <ScoreDisplay result={result} onReset={handleReset} />
        ) : (
          <div className="form-container">
            <TransactionForm onSubmit={handleSubmit} isLoading={isLoading} />
            <div className="info-panel">
              <h3>About ThinkPay AI</h3>
              <p>
                ThinkPay AI computes a <strong>Regret Score (0-100)</strong> representing
                the risk that a first-time payment is fraudulent, specifically
                Authorized Push Payment (APP) fraud.
              </p>
              <h4>How it works</h4>
              <ul>
                <li><strong>Context Intelligence</strong> - Analyzes payment metadata and UPI patterns</li>
                <li><strong>Network Trust</strong> - Uses EigenTrust algorithm for recipient trust diffusion</li>
                <li><strong>Behavioral Anomaly</strong> - Detects deviations from payer baseline</li>
              </ul>
              <h4>Cooling Intelligence</h4>
              <ul>
                <li>Score 70-89 → Soft Warning</li>
                <li>Score ≥ 90 → Temporary Hold (with override after 15 min)</li>
              </ul>
              <div className="disclaimer-box">
                <strong>Important:</strong> This is a scoring/demo interface, not a real payment rail.
                No actual money is transferred.
              </div>
            </div>
          </div>
        )}
      </main>

      <footer className="app-footer">
        <p>ThinkPay AI Prototype | Synthetic Data Only | Production requires PSP/NPCI integration</p>
      </footer>
    </div>
  );
};

export default App;
