# SWYNEX AI Internship — Task 04: Deliver Tested Assistant

**Intern:** Ritesh Kumar Singh (`SWX-2026-010836`)  
**Project:** Support Knowledge Assistant (Simulated)  
**Curriculum:** SWYNEX AI Internship V2 / Task 04

## Overview
This repository packages a tested Support Knowledge Assistant demo for SWYNEX Task 04. It evaluates 24 synthetic test cases (`mock-input.json`), attaches source citations to every response, triggers safe fallback/abstention on empty or privacy-sensitive requests, and logs known system limitations.

## Files Included
- `assistant_demo.py` — Tested assistant demo with citations, safe fallback, limitations, and evaluation runner (standard Python 3 only).
- `mock-input.json` — Original supplied synthetic dataset (24 cases across `password reset`, `billing question`, and `unknown request`).
- `evaluation_table.csv` — Generated case-by-case evaluation output with expected vs. predicted actions, citations, fallback flags, and grounding scores.
- `validation.csv` — Recorded validation evidence for 3 required scenarios (normal, empty input, and privacy constraint violation).
- `evaluation_report.md` — Summary report covering the workflow, evaluation metrics, validation evidence, assumptions, and limitations.

## How to Run
No external libraries are required (standard Python 3 only):

```bash
python assistant_demo.py
