import { useCallback, useEffect, useState } from "react";
import {
  deleteDocument,
  extractApiError,
  listDocuments,
  semanticSearch,
  uploadDocument,
} from "../services/apiClient";
import type { DocumentItem, SourceCitation } from "../types/api";

export function useDocuments(topK: number) {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [docError, setDocError] = useState<string | null>(null);
  const [docStatusMessage, setDocStatusMessage] = useState<string | null>(null);

  const refreshDocuments = useCallback(async () => {
    try {
      const res = await listDocuments();
      setDocuments(res.documents);
    } catch {
      // Handled gracefully during initial startup
    }
  }, []);

  useEffect(() => {
    void refreshDocuments();
  }, [refreshDocuments]);

  const handleUploadDocument = useCallback(
    async (file: File) => {
      setIsUploading(true);
      setDocError(null);
      setDocStatusMessage(null);
      try {
        const res = await uploadDocument(file);
        setDocStatusMessage(res.message);
        await refreshDocuments();
      } catch (err) {
        setDocError(extractApiError(err, "Document upload failed."));
        await refreshDocuments();
      } finally {
        setIsUploading(false);
      }
    },
    [refreshDocuments]
  );

  const handleDeleteDocument = useCallback(async (documentId: string) => {
    setDocError(null);
    setDocStatusMessage(null);
    try {
      await deleteDocument(documentId);
      setDocuments((prev) => prev.filter((d) => d.id !== documentId));
      setDocStatusMessage("Document removed from SQLite and ChromaDB.");
    } catch (err) {
      setDocError(extractApiError(err, "Failed to delete document."));
    }
  }, []);

  const handleSemanticSearch = useCallback(
    async (query: string): Promise<SourceCitation[]> => {
      setDocError(null);
      try {
        const res = await semanticSearch({ query, top_k: topK });
        return res.results;
      } catch (err) {
        setDocError(extractApiError(err, "Semantic search failed."));
        return [];
      }
    },
    [topK]
  );

  return {
    documents,
    isUploading,
    docError,
    docStatusMessage,
    refreshDocuments,
    handleUploadDocument,
    handleDeleteDocument,
    handleSemanticSearch,
  };
}

