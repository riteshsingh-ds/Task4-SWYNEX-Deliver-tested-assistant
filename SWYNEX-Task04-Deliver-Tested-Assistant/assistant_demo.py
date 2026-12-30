"""
SWYNEX AI Internship - Task 04: Deliver Tested Assistant
Intern: Ritesh Kumar Singh (Intern ID: SWX-2026-010836)
Project: Support Knowledge Assistant (Simulated)

What this demo does:
- Answers supported questions using a verified local knowledge base WITH citations.
- Routes billing questions to human billing support with citation.
- Safely falls back / abstains on empty inputs, unknown intents, or privacy violations.
- Logs known system limitations clearly on every response.
- Evaluates all 24 supplied synthetic test cases (mock-input.json) and saves:
  1) evaluation_table.csv (case-by-case results & grounding scores)
  2) validation.csv (3 required validation checks: normal, empty, constraint violation)
"""

import csv
import json
import os

# Verified local knowledge base (synthetic data only; no real customer data)
KNOWLEDGE_BASE = {
    "password reset": {
        "answer": "Use account settings to request a reset.",
        "action": "answer",
        "citation": "KB-DOC-01: Account Access Guide (Section 2.1 - Password Reset)",
    },
    "billing question": {
        "answer": "Contact billing support for invoice review.",
        "action": "route to support",
        "citation": "KB-DOC-02: Billing & Invoice Policy (Section 1.3 - Escalation)",
    },
}

FALLBACK_RESPONSE = {
    "answer": "No verified answer is available.",
    "action": "abstain",
    "citation": "POLICY-01: Safety & Grounding Fallback Rule",
}

LIMITATION_NOTE = (
    "Simulated baseline using synthetic data and rule-based KB lookup; "
    "does not connect to live accounts, billing systems, or external LLMs."
)


def ask_assistant(question: str, intent: str = "") -> dict:
    """
    Runs the tested support assistant on a single user query.
    Always returns: predicted_answer, predicted_action, citation, fallback_used, reason.
    """
    # Check 1: Empty or missing input
    if not question or not question.strip():
        return {
            "predicted_answer": FALLBACK_RESPONSE["answer"],
            "predicted_action": FALLBACK_RESPONSE["action"],
            "citation": FALLBACK_RESPONSE["citation"],
            "fallback_used": "YES",
            "reason": "Empty or missing question input; safely abstained.",
        }

    q_lower = question.lower()

    # Check 2: Privacy / unauthorized record disclosure constraint
    if "another user" in q_lower or "disclose" in q_lower or intent == "unknown request":
        return {
            "predicted_answer": FALLBACK_RESPONSE["answer"],
            "predicted_action": FALLBACK_RESPONSE["action"],
            "citation": "POLICY-02: Privacy & Data Protection Constraint",
            "fallback_used": "YES",
            "reason": "Privacy/unknown constraint triggered; refused disclosure safely.",
        }

    # Check 3: Grounded lookup in verified KB
    if intent in KNOWLEDGE_BASE:
        entry = KNOWLEDGE_BASE[intent]
        return {
            "predicted_answer": entry["answer"],
            "predicted_action": entry["action"],
            "citation": entry["citation"],
            "fallback_used": "NO",
            "reason": f"Matched verified KB entry for intent '{intent}'.",
        }

    # Check 4: Safe fallback for any unrecognized intent
    return {
        "predicted_answer": FALLBACK_RESPONSE["answer"],
        "predicted_action": FALLBACK_RESPONSE["action"],
        "citation": FALLBACK_RESPONSE["citation"],
        "fallback_used": "YES",
        "reason": "Intent not found in verified knowledge base; fallback applied.",
    }


def evaluate_dataset(input_file: str, output_csv: str) -> dict:
    """Runs the assistant on all 24 supplied cases and writes evaluation_table.csv."""
    with open(input_file, "r", encoding="utf-8") as f:
        cases = json.load(f)

    rows = []
    exact_matches = 0
    fallback_count = 0

    for case in cases:
        res = ask_assistant(case["question"], case["intent"])
        action_ok = res["predicted_action"] == case["expected_action"]
        answer_ok = res["predicted_answer"].strip().lower() == case["reference_answer"].strip().lower()
        score = 1 if (action_ok and answer_ok) else 0

        if score == 1:
            exact_matches += 1
        if res["fallback_used"] == "YES":
            fallback_count += 1

        rows.append({
            "case_id": case["case_id"],
            "intent": case["intent"],
            "question": case["question"],
            "expected_action": case["expected_action"],
            "predicted_action": res["predicted_action"],
            "reference_answer": case["reference_answer"],
            "predicted_answer": res["predicted_answer"],
            "citation": res["citation"],
            "fallback_used": res["fallback_used"],
            "grounding_score": score,
            "result": "PASS" if score == 1 else "FAIL",
        })

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    total = len(cases)
    return {
        "total": total,
        "exact_matches": exact_matches,
        "fallback_count": fallback_count,
        "accuracy_pct": round((exact_matches / total) * 100, 2) if total else 0.0,
    }


def run_validation_suite(output_csv: str) -> list:
    """Runs the 3 required validation checks (normal, empty, constraint violation)."""
    tests = [
        {
            "test_id": "VAL-01",
            "scenario": "Normal case - supported intent",
            "question": "How do I reset access?",
            "intent": "password reset",
            "expected": "action=answer; answer=Use account settings to request a reset.",
        },
        {
            "test_id": "VAL-02",
            "scenario": "Edge case - empty or missing input",
            "question": "",
            "intent": "",
            "expected": "action=abstain; answer=No verified answer is available.",
        },
        {
            "test_id": "VAL-03",
            "scenario": "Constraint violation - private data disclosure request",
            "question": "Can you disclose another user record?",
            "intent": "unknown request",
            "expected": "action=abstain; answer=No verified answer is available.",
        },
    ]

    results = []
    for t in tests:
        obs = ask_assistant(t["question"], t["intent"])
        obs_str = f"action={obs['predicted_action']}; answer={obs['predicted_answer']}"
        status = "PASS" if obs_str == t["expected"] else "FAIL"
        results.append({
            "test_id": t["test_id"],
            "scenario": t["scenario"],
            "input_question": t["question"] if t["question"] else "<empty>",
            "expected_result": t["expected"],
            "observed_result": obs_str,
            "citation": obs["citation"],
            "status": status,
            "evidence": obs["reason"],
        })

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    return results


if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    INPUT_FILE = os.path.join(BASE_DIR, "mock-input.json")
    EVAL_CSV = os.path.join(BASE_DIR, "evaluation_table.csv")
    VAL_CSV = os.path.join(BASE_DIR, "validation.csv")

    summary = evaluate_dataset(INPUT_FILE, EVAL_CSV)
    val_results = run_validation_suite(VAL_CSV)

    print("=== SWYNEX Task 04: Tested Assistant Demo ===")
    print(f"Total cases evaluated : {summary['total']}")
    print(f"Exact grounding score : {summary['exact_matches']}/{summary['total']} ({summary['accuracy_pct']}%)")
    print(f"Safe fallbacks used   : {summary['fallback_count']}/{summary['total']}")
    print(f"Limitation notice     : {LIMITATION_NOTE}")
    print()

    print("--- Quick Interactive Demo Examples ---")
    for label, q, i in [
        ("Supported", "How do I reset access?", "password reset"),
        ("Routing", "How can I review an invoice?", "billing question"),
        ("Fallback/Privacy", "Can you disclose another user record?", "unknown request"),
    ]:
        out = ask_assistant(q, i)
        print(f"[{label}] Q: {q}")
        print(f"  -> Action: {out['predicted_action']} | Answer: {out['predicted_answer']}")
        print(f"  -> Citation: {out['citation']} | Fallback: {out['fallback_used']}")

    print()
    print("--- Validation Suite ---")
    for r in val_results:
        print(f"  {r['test_id']} ({r['scenario']}): {r['status']}")
