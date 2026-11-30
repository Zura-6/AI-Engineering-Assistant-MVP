import { FormEvent, useState } from "react";
import { AlertCircle, CheckCircle2, FlaskConical, Loader2, SkipForward } from "lucide-react";
import type { ResearchResponse } from "../types/api";
import { SourceCitations } from "../components/SourceCitations";

interface ResearchPageProps {
  onRunResearch: (params: {
    question: string;
    top_k: number;
    min_score: number;
  }) => Promise<ResearchResponse>;
}

export function ResearchPage({ onRunResearch }: ResearchPageProps) {
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(6);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ResearchResponse | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const trimmed = question.trim();
    if (trimmed.length < 3 || isRunning) return;
    setIsRunning(true);
    setError(null);
    try {
      const res = await onRunResearch({ question: trimmed, top_k: topK, min_score: 0.2 });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research workflow failed.");
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="page-container scroll-page">
      <header className="page-header">
        <div>
          <h1>Engineering Research Assistant</h1>
          <p className="page-subtitle">
            Controlled 4-step documentation research workflow: Embed → Search → Collect →
            Synthesize.
          </p>
        </div>
      </header>

      <section className="card">
        <form onSubmit={handleSubmit} className="research-form">
          <label htmlFor="research-question" className="field-label">
            Engineering Research Question
          </label>
          <textarea
            id="research-question"
            rows={3}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. How does our system handle retries, timeouts, and vector database cleanup?"
            disabled={isRunning}
          />
          <div className="research-actions">
            <label className="inline-field">
              <span>Passages (top-k):</span>
              <select
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                disabled={isRunning}
              >
                <option value={4}>4</option>
                <option value={6}>6</option>
                <option value={10}>10</option>
              </select>
            </label>
            <button
              type="submit"
              className="btn-primary"
              disabled={isRunning || question.trim().length < 3}
            >
              {isRunning ? (
                <>
                  <Loader2 size={16} className="spin" />
                  <span>Running Workflow...</span>
                </>
              ) : (
                <>
                  <FlaskConical size={16} />
                  <span>Run Research</span>
                </>
              )}
            </button>
          </div>
        </form>

        {error && (
          <div className="error-banner" role="alert">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}
      </section>

      {result && (
        <>
          <section className="card">
            <h2>Workflow Execution Steps</h2>
            <div className="steps-timeline">
              {result.steps.map((step) => (
                <div key={step.step_number} className="step-row">
                  <div className="step-icon">
                    {step.status === "completed" ? (
                      <CheckCircle2 size={16} className="text-success" />
                    ) : (
                      <SkipForward size={16} className="text-warning" />
                    )}
                  </div>
                  <div>
                    <div className="step-title">
                      Step {step.step_number}: {step.name}{" "}
                      <span className={`status-pill status-${step.status}`}>
                        {step.status}
                      </span>
                    </div>
                    <div className="muted-text">{step.detail}</div>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="card">
            <h2>Structured Findings</h2>
            <div className="findings-block">
              <h3>Summary</h3>
              <p>{result.summary}</p>
            </div>

            {result.key_findings.length > 0 && (
              <div className="findings-block">
                <h3>Key Findings</h3>
                <ul>
                  {result.key_findings.map((item, idx) => (
                    <li key={idx}>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.gaps_and_limitations.length > 0 && (
              <div className="findings-block">
                <h3>Gaps &amp; Limitations</h3>
                <ul>
                  {result.gaps_and_limitations.map((item, idx) => (
                    <li key={idx}>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            <SourceCitations sources={result.sources} />
          </section>
        </>
      )}
    </div>
  );
}

