import { FormEvent, useState } from "react";
import { AlertCircle, Bot, Check, Copy, FlaskConical, Loader2 } from "lucide-react";
import type { AgentResearchResponse, ResearchResponse } from "../types/api";
import { SourceCitations } from "../components/SourceCitations";
import { runAgentResearch } from "../services/apiClient";

interface ResearchPageProps {
  onRunResearch: (params: {
    question: string;
    top_k: number;
    min_score: number;
  }) => Promise<ResearchResponse>;
}

export function ResearchPage({ onRunResearch }: ResearchPageProps) {
  const [mode, setMode] = useState<"agent" | "workflow">("agent");
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(6);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [workflowResult, setWorkflowResult] = useState<ResearchResponse | null>(null);
  const [agentResult, setAgentResult] = useState<AgentResearchResponse | null>(null);
  const [copied, setCopied] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const trimmed = question.trim();
    if (trimmed.length < 3 || isRunning) return;
    setIsRunning(true);
    setError(null);
    try {
      if (mode === "agent") {
        const res = await runAgentResearch({ question: trimmed, max_iterations: 4 });
        setAgentResult(res);
      } else {
        const res = await onRunResearch({ question: trimmed, top_k: topK, min_score: 0.2 });
        setWorkflowResult(res);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research execution failed.");
    } finally {
      setIsRunning(false);
    }
  };

  const handleCopyAgentReport = async () => {
    if (!agentResult) return;
    const r = agentResult.report;
    const md = [
      `# Research Report: ${r.research_question}`,
      `\n## Methodology\n${r.methodology}`,
      `\n## Findings\n${r.findings.map((f) => `- ${f}`).join("\n")}`,
      `\n## Conclusion\n${r.conclusion}`,
    ].join("\n");
    try {
      await navigator.clipboard.writeText(md);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Clipboard unavailable
    }
  };

  return (
    <div className="page-container scroll-page">
      <header className="page-header">
        <div>
          <h1>Engineering Research Workspace</h1>
          <p className="page-subtitle">
            Choose between the Tool-Using Research Agent or the 4-Step Workflow.
          </p>
        </div>
        <div className="mode-switch">
          <button
            type="button"
            className={`btn-secondary ${mode === "agent" ? "active-pill" : ""}`}
            onClick={() => setMode("agent")}
          >
            <Bot size={15} />
            <span>Research Agent</span>
          </button>
          <button
            type="button"
            className={`btn-secondary ${mode === "workflow" ? "active-pill" : ""}`}
            onClick={() => setMode("workflow")}
          >
            <FlaskConical size={15} />
            <span>4-Step Workflow</span>
          </button>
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
            placeholder="e.g. Investigate how authentication and token rotation work in our architecture."
            disabled={isRunning}
          />
          <div className="research-actions">
            {mode === "workflow" ? (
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
            ) : (
              <span className="muted-text">
                Approved tools: search, document details, section reader, comparator
              </span>
            )}
            <button
              type="submit"
              className="btn-primary"
              disabled={isRunning || question.trim().length < 3}
            >
              {isRunning ? (
                <>
                  <Loader2 size={16} className="spin" />
                  <span>Investigating...</span>
                </>
              ) : (
                <>
                  {mode === "agent" ? <Bot size={16} /> : <FlaskConical size={16} />}
                  <span>{mode === "agent" ? "Run Research Agent" : "Run Workflow"}</span>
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

      {mode === "agent" && agentResult && (
        <>
          <section className="card">
            <div className="page-header">
              <h2>Tool Execution Timeline ({agentResult.iterations_executed} step(s))</h2>
              <document-status status={agentResult.status} />
            </div>
            <research-progress
              steps={agentResult.tool_calls.map((tc) => ({
                label: `Iteration ${tc.iteration}: ${tc.tool_name} (${tc.duration_ms}ms)`,
                status: tc.status,
                detail: tc.error ? `${tc.result_summary} (${tc.error})` : tc.result_summary,
              }))}
            />
          </section>

          <section className="card">
            <div className="page-header">
              <h2>Technical Research Report</h2>
              <button type="button" className="btn-secondary" onClick={handleCopyAgentReport}>
                {copied ? <Check size={14} /> : <Copy size={14} />}
                <span>{copied ? "Copied Markdown" : "Copy Report"}</span>
              </button>
            </div>
            <div className="findings-block">
              <h3>Methodology</h3>
              <p>{agentResult.report.methodology}</p>
            </div>
            {agentResult.report.findings.length > 0 && (
              <div className="findings-block">
                <h3>Findings</h3>
                <ul>
                  {agentResult.report.findings.map((f, i) => (
                    <li key={i}>{f}</li>
                  ))}
                </ul>
              </div>
            )}
            <div className="findings-block">
              <h3>Conclusion</h3>
              <p>{agentResult.report.conclusion}</p>
            </div>
            {agentResult.report.limitations.length > 0 && (
              <div className="findings-block">
                <h3>Limitations</h3>
                <ul>
                  {agentResult.report.limitations.map((l, i) => (
                    <li key={i}>{l}</li>
                  ))}
                </ul>
              </div>
            )}
            <SourceCitations sources={agentResult.report.source_references} />
          </section>
        </>
      )}

      {mode === "workflow" && workflowResult && (
        <>
          <section className="card">
            <h2>Workflow Execution Steps</h2>
            <research-progress
              steps={workflowResult.steps.map((s) => ({
                label: `Step ${s.step_number}: ${s.name}`,
                status: s.status,
                detail: s.detail,
              }))}
            />
          </section>

          <section className="card">
            <h2>Structured Findings</h2>
            <div className="findings-block">
              <h3>Summary</h3>
              <p>{workflowResult.summary}</p>
            </div>
            {workflowResult.key_findings.length > 0 && (
              <div className="findings-block">
                <h3>Key Findings</h3>
                <ul>
                  {workflowResult.key_findings.map((item, idx) => (
                    <li key={idx}>{item}</li>
                  ))}
                </ul>
              </div>
            )}
            {workflowResult.gaps_and_limitations.length > 0 && (
              <div className="findings-block">
                <h3>Gaps &amp; Limitations</h3>
                <ul>
                  {workflowResult.gaps_and_limitations.map((item, idx) => (
                    <li key={idx}>{item}</li>
                  ))}
                </ul>
              </div>
            )}
            <SourceCitations sources={workflowResult.sources} />
          </section>
        </>
      )}
    </div>
  );
}

