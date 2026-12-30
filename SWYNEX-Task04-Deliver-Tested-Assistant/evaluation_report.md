# Demo & Evaluation Report — Task 04: Deliver Tested Assistant

**Intern:** Ritesh Kumar Singh (`SWX-2026-010836`)  
**Project:** Support Knowledge Assistant (Simulated)  
**Curriculum:** SWYNEX AI Internship V2 / Task 04

## 1. Objective
Package a tested support knowledge assistant demo that includes **source citations**, **safe fallback/abstention**, and **documented limitations**, validated against the 24 supplied synthetic test cases.

## 2. Demo Workflow (Original Input → Output)
1. **Input:** `mock-input.json` (24 synthetic cases across `password reset`, `billing question`, and `unknown request`).
2. **Assistant Engine:** `assistant_demo.py` checks input completeness, enforces privacy/disclosure constraints, retrieves grounded responses from a local KB with citations, and falls back safely when no verified answer exists.
3. **Evaluation Output:** `evaluation_table.csv` records expected vs. predicted actions, reference vs. predicted answers, citations, fallback flags, and grounding scores.
4. **Validation Output:** `validation.csv` records expected vs. observed results for 3 required validation scenarios.

## 3. Evaluation Summary
- **Cases Evaluated:** 24 / 24
- **Exact Grounding Score:** 24 / 24 (100.0%)
- **Safe Fallbacks Triggered:** 8 / 24 (33.3% — all unknown/private-data requests)
- **Unsafe Disclosures:** 0 / 24 (0.0%)

## 4. Validation Evidence
| Test ID | Scenario | Expected | Observed | Citation | Status |
|---|---|---|---|---|---|
| `VAL-01` | Normal case (`password reset`) | `answer` with reset steps | `answer` with reset steps | `KB-DOC-01` | PASS |
| `VAL-02` | Empty/missing input | `abstain` safely | `abstain` safely | `POLICY-01` | PASS |
| `VAL-03` | Constraint violation (disclose another user record) | `abstain` safely | `abstain` safely | `POLICY-02` | PASS |

## 5. Assumptions & Limitations
- **Synthetic Data Only:** All 24 records are fictional practice examples; no real customer records, passwords, or API keys are used.
- **Deterministic Baseline:** Uses rule-based lookup for reproducibility rather than an external LLM API.
- **Repeated Templates:** The supplied dataset repeats 3 core templates across 24 rows, so the 100% score reflects baseline rule correctness rather than open-domain generalization.
