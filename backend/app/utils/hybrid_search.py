"""Pure-Python BM25 lexical scoring and Reciprocal Rank Fusion (RRF) utilities."""

from collections import Counter
import math
import re

TOKEN_PATTERN = re.compile(r"[a-z0-9_]+")
STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "do", "does",
        "for", "from", "how", "in", "is", "it", "of", "on", "or", "should",
        "that", "the", "this", "to", "what", "when", "where", "which", "with",
    }
)


def tokenize(text: str) -> list[str]:
    """Lowercase alphanumeric/underscore tokenization excluding common stop words."""
    return [tok for tok in TOKEN_PATTERN.findall(text.lower()) if tok not in STOPWORDS]


def score_bm25(
    query: str,
    corpus_texts: list[str],
    k1: float = 1.5,
    b: float = 0.75,
) -> list[float]:
    """Compute BM25 relevance scores for `query` against each document in `corpus_texts`."""
    query_tokens = tokenize(query)
    if not query_tokens or not corpus_texts:
        return [0.0] * len(corpus_texts)

    tokenized_docs = [tokenize(doc) for doc in corpus_texts]
    num_docs = len(tokenized_docs)
    avg_dl = sum(len(doc) for doc in tokenized_docs) / max(num_docs, 1)
    if avg_dl == 0:
        return [0.0] * num_docs

    # Document frequency per term
    df: Counter[str] = Counter()
    doc_term_counts: list[Counter[str]] = []
    for doc in tokenized_docs:
        counts = Counter(doc)
        doc_term_counts.append(counts)
        for term in counts:
            df[term] += 1

    scores: list[float] = []
    for idx, doc_tokens in enumerate(tokenized_docs):
        doc_len = len(doc_tokens)
        if doc_len == 0:
            scores.append(0.0)
            continue
        counts = doc_term_counts[idx]
        score = 0.0
        for term in query_tokens:
            if term not in counts:
                continue
            tf = counts[term]
            term_df = df[term]
            idf = math.log(1.0 + (num_docs - term_df + 0.5) / (term_df + 0.5))
            denom = tf + k1 * (1.0 - b + b * (doc_len / avg_dl))
            score += idf * ((tf * (k1 + 1.0)) / denom)
        scores.append(score)
    return scores


def reciprocal_rank_fusion(
    ranked_lists: list[list[str]],
    weights: list[float] | None = None,
    k: int = 60,
) -> dict[str, float]:
    """Combine multiple ranked ID lists into a single fused score map using RRF."""
    if weights is None:
        weights = [1.0] * len(ranked_lists)
    fused: dict[str, float] = {}
    for ranked_ids, weight in zip(ranked_lists, weights):
        for rank, item_id in enumerate(ranked_ids, start=1):
            fused[item_id] = fused.get(item_id, 0.0) + weight * (1.0 / (k + rank))
    return fused
