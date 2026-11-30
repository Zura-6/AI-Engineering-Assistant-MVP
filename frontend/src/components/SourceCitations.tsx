import { useState } from "react";
import { ChevronDown, ChevronRight, FileText } from "lucide-react";
import type { SourceCitation } from "../types/api";

interface SourceCitationsProps {
  sources: SourceCitation[];
}

export function SourceCitations({ sources }: SourceCitationsProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  if (!sources || sources.length === 0) {
    return null;
  }

  return (
    <section className="citations-panel" aria-label="Source citations">
      <div className="citations-header">
        <FileText size={14} />
        <span>Sources ({sources.length})</span>
      </div>
      <div className="citations-list">
        {sources.map((src) => {
          const isOpen = expandedId === `${src.document_id}-${src.chunk_index}`;
          const key = `${src.document_id}-${src.chunk_index}`;
          return (
            <div key={key} className="citation-card">
              <button
                type="button"
                className="citation-toggle"
                onClick={() => setExpandedId(isOpen ? null : key)}
                aria-expanded={isOpen}
              >
                <span className="citation-title">
                  {isOpen ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                  <strong>[{src.citation_id}]</strong> {src.filename}
                </span>
                <span className="citation-meta">
                  {src.page_number !== null ? `Page ${src.page_number} · ` : ""}
                  Chunk {src.chunk_index} · Score {(src.score * 100).toFixed(0)}%
                </span>
              </button>
              {isOpen && <p className="citation-excerpt">{src.excerpt}</p>}
            </div>
          );
        })}
      </div>
    </section>
  );
}

