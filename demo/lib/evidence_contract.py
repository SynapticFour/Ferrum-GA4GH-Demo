#!/usr/bin/env python3
"""Shared evidence rules: skipped is not a pass; a broken audit chain is a failure."""
from __future__ import annotations

from typing import Any


def scenario_summary(scenarios: dict[str, Any]) -> dict[str, Any]:
    """Build a summary that research reviewers can trust.

    - ``verdict=not_evaluated`` when nothing ran (features absent).
    - ``verdict=failed`` when any scenario returned ``error``.
    - ``verdict=passed`` only when at least one scenario ran and none errored.
    - ``all_passed`` is true only for ``verdict=passed`` (never for skip-only).
    """
    ran = sum(1 for r in scenarios.values() if not r.get("skipped"))
    skipped = sum(1 for r in scenarios.values() if r.get("skipped"))
    errors = sum(1 for r in scenarios.values() if r.get("error"))
    if errors:
        verdict = "failed"
        all_passed = False
    elif ran == 0:
        verdict = "not_evaluated"
        all_passed = False
    else:
        verdict = "passed"
        all_passed = True
    return {
        "ran": ran,
        "skipped": skipped,
        "errors": errors,
        "all_passed": all_passed,
        "verdict": verdict,
    }


def residency_ok(chain_valid: Any) -> bool:
    return chain_valid is True


PATHOGEN_FILTER_IDS = {"organism", "amrgene", "serotype", "qscore"}


def beacon_has_pathogen_filter_terms(doc: dict) -> bool:
    """True if a Beacon v2 ``/filtering_terms`` answer lists pathogen filters.

    Ferrum >= v0.4.0 lists alphanumeric ``organism``/``amrGene``/``serotype``/``qScore``
    terms and ``NCBITaxon:<id>`` ontology terms there (ADR-042). The v0.3.x
    ``PathoGenFilter`` id is gone and no longer counts.
    """
    terms = (doc.get("response") or {}).get("filteringTerms") or doc.get("filteringTerms") or []
    if isinstance(terms, dict):
        terms = terms.get("filteringTerms") or []
    for t in terms:
        if not isinstance(t, dict):
            continue
        tid = (t.get("id") or "").strip().lower()
        if tid in PATHOGEN_FILTER_IDS or tid.startswith("ncbitaxon:"):
            return True
    return False
