"""Paired Gate v2.1 post-hoc sentence-redaction baseline (M3 control arm).

Operates strictly on the exact same Turn-0 raw drafts verified by Layer 2
(zero additional LLM inference). Any sentence inside a Turn-0 failing claim
that carries an offending fragment from ``RepairTrace`` (smuggled numeric token,
unknown handle, failing metric handle, or ungrounded entity) is excised in-place
with ``[REDACTED]``, replicating ``diligence-gate`` Gate v2.1 Pass-2 behavior
for paired A/B comparison against Tieout's bounded 1-turn ``D_only`` repair loop.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from tieout.schemas import HandleAliasMap, WorkpaperClaim
from tieout.verify import BookkeeperResult, ClaimProposal

# Sentence splitter that avoids splitting on decimals (4.8x, 5.500%), common abbreviations
# (Inc., Corp., Co., No., Note 4.1, U.S.), or handle prefixes.
_SENTENCE_SPLIT_RE = re.compile(
    r"(?<!\bInc)(?<!\bCorp)(?<!\bLtd)(?<!\bCo)(?<!\bNo)(?<!\bSec)(?<!\bJan)(?<!\bFeb)"
    r"(?<!\bMar)(?<!\bApr)(?<!\bAug)(?<!\bSep)(?<!\bOct)(?<!\bNov)(?<!\bDec)"
    r"(?<!\bU\.S)(?<!\d)[.!?]+(?=\s+[A-Z\[]|\s*$)"
)


@dataclass(frozen=True)
class RedactedClaimRecord:
    """Post-hoc Gate v2.1 redaction outcome for a single Turn-0 claim."""

    claim_id: str
    original_prose: str
    redacted_prose: str
    total_sentences: int
    retained_sentences: int
    redacted_sentences: int
    fully_retained: bool
    fully_redacted: bool


@dataclass(frozen=True)
class RedactionBaselineResult:
    """Aggregate Gate v2.1 paired baseline metrics across a Turn-0 draft."""

    records: tuple[RedactedClaimRecord, ...]
    total_claims: int
    fully_retained_claims: int
    partially_redacted_claims: int
    fully_redacted_claims: int
    total_sentences: int
    retained_sentences: int
    redacted_sentences: int

    @property
    def claim_retention_rate(self) -> float:
        return self.fully_retained_claims / self.total_claims if self.total_claims else 0.0

    @property
    def sentence_retention_rate(self) -> float:
        return self.retained_sentences / self.total_sentences if self.total_sentences else 0.0


def split_sentences(text: str) -> list[str]:
    """Deterministically split financial prose into sentences without breaking decimals."""
    stripped = text.strip()
    if not stripped:
        return []
    parts = [s.strip() for s in _SENTENCE_SPLIT_RE.split(stripped) if s.strip()]
    return parts if parts else [stripped]


def _offending_needles(
    claim: WorkpaperClaim,
    alias_map: HandleAliasMap | None,
) -> tuple[str, ...]:
    needles: list[str] = []
    for tr in claim.repair_traces:
        frag = tr.offending_fragment.strip()
        if frag and frag != "<empty>":
            needles.append(frag)
            if alias_map is not None and frag in alias_map.short_to_canonical:
                needles.append(alias_map.short_to_canonical[frag])
            if alias_map is not None and frag in alias_map.canonical_to_short:
                needles.append(alias_map.canonical_to_short[frag])
        # For metric-level violations, also match any failing metric handle referenced by the claim.
        if tr.violation_code in ("MATH_MISMATCH", "SCALE_MISMATCH", "UNIT_MISMATCH", "MISSING_OPERAND"):
            for mid in claim.cited_metric_ids:
                needles.append(mid)
                if alias_map is not None and mid in alias_map.canonical_to_short:
                    needles.append(f"[@{alias_map.canonical_to_short[mid]}]")
    return tuple(dict.fromkeys(n.lower() for n in needles if n))


def run_gate_v21_redaction_baseline(
    turn0_proposals: Sequence[ClaimProposal],
    turn0_result: BookkeeperResult,
    *,
    alias_map: HandleAliasMap | None = None,
) -> RedactionBaselineResult:
    """Apply deterministic Gate v2.1 sentence-level ``[REDACTED]`` excision to Turn-0 drafts."""
    prop_by_id = {p.claim_id: p for p in turn0_proposals}
    records: list[RedactedClaimRecord] = []

    fully_retained_claims = 0
    partially_redacted_claims = 0
    fully_redacted_claims = 0
    total_sentences = 0
    retained_sentences = 0
    redacted_sentences = 0

    for claim in turn0_result.claims:
        orig_prose = (
            prop_by_id[claim.claim_id].prose_template
            if claim.claim_id in prop_by_id
            else claim.prose_template
        )
        sents = split_sentences(orig_prose)
        n_sents = len(sents)
        total_sentences += n_sents

        if claim.trust_tier != "UNVERIFIED_WITHHELD":
            retained_sentences += n_sents
            fully_retained_claims += 1
            records.append(
                RedactedClaimRecord(
                    claim_id=claim.claim_id,
                    original_prose=orig_prose,
                    redacted_prose=orig_prose,
                    total_sentences=n_sents,
                    retained_sentences=n_sents,
                    redacted_sentences=0,
                    fully_retained=True,
                    fully_redacted=False,
                )
            )
            continue

        needles = _offending_needles(claim, alias_map)
        out_sents: list[str] = []
        red_count = 0
        for sent in sents:
            sent_low = sent.lower()
            if any(n in sent_low for n in needles):
                out_sents.append("[REDACTED]")
                red_count += 1
            else:
                out_sents.append(sent)

        # Fail-closed: if a failing claim's offending fragment wasn't isolated to a sub-sentence
        # (e.g., claim-level uncited violation), redact the full claim block.
        if red_count == 0 and n_sents > 0:
            out_sents = ["[REDACTED]"] * n_sents
            red_count = n_sents

        ret_count = n_sents - red_count
        retained_sentences += ret_count
        redacted_sentences += red_count

        is_full_red = ret_count == 0
        if is_full_red:
            fully_redacted_claims += 1
        else:
            partially_redacted_claims += 1

        records.append(
            RedactedClaimRecord(
                claim_id=claim.claim_id,
                original_prose=orig_prose,
                redacted_prose=" ".join(out_sents),
                total_sentences=n_sents,
                retained_sentences=ret_count,
                redacted_sentences=red_count,
                fully_retained=False,
                fully_redacted=is_full_red,
            )
        )

    return RedactionBaselineResult(
        records=tuple(records),
        total_claims=len(records),
        fully_retained_claims=fully_retained_claims,
        partially_redacted_claims=partially_redacted_claims,
        fully_redacted_claims=fully_redacted_claims,
        total_sentences=total_sentences,
        retained_sentences=retained_sentences,
        redacted_sentences=redacted_sentences,
    )
