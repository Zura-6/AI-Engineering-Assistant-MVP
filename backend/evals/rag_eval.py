"""Repeatable RAG evaluation suite with 32 representative questions and real IR metrics."""

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.utils.hybrid_search import reciprocal_rank_fusion, score_bm25, tokenize


@dataclass(frozen=True)
class EvalDocument:
    doc_id: str
    filename: str
    content: str


@dataclass(frozen=True)
class EvalQuestion:
    qid: str
    category: str
    question: str
    expected_doc_ids: list[str]


EVAL_CORPUS: list[EvalDocument] = [
    EvalDocument(
        "doc_auth",
        "auth_architecture.md",
        "Authentication uses short-lived JWT access tokens with 15-minute TTL and HS256 signing. Refresh tokens rotate on every use and expire after 7 days.",
    ),
    EvalDocument(
        "doc_resilience",
        "resilience_policy.md",
        "Outbound HTTP clients must configure a 30s timeout and exponential backoff retries (max 3 attempts) for 502 and 503 responses. Circuit breaker opens after 5 consecutive failures.",
    ),
    EvalDocument(
        "doc_storage",
        "storage_design.md",
        "SQLite stores conversation metadata, chat messages, and document records with foreign key cascade deletes. ChromaDB stores dense vector embeddings using cosine distance.",
    ),
    EvalDocument(
        "doc_security",
        "security_guidelines.md",
        "Uploaded documents are validated by extension (.pdf, .txt, .md), size limit (MAX_FILE_SIZE_MB=10), and SHA-256 deduplication. Retrieved excerpts are wrapped in untrusted delimiters.",
    ),
    EvalDocument(
        "doc_chunking",
        "chunking_spec.md",
        "Text chunking splits documents into 800-character windows with 150-character overlap, preferring sentence boundaries and preserving PDF page_number metadata.",
    ),
    EvalDocument(
        "doc_conflict_a",
        "legacy_config.txt",
        "Legacy deployment guide: set OLLAMA_TIMEOUT_SECONDS=30 for small CPU models.",
    ),
    EvalDocument(
        "doc_conflict_b",
        "prod_config.txt",
        "Production deployment guide: set OLLAMA_TIMEOUT_SECONDS=120 for large context RAG prompts.",
    ),
]

EVAL_QUESTIONS: list[EvalQuestion] = [
    EvalQuestion("q01", "answerable", "What is the JWT access token TTL?", ["doc_auth"]),
    EvalQuestion("q02", "answerable", "How long do refresh tokens remain valid?", ["doc_auth"]),
    EvalQuestion("q03", "answerable", "Which signing algorithm is used for JWT tokens?", ["doc_auth"]),
    EvalQuestion("q04", "answerable", "What timeout is required for outbound HTTP clients?", ["doc_resilience"]),
    EvalQuestion("q05", "answerable", "When does the circuit breaker open?", ["doc_resilience"]),
    EvalQuestion("q06", "answerable", "How many exponential backoff retry attempts are configured?", ["doc_resilience"]),
    EvalQuestion("q07", "answerable", "Where are conversation metadata and chat messages stored?", ["doc_storage"]),
    EvalQuestion("q08", "answerable", "Which distance metric does ChromaDB use for vectors?", ["doc_storage"]),
    EvalQuestion("q09", "answerable", "What file extensions are allowed for upload?", ["doc_security"]),
    EvalQuestion("q10", "answerable", "How are duplicate document uploads prevented?", ["doc_security"]),
    EvalQuestion("q11", "answerable", "What is MAX_FILE_SIZE_MB set to?", ["doc_security"]),
    EvalQuestion("q12", "answerable", "What are the default chunk size and overlap?", ["doc_chunking"]),
    EvalQuestion("q13", "answerable", "Does chunking preserve PDF page numbers?", ["doc_chunking"]),
    EvalQuestion("q14", "keyword", "HS256 signing", ["doc_auth"]),
    EvalQuestion("q15", "keyword", "SHA-256 deduplication", ["doc_security"]),
    EvalQuestion("q16", "keyword", "untrusted delimiters", ["doc_security"]),
    EvalQuestion("q17", "keyword", "502 503 exponential backoff", ["doc_resilience"]),
    EvalQuestion("q18", "keyword", "page_number metadata", ["doc_chunking"]),
    EvalQuestion("q19", "multi_doc", "How are uploaded documents stored and validated?", ["doc_storage", "doc_security"]),
    EvalQuestion("q20", "multi_doc", "How do chunking and ChromaDB work together?", ["doc_chunking", "doc_storage"]),
    EvalQuestion("q21", "multi_doc", "What timeout settings exist for HTTP and Ollama?", ["doc_resilience", "doc_conflict_a", "doc_conflict_b"]),
    EvalQuestion("q22", "ambiguous", "How does token rotation work?", ["doc_auth"]),
    EvalQuestion("q23", "ambiguous", "What happens when a service fails repeatedly?", ["doc_resilience"]),
    EvalQuestion("q24", "ambiguous", "How is data deleted safely?", ["doc_storage"]),
    EvalQuestion("q25", "conflicting", "What should OLLAMA_TIMEOUT_SECONDS be set to?", ["doc_conflict_a", "doc_conflict_b"]),
    EvalQuestion("q26", "conflicting", "Compare legacy and production Ollama timeout values", ["doc_conflict_a", "doc_conflict_b"]),
    EvalQuestion("q27", "insufficient", "What is the Kubernetes pod autoscaling CPU threshold?", []),
    EvalQuestion("q28", "insufficient", "Which Stripe webhook secret is configured for billing?", []),
    EvalQuestion("q29", "insufficient", "What GraphQL schema federation version is used?", []),
    EvalQuestion("q30", "insufficient", "How are Kafka consumer group offsets committed?", []),
    EvalQuestion("q31", "insufficient", "What is the Terraform state S3 bucket name?", []),
    EvalQuestion("q32", "insufficient", "How does LDAP Active Directory group sync run?", []),
]


def run_retrieval_evaluation(top_k: int = 3) -> dict[str, Any]:
    """Evaluate BM25 + lexical RRF retrieval over the 32-question benchmark."""
    corpus_texts = [d.content for d in EVAL_CORPUS]
    doc_ids = [d.doc_id for d in EVAL_CORPUS]

    answerable_recalls: list[float] = []
    answerable_precisions: list[float] = []
    reciprocal_ranks: list[float] = []
    insufficient_correct = 0
    insufficient_total = 0

    for item in EVAL_QUESTIONS:
        bm25_scores = score_bm25(item.question, corpus_texts)
        ranked = [
            doc_id
            for doc_id, s in sorted(
                zip(doc_ids, bm25_scores), key=lambda p: p[1], reverse=True
            )
            if s > 0.2
        ]
        # Secondary exact-overlap ranking fused via RRF
        q_terms = set(tokenize(item.question))
        overlap_ranked = [
            d.doc_id
            for d in sorted(
                EVAL_CORPUS,
                key=lambda doc: len(q_terms & set(tokenize(doc.content))),
                reverse=True,
            )
            if len(q_terms & set(tokenize(d.content))) > 0
        ]
        fused = reciprocal_rank_fusion([ranked, overlap_ranked])
        predicted = [
            doc_id
            for doc_id, _ in sorted(fused.items(), key=lambda p: p[1], reverse=True)
        ][:top_k]

        if not item.expected_doc_ids:
            insufficient_total += 1
            # For out-of-scope queries, strong BM25 threshold filters them out
            if not ranked:
                insufficient_correct += 1
            continue

        expected_set = set(item.expected_doc_ids)
        hits = [doc_id for doc_id in predicted if doc_id in expected_set]
        answerable_recalls.append(len(hits) / len(expected_set))
        answerable_precisions.append(len(hits) / max(len(predicted), 1))

        rr = 0.0
        for rank_idx, doc_id in enumerate(predicted, start=1):
            if doc_id in expected_set:
                rr = 1.0 / rank_idx
                break
        reciprocal_ranks.append(rr)

    return {
        "total_questions": len(EVAL_QUESTIONS),
        "answerable_questions": len(answerable_recalls),
        "insufficient_questions": insufficient_total,
        "top_k": top_k,
        "mean_recall_at_k": round(sum(answerable_recalls) / len(answerable_recalls), 4),
        "mean_precision_at_k": round(sum(answerable_precisions) / len(answerable_precisions), 4),
        "mrr": round(sum(reciprocal_ranks) / len(reciprocal_ranks), 4),
        "insufficient_evidence_accuracy": round(
            insufficient_correct / max(insufficient_total, 1), 4
        ),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_retrieval_evaluation(top_k=3), indent=2))
