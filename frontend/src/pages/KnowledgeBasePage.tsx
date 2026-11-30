import { ChangeEvent, FormEvent, useRef, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileUp,
  Loader2,
  Search,
  Trash2,
} from "lucide-react";
import type { DocumentItem, SourceCitation } from "../types/api";
import { SourceCitations } from "../components/SourceCitations";

interface KnowledgeBasePageProps {
  documents: DocumentItem[];
  isUploading: boolean;
  error: string | null;
  statusMessage: string | null;
  onUpload: (file: File) => Promise<void>;
  onDelete: (documentId: string) => Promise<void>;
  onSearch: (query: string) => Promise<SourceCitation[]>;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function KnowledgeBasePage({
  documents,
  isUploading,
  error,
  statusMessage,
  onUpload,
  onDelete,
  onSearch,
}: KnowledgeBasePageProps) {
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<SourceCitation[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [searchNotice, setSearchNotice] = useState<string | null>(null);

  const handleFileChange = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    await onUpload(file);
    e.target.value = "";
  };

  const handleSearchSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const trimmed = searchQuery.trim();
    if (!trimmed) return;
    setIsSearching(true);
    setSearchNotice(null);
    try {
      const results = await onSearch(trimmed);
      setSearchResults(results);
      if (results.length === 0) {
        setSearchNotice("No matching chunks found in the knowledge base.");
      }
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <div className="page-container scroll-page">
      <header className="page-header">
        <div>
          <h1>Knowledge Base</h1>
          <p className="page-subtitle">
            Upload PDF, TXT, or Markdown technical documents to index them into ChromaDB.
          </p>
        </div>
      </header>

      <section className="card upload-card">
        <div className="upload-area">
          <FileUp size={26} className="upload-icon" />
          <div>
            <h3>Upload Technical Document</h3>
            <p className="muted-text">
              Supported formats: <strong>.pdf, .txt, .md</strong> (max 10 MB). Duplicate content
              is automatically detected via SHA-256 hash.
            </p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,.md,.markdown"
            onChange={handleFileChange}
            className="hidden-file-input"
            aria-label="Upload document file"
          />
          <button
            type="button"
            className="btn-primary"
            disabled={isUploading}
            onClick={() => fileInputRef.current?.click()}
          >
            {isUploading ? (
              <>
                <Loader2 size={16} className="spin" />
                <span>Processing...</span>
              </>
            ) : (
              <span>Select File</span>
            )}
          </button>
        </div>

        {statusMessage && (
          <div className="success-banner" role="status">
            <CheckCircle2 size={16} />
            <span>{statusMessage}</span>
          </div>
        )}

        {error && (
          <div className="error-banner" role="alert">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}
      </section>

      <section className="card">
        <h2>Indexed Documents ({documents.length})</h2>
        {documents.length === 0 ? (
          <p className="empty-hint">No documents uploaded yet.</p>
        ) : (
          <div className="doc-table-wrapper">
            <table className="doc-table">
              <thead>
                <tr>
                  <th>Filename</th>
                  <th>Type</th>
                  <th>Size</th>
                  <th>Chunks</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => (
                  <tr key={doc.id}>
                    <td>
                      <div className="doc-name">{doc.filename}</div>
                      {doc.error_message && (
                        <div className="doc-error">{doc.error_message}</div>
                      )}
                    </td>
                    <td className="mono-cell">{doc.file_type.toUpperCase()}</td>
                    <td>{formatBytes(doc.file_size_bytes)}</td>
                    <td>{doc.chunk_count}</td>
                    <td>
                      <span className={`status-pill status-${doc.status}`}>
                        {doc.status}
                      </span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn-danger-sm"
                        onClick={() => onDelete(doc.id)}
                        aria-label={`Delete ${doc.filename}`}
                      >
                        <Trash2 size={14} />
                        <span>Delete</span>
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="card">
        <h2>Semantic Search Playground</h2>
        <form className="search-bar" onSubmit={handleSearchSubmit}>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search indexed chunks semantically..."
            aria-label="Semantic search query"
          />
          <button
            type="submit"
            className="btn-primary"
            disabled={isSearching || !searchQuery.trim()}
          >
            {isSearching ? <Loader2 size={16} className="spin" /> : <Search size={16} />}
            <span>Search</span>
          </button>
        </form>
        {searchNotice && <p className="muted-text">{searchNotice}</p>}
        <SourceCitations sources={searchResults} />
      </section>
    </div>
  );
}

