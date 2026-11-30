import { RefreshCw } from "lucide-react";
import type { AIHealthStatus, HealthStatus } from "../types/api";

interface SettingsPageProps {
  backendHealth: HealthStatus | null;
  aiHealth: AIHealthStatus | null;
  topK: number;
  onChangeTopK: (value: number) => void;
  onRefreshHealth: () => void;
}

export function SettingsPage({
  backendHealth,
  aiHealth,
  topK,
  onChangeTopK,
  onRefreshHealth,
}: SettingsPageProps) {
  return (
    <div className="page-container scroll-page">
      <header className="page-header">
        <div>
          <h1>Settings &amp; System Status</h1>
          <p className="page-subtitle">
            Inspect local FastAPI and Ollama connectivity and configure RAG retrieval defaults.
          </p>
        </div>
        <button type="button" className="btn-secondary" onClick={onRefreshHealth}>
          <RefreshCw size={15} />
          <span>Refresh Status</span>
        </button>
      </header>

      <section className="card">
        <h2>Backend &amp; Local AI Health</h2>
        <div className="status-grid">
          <div className="status-item">
            <span className="muted-text">FastAPI Backend</span>
            <strong>{backendHealth ? backendHealth.status.toUpperCase() : "Unreachable"}</strong>
          </div>
          <div className="status-item">
            <span className="muted-text">Ollama Server</span>
            <strong>
              {aiHealth?.ollama_reachable ? "Connected" : "Offline / Unreachable"}
            </strong>
          </div>
          <div className="status-item">
            <span className="muted-text">Chat Model ({aiHealth?.chat_model ?? "llama3.2"})</span>
            <strong>
              {aiHealth?.chat_model_available ? "Available" : "Missing / Offline"}
            </strong>
          </div>
          <div className="status-item">
            <span className="muted-text">
              Embed Model ({aiHealth?.embed_model ?? "nomic-embed-text"})
            </span>
            <strong>
              {aiHealth?.embed_model_available ? "Available" : "Missing / Offline"}
            </strong>
          </div>
        </div>
        {aiHealth?.message && <p className="muted-text mt-2">{aiHealth.message}</p>}
      </section>

      <section className="card">
        <h2>Retrieval Preferences</h2>
        <label className="inline-field">
          <span>Default Top-K Chunks Retrieved:</span>
          <select value={topK} onChange={(e) => onChangeTopK(Number(e.target.value))}>
            <option value={3}>3 chunks</option>
            <option value={5}>5 chunks (recommended)</option>
            <option value={8}>8 chunks</option>
            <option value={10}>10 chunks</option>
          </select>
        </label>
      </section>

      <section className="card">
        <h2>Local Ollama Setup (Windows 11 PowerShell)</h2>
        <pre className="code-snippet">
{`ollama serve
ollama pull llama3.2
ollama pull nomic-embed-text`}
        </pre>
      </section>
    </div>
  );
}

