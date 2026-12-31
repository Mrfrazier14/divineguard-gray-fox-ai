"""AI-assisted, local retrieval exercise. No embeddings, LLM or external calls."""
from dataclasses import dataclass
import re

from policy import Principal, Resource, can_access


@dataclass(frozen=True)
class Document:
    document_id: str
    tenant_id: str
    text: str


@dataclass(frozen=True)
class Evidence:
    document_id: str
    text: str
    score: int


def tokens(text: str) -> frozenset[str]:
    """Very small lexical baseline: unique, case-normalized words."""
    return frozenset(re.findall(r"[a-z0-9]+", text.casefold()))


def retrieve(
    principal: Principal | None,
    query: str,
    documents: list[Document],
    *,
    top_k: int = 3,
) -> tuple[Evidence, ...]:
    """Return authorized positive-overlap evidence; empty means abstain.

    Identity and document tenancy must come from trusted server-side sources.
    Filter access before scoring. Return neither metadata nor scores for
    denied documents. This is an in-memory example, not a vector database.
    """
    if not isinstance(query, str) or len(query) > 500:
        raise ValueError("query must be a string of at most 500 characters")
    if type(top_k) is not int or not 1 <= top_k <= 10:
        raise ValueError("top_k must be an integer from 1 to 10")
    terms = tokens(query)
    if not terms:
        return ()

    results: list[Evidence] = []
    seen: set[str] = set()
    for doc in documents:
        if not can_access(principal, Resource(doc.tenant_id), "read_draft"):
            continue
        if not doc.document_id or doc.document_id in seen:
            raise ValueError("authorized document IDs must be unique and nonempty")
        seen.add(doc.document_id)
        score = len(terms.intersection(tokens(doc.text)))
        if score:
            results.append(Evidence(doc.document_id, doc.text, score))

    # Stable ties keep the evaluation reproducible; do not rank denied docs.
    return tuple(sorted(results, key=lambda item: (-item.score, item.document_id))[:top_k])


def recall_at_k(evidence: tuple[Evidence, ...], expected_ids: frozenset[str]) -> float:
    """Calculate retrieved fraction of known relevant IDs for a nonempty gold set."""
    if not expected_ids:
        raise ValueError("recall is undefined for an empty expected set; test abstention separately")
    found = {item.document_id for item in evidence}
    return len(found & expected_ids) / len(expected_ids)
