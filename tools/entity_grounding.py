"""
Self-contained entity grounding module with OpenTelemetry latency tracing.
"""

import logging
import time
from typing import Any

import torch
from sentence_transformers import CrossEncoder

from config.settings import settings
from telemetry.tracing import get_tracer
from contracts import CandidateProduct, GroundedProduct
from tools.db import get_db_cursor

logger = logging.getLogger(__name__)
tracer = get_tracer("tools.entity_grounding")

_FTS_SQL = """
WITH query_parsed AS (
    SELECT websearch_to_tsquery('english', %(q)s) AS tsq_web,
           plainto_tsquery('english', %(q)s) AS tsq_plain
)
SELECT
    p.product_id,
    p.product,
    p.brand,
    p.category,
    p.description,
    CASE
        WHEN LOWER(p.product) = LOWER(%(q)s) THEN 1.0
        WHEN LOWER(p.brand)   = LOWER(%(q)s) THEN 0.9
        ELSE LEAST(1.0, GREATEST(
            ts_rank_cd(p.search_vector, (SELECT tsq_web FROM query_parsed)),
            ts_rank_cd(p.search_vector, (SELECT tsq_plain FROM query_parsed))
        ))
    END AS score
FROM products p, query_parsed
WHERE p.search_vector @@ (SELECT tsq_web FROM query_parsed)
   OR p.search_vector @@ (SELECT tsq_plain FROM query_parsed)
   OR LOWER(p.product) = LOWER(%(q)s)
   OR LOWER(p.brand)   = LOWER(%(q)s)
ORDER BY score DESC
LIMIT %(lim)s;
"""

_FUZZY_FALLBACK_SQL = """
SELECT
    p.product_id,
    p.product,
    p.brand,
    p.category,
    p.description,
    GREATEST(similarity(p.product, %(q)s), similarity(p.brand, %(q)s)) AS score
FROM products p
WHERE p.product %% %(q)s OR p.brand %% %(q)s
ORDER BY score DESC
LIMIT %(lim)s;
"""

_EMBEDDED_PRODUCT_SQL = """
SELECT
    p.product_id,
    p.product,
    p.brand,
    p.category,
    p.description,
    1.0 AS score
FROM products p
WHERE POSITION(LOWER(p.product) IN LOWER(%(q)s)) > 0
ORDER BY LENGTH(p.product) DESC
LIMIT %(lim)s;
"""


class _DBEntityLoader:
    def search(self, query: str) -> list[CandidateProduct]:
        with tracer.start_as_current_span("db.product_search") as span:
            span.set_attribute("db.system", "postgresql")
            span.set_attribute("db.query", query)

            t0 = time.perf_counter()
            try:
                with get_db_cursor() as cur:
                    cur.execute(_EMBEDDED_PRODUCT_SQL, {"q": query, "lim": settings.candidate_limit})
                    rows = cur.fetchall()

                    span.set_attribute("db.embedded_product_hit", bool(rows))

                    cur.execute(_FTS_SQL, {"q": query, "lim": settings.candidate_limit})
                    fts_rows = cur.fetchall()

                    if not rows and fts_rows:
                        rows = fts_rows
                        span.set_attribute("db.fts_hit", True)
                    else:
                        span.set_attribute("db.fts_hit", bool(fts_rows))

                    if not rows:
                        cur.execute(
                            "SET LOCAL pg_trgm.similarity_threshold = %s",
                            (settings.trigram_similarity_threshold,),
                        )
                        cur.execute(
                            _FUZZY_FALLBACK_SQL,
                            {"q": query, "lim": settings.candidate_limit},
                        )
                        rows = cur.fetchall()

                latency_ms = (time.perf_counter() - t0) * 1000
                span.set_attribute("db.latency_ms", round(latency_ms, 2))
                span.set_attribute("db.candidate_count", len(rows))

                return [
                    CandidateProduct(
                        product_id=row[0],
                        product=row[1],
                        brand=row[2],
                        category=row[3],
                        description=row[4],
                        retrieval_score=float(row[5]),
                    )
                    for row in rows
                ]
            except Exception as e:
                logger.error("DB product search failed for %r: %s", query, e)
                span.record_exception(e)
                return []


class _EntityReranker:
    def __init__(self):
        self.model = CrossEncoder(settings.reranker_model)

    def rerank(
        self, query: str, candidates: list[CandidateProduct]
    ) -> list[GroundedProduct]:
        with tracer.start_as_current_span("reranker.cross_encoder") as span:
            span.set_attribute("reranker.model", settings.reranker_model)
            span.set_attribute("reranker.candidate_count", len(candidates))

            if not candidates:
                return []

            t0 = time.perf_counter()
            pairs = [
                (
                    query,
                    f"{c.brand} {c.product}"
                    + (f" - {c.description[:120]}" if c.description else ""),
                )
                for c in candidates
            ]

            raw_scores = self.model.predict(
                pairs, show_progress_bar=False, convert_to_numpy=True
            )

            ranked: list[GroundedProduct] = []
            for c, raw_score in zip(candidates, raw_scores):
                prob = float(torch.sigmoid(torch.tensor(raw_score)))
                ranked.append(
                    GroundedProduct(
                        product_id=c.product_id,
                        product=c.product,
                        brand=c.brand,
                        category=c.category,
                        description=c.description,
                        retrieval_score=c.retrieval_score,
                        confidence_score=prob,
                    )
                )

            ranked.sort(key=lambda x: x.confidence_score, reverse=True)
            latency_ms = (time.perf_counter() - t0) * 1000

            span.set_attribute("reranker.latency_ms", round(latency_ms, 2))
            if ranked:
                span.set_attribute("reranker.top_product", ranked[0].product)
                span.set_attribute("reranker.top_confidence", round(ranked[0].confidence_score, 4))

            return ranked


_loader_instance: _DBEntityLoader | None = None
_reranker_instance: _EntityReranker | None = None


def _get_components() -> tuple[_DBEntityLoader, _EntityReranker]:
    global _loader_instance, _reranker_instance
    if _loader_instance is None:
        _loader_instance = _DBEntityLoader()
    if _reranker_instance is None:
        _reranker_instance = _EntityReranker()
    return _loader_instance, _reranker_instance


def warmup_entity_grounding() -> None:
    """Eagerly warm up DB connections and CrossEncoder model to eliminate cold-start latency."""
    try:
        loader, reranker = _get_components()
        cands = loader.search("iPhone 16")
        if cands:
            _ = reranker.rerank("iPhone 16", cands[:1])
        logger.info("Entity grounding component warmup completed.")
    except Exception as e:
        logger.warning("Entity grounding warmup failed: %s", e)


def entity_grounding(query: str) -> dict[str, Any]:
    with tracer.start_as_current_span("tool.entity_grounding") as span:
        span.set_attribute("tool.name", "entity_grounding")
        span.set_attribute("tool.input", query)
        t0 = time.perf_counter()

        loader, reranker = _get_components()
        candidates = loader.search(query)

        if not candidates:
            span.set_attribute("tool.status", "ungrounded")
            return {
                "status": "ungrounded",
                "reason": "No candidate products found in database",
                "query": query,
                "product": None,
            }

        # Fast path for exact product title match
        top_cand = candidates[0]
        if top_cand.retrieval_score >= 1.0 or top_cand.product.strip().lower() == query.strip().lower():
            latency_ms = (time.perf_counter() - t0) * 1000
            span.set_attribute("tool.status", "grounded")
            span.set_attribute("tool.fast_path", True)
            span.set_attribute("tool.latency_ms", round(latency_ms, 2))
            span.set_attribute("tool.grounded_product_id", top_cand.product_id)

            return {
                "status": "grounded",
                "query": query,
                "product": {
                    "product_id": top_cand.product_id,
                    "product": top_cand.product,
                    "brand": top_cand.brand,
                    "category": top_cand.category,
                    "description": top_cand.description,
                },
                "confidence_score": 1.0,
                "retrieval_score": round(top_cand.retrieval_score, 4),
            }

        ranked = reranker.rerank(query, candidates)
        top = ranked[0]

        if top.confidence_score < settings.reranker_confidence_threshold:
            span.set_attribute("tool.status", "ungrounded")
            return {
                "status": "ungrounded",
                "reason": f"Top confidence score ({top.confidence_score:.3f}) below threshold ({settings.reranker_confidence_threshold})",
                "query": query,
                "product": None,
            }

        latency_ms = (time.perf_counter() - t0) * 1000
        span.set_attribute("tool.status", "grounded")
        span.set_attribute("tool.latency_ms", round(latency_ms, 2))
        span.set_attribute("tool.grounded_product_id", top.product_id)

        return {
            "status": "grounded",
            "query": query,
            "product": {
                "product_id": top.product_id,
                "product": top.product,
                "brand": top.brand,
                "category": top.category,
                "description": top.description,
            },
            "confidence_score": round(top.confidence_score, 4),
            "retrieval_score": round(top.retrieval_score, 4),
        }
