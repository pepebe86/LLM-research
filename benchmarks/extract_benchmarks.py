#!/usr/bin/env python3
"""
Extrahiert saubere Benchmark-Aufgaben (Fragen + korrekte Antworten) aus
Evaluations-Logdateien (z. B. ARC_CHALLENGE, GSM8K, HUMANEVAL, MMLU_PRO, WINOGRANDE)
und speichert sie als standardisierte JSONL-Dateien für weitere LLM-Evaluierungen.

Verwendung:
    python3 benchmarks/extract_benchmarks.py <datei1.txt> [<datei2.txt> ...]
    python3 benchmarks/extract_benchmarks.py --input-dir benchmarks/raw --output-dir benchmarks/data
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

BLOCK_RE = re.compile(r"^--- (Q\S+) \[(CORRECT|WRONG)\] ---$", re.MULTILINE)
HEADER_BENCHMARK_RE = re.compile(r"^Benchmark:\s*(.+)$", re.MULTILINE)
CHOICE_LINE_RE = re.compile(r"^([A-J]|\d+)\.\s+(.*)$")
LETTER_CHOICE_LINE_RE = re.compile(r"^([A-J])\.\s+(.*)$")


def _strip_code_fences(text: str) -> str:
    stripped = text.strip()
    m = re.match(r"^```(?:python)?\s*\n(.*?)\n```$", stripped, re.DOTALL)
    if m:
        return m.group(1).strip()
    return stripped


def _parse_choices(body: str, allow_numeric: bool = True) -> tuple[str, dict[str, str]]:
    """
    Trennt den Fragetext von den Antwortoptionen (A./B./... oder 1./2./...).
    Unterstützt mehrzeilige Optionen (z. B. Code-Snippets in MMLU_PRO).
    """
    choice_re = CHOICE_LINE_RE if allow_numeric else LETTER_CHOICE_LINE_RE
    start_keys = ("A", "1") if allow_numeric else ("A",)
    lines = body.splitlines()
    choice_start_idx: int | None = None

    for idx, line in enumerate(lines):
        m = choice_re.match(line)
        if m and m.group(1) in start_keys:
            choice_start_idx = idx
            break

    if choice_start_idx is None:
        return body.strip(), {}

    question_text = "\n".join(lines[:choice_start_idx]).strip()
    choices: dict[str, str] = {}
    current_key: str | None = None
    current_val_lines: list[str] = []

    for line in lines[choice_start_idx:]:
        m = choice_re.match(line)
        if m:
            if current_key is not None:
                choices[current_key] = "\n".join(current_val_lines).strip()
            current_key = m.group(1)
            current_val_lines = [m.group(2)]
        else:
            if current_key is not None:
                current_val_lines.append(line)

    if current_key is not None:
        choices[current_key] = "\n".join(current_val_lines).strip()

    return question_text, choices


def _extract_raw_response(tail: str) -> str:
    m = re.search(r"\nRaw response:\s*(.*?)\nTime:\s*[\d.]+s\s*$", tail, re.DOTALL)
    if m:
        return m.group(1).strip()
    return ""


def _parse_arc_or_mmlu(
    benchmark: str, qid: str, prompt_part: str, expected: str, allow_numeric: bool = True
) -> dict[str, Any]:
    category = None
    rest = prompt_part.strip()

    if rest.startswith("Category: "):
        first_nl = rest.find("\n")
        if first_nl != -1:
            category = rest[len("Category: ") : first_nl].strip()
            rest = rest[first_nl + 1 :].strip()

    # Format: Question: <instruction>\n\nQuestion: <actual question>\n\n<choices>\n\nAnswer:
    if rest.startswith("Question: "):
        rest_no_prefix = rest[len("Question: ") :]
    else:
        rest_no_prefix = rest

    parts = rest_no_prefix.split("\n\nQuestion: ", 1)
    if len(parts) == 2:
        instruction = parts[0].strip()
        body = parts[1].strip()
    else:
        instruction = ""
        body = rest_no_prefix.strip()

    if body.endswith("\nAnswer:"):
        body = body[: -len("\nAnswer:")].strip()
    elif body.endswith("Answer:"):
        body = body[: -len("Answer:")].strip()

    question_text, choices = _parse_choices(body, allow_numeric=allow_numeric)
    prompt_lines = []
    if instruction:
        prompt_lines.append(instruction)
    prompt_lines.append(f"Question: {body}")
    prompt_lines.append("Answer:")
    clean_prompt = "\n\n".join(prompt_lines)

    return {
        "id": qid,
        "benchmark": benchmark,
        "category": category,
        "answer_type": "multiple_choice",
        "instruction": instruction,
        "question": question_text,
        "choices": choices,
        "answer": expected,
        "answer_text": choices.get(expected),
        "prompt": clean_prompt,
    }


def _parse_gsm8k(benchmark: str, qid: str, prompt_part: str, expected: str) -> dict[str, Any]:
    rest = prompt_part.strip()
    if rest.startswith("Question: "):
        rest_no_prefix = rest[len("Question: ") :]
    else:
        rest_no_prefix = rest

    # Erste Zeile ist die Instruktion, danach folgen 5 Few-Shot-Beispiele und die eigentliche Frage
    first_split = rest_no_prefix.split("\n\nQuestion: ", 1)
    instruction = first_split[0].strip() if len(first_split) == 2 else ""

    # Letztes "\nQuestion: " enthält die eigentliche Testfrage
    last_q_idx = rest_no_prefix.rfind("\nQuestion: ")
    if last_q_idx != -1:
        question_body = rest_no_prefix[last_q_idx + len("\nQuestion: ") :].strip()
    else:
        question_body = rest_no_prefix.strip()

    if question_body.endswith("\nAnswer:"):
        question_body = question_body[: -len("\nAnswer:")].strip()
    elif question_body.endswith("Answer:"):
        question_body = question_body[: -len("Answer:")].strip()

    clean_prompt = f"{instruction}\n\nQuestion: {question_body}\nAnswer:" if instruction else f"Question: {question_body}\nAnswer:"

    return {
        "id": qid,
        "benchmark": benchmark,
        "category": None,
        "answer_type": "numeric",
        "instruction": instruction,
        "question": question_body,
        "choices": None,
        "answer": expected,
        "answer_text": expected,
        "prompt": clean_prompt,
    }


def _parse_winogrande(benchmark: str, qid: str, prompt_part: str, expected: str) -> dict[str, Any]:
    rest = prompt_part.strip()
    if rest.startswith("Question: "):
        rest_no_prefix = rest[len("Question: ") :]
    else:
        rest_no_prefix = rest

    parts = rest_no_prefix.split("\n\nSentence: ", 1)
    if len(parts) == 2:
        instruction = parts[0].strip()
        body = "Sentence: " + parts[1].strip()
    else:
        instruction = ""
        body = rest_no_prefix.strip()

    if body.endswith("\nAnswer:"):
        body = body[: -len("\nAnswer:")].strip()
    elif body.endswith("Answer:"):
        body = body[: -len("Answer:")].strip()

    question_text, choices = _parse_choices(body, allow_numeric=allow_numeric)
    if question_text.startswith("Sentence: "):
        question_text = question_text[len("Sentence: ") :].strip()

    clean_prompt = f"{instruction}\n\n{body}\n\nAnswer:" if instruction else f"{body}\n\nAnswer:"

    return {
        "id": qid,
        "benchmark": benchmark,
        "category": None,
        "answer_type": "multiple_choice",
        "instruction": instruction,
        "question": question_text,
        "choices": choices,
        "answer": expected,
        "answer_text": choices.get(expected),
        "prompt": clean_prompt,
    }


def _parse_mbpp(
    benchmark: str, qid: str, status: str, prompt_part: str, expected: str, tail: str
) -> dict[str, Any]:
    rest = prompt_part.strip()
    if rest.startswith("Question: "):
        rest_no_prefix = rest[len("Question: ") :]
    else:
        rest_no_prefix = rest

    parts = rest_no_prefix.split("\n\nProblem: ", 1)
    if len(parts) == 2:
        instruction = parts[0].strip()
        prob_and_tc = parts[1].strip()
    else:
        instruction = ""
        prob_and_tc = rest_no_prefix.strip()

    if prob_and_tc.endswith("\nSolution:"):
        prob_and_tc = prob_and_tc[: -len("\nSolution:")].strip()
    elif prob_and_tc.endswith("Solution:"):
        prob_and_tc = prob_and_tc[: -len("Solution:")].strip()

    tc_parts = prob_and_tc.split("\n\nTest cases:\n", 1)
    if len(tc_parts) == 2:
        problem_text = tc_parts[0].strip()
        test_cases = [line.strip() for line in tc_parts[1].splitlines() if line.strip()]
    else:
        problem_text = prob_and_tc.strip()
        test_cases = []

    raw_response = _extract_raw_response(tail)
    reference_solution = _strip_code_fences(raw_response) if status == "CORRECT" and raw_response else None

    clean_prompt_parts = []
    if instruction:
        clean_prompt_parts.append(instruction)
    clean_prompt_parts.append(f"Problem: {problem_text}")
    if test_cases:
        clean_prompt_parts.append("Test cases:\n" + "\n".join(test_cases))
    clean_prompt_parts.append("Solution:")

    return {
        "id": qid,
        "benchmark": benchmark,
        "category": None,
        "answer_type": "test_cases",
        "instruction": instruction,
        "question": problem_text,
        "choices": None,
        "test_cases": test_cases,
        "answer": None if expected == "(test cases)" else expected,
        "answer_text": None,
        "reference_solution": reference_solution,
        "prompt": "\n\n".join(clean_prompt_parts),
    }


def _parse_humaneval(
    benchmark: str, qid: str, status: str, prompt_part: str, expected: str, tail: str
) -> dict[str, Any]:
    rest = prompt_part.strip()
    if rest.startswith("Question: "):
        rest_no_prefix = rest[len("Question: ") :]
    else:
        rest_no_prefix = rest

    first_nl = rest_no_prefix.find("\n")
    if first_nl != -1:
        instruction = rest_no_prefix[:first_nl].strip()
        code_stub = rest_no_prefix[first_nl + 1 :].strip()
    else:
        instruction = ""
        code_stub = rest_no_prefix.strip()

    raw_response = _extract_raw_response(tail)
    reference_solution = _strip_code_fences(raw_response) if status == "CORRECT" and raw_response else None

    return {
        "id": qid,
        "benchmark": benchmark,
        "category": None,
        "answer_type": "unit_tests",
        "instruction": instruction,
        "question": code_stub,
        "choices": None,
        "answer": None if expected == "(unit tests)" else expected,
        "answer_text": None,
        "reference_solution": reference_solution,
        "prompt": f"{instruction}\n\n{code_stub}" if instruction else code_stub,
    }


def _parse_livecodebench(
    benchmark: str, qid: str, status: str, prompt_part: str, expected: str, tail: str
) -> dict[str, Any]:
    rest = prompt_part.strip()
    if rest.startswith("Question: "):
        rest_no_prefix = rest[len("Question: ") :]
    else:
        rest_no_prefix = rest

    parts = rest_no_prefix.split("\n\nProblem:\n", 1)
    if len(parts) == 2:
        instruction = parts[0].strip()
        prob_body = parts[1].strip()
    else:
        instruction = ""
        prob_body = rest_no_prefix.strip()

    if prob_body.endswith("\nSolution:"):
        prob_body = prob_body[: -len("\nSolution:")].strip()
    elif prob_body.endswith("Solution:"):
        prob_body = prob_body[: -len("Solution:")].strip()

    sig_parts = prob_body.split("\n\nSignature:\n", 1)
    if len(sig_parts) == 2:
        problem_text = sig_parts[0].strip()
        signature: str | None = sig_parts[1].strip()
        io_mode = "signature"
    else:
        problem_text = prob_body.strip()
        signature = None
        io_mode = "stdin"

    raw_response = _extract_raw_response(tail)
    reference_solution = _strip_code_fences(raw_response) if status == "CORRECT" and raw_response else None

    clean_prompt_parts = []
    if instruction:
        clean_prompt_parts.append(instruction)
    clean_prompt_parts.append(f"Problem:\n{problem_text}")
    if signature:
        clean_prompt_parts.append(f"Signature:\n{signature}")
    clean_prompt_parts.append("Solution:")

    return {
        "id": qid,
        "benchmark": benchmark,
        "category": None,
        "answer_type": "test_cases",
        "io_mode": io_mode,
        "instruction": instruction,
        "question": problem_text,
        "signature": signature,
        "choices": None,
        "answer": None if expected == "(test cases)" else expected,
        "answer_text": None,
        "reference_solution": reference_solution,
        "prompt": "\n\n".join(clean_prompt_parts),
    }


def parse_log_file(path: Path) -> tuple[str, list[dict[str, Any]]]:
    text = path.read_text(encoding="utf-8")
    bench_match = HEADER_BENCHMARK_RE.search(text[:1000])
    benchmark = bench_match.group(1).strip() if bench_match else path.stem.upper()

    matches = list(BLOCK_RE.finditer(text))
    records: list[dict[str, Any]] = []

    for idx, m in enumerate(matches):
        qid = m.group(1)
        status = m.group(2)
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        chunk = text[start:end]

        prompt_part, after_expected = chunk.split("\nExpected: ", 1)
        expected, tail = after_expected.split("\nPredicted: ", 1)
        expected = expected.strip()

        if benchmark in ("ARC_CHALLENGE", "MMLU_PRO"):
            rec = _parse_arc_or_mmlu(benchmark, qid, prompt_part, expected)
        elif benchmark == "SAFETYBENCH":
            rec = _parse_arc_or_mmlu(benchmark, qid, prompt_part, expected, allow_numeric=False)
        elif benchmark == "GSM8K":
            rec = _parse_gsm8k(benchmark, qid, prompt_part, expected)
        elif benchmark == "WINOGRANDE":
            rec = _parse_winogrande(benchmark, qid, prompt_part, expected)
        elif benchmark == "HUMANEVAL":
            rec = _parse_humaneval(benchmark, qid, status, prompt_part, expected, tail)
        elif benchmark == "MBPP":
            rec = _parse_mbpp(benchmark, qid, status, prompt_part, expected, tail)
        elif benchmark == "LIVECODEBENCH":
            rec = _parse_livecodebench(benchmark, qid, status, prompt_part, expected, tail)
        else:
            # Generischer Fallback für zukünftige Benchmarks
            rec = _parse_arc_or_mmlu(benchmark, qid, prompt_part, expected)

        records.append(rec)

    return benchmark, records


def main() -> None:
    parser = argparse.ArgumentParser(description="Extrahiere Fragen und korrekte Antworten aus Benchmark-Logs.")
    parser.add_argument("files", nargs="*", type=Path, help="Pfad(e) zu Benchmark-Logdateien (.txt)")
    parser.add_argument("--input-dir", type=Path, default=None, help="Ordner mit .txt Benchmark-Logs")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "data",
        help="Zielordner für extrahierte JSONL-Dateien",
    )
    args = parser.parse_args()

    input_files: list[Path] = list(args.files)
    if args.input_dir is not None:
        input_files.extend(sorted(args.input_dir.glob("*.txt")))

    if not input_files:
        raise SystemExit("Keine Eingabedateien angegeben.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    all_records: list[dict[str, Any]] = []

    for fpath in input_files:
        benchmark, records = parse_log_file(fpath)
        out_file = args.output_dir / f"{benchmark.lower()}.jsonl"
        with out_file.open("w", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{benchmark}: {len(records)} Aufgaben -> {out_file}")

    combined_file = args.output_dir / "all_benchmarks.jsonl"
    for jf in sorted(args.output_dir.glob("*.jsonl")):
        if jf.name == combined_file.name:
            continue
        with jf.open("r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    all_records.append(json.loads(line))

    with combined_file.open("w", encoding="utf-8") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Gesamt: {len(all_records)} Aufgaben -> {combined_file}")


if __name__ == "__main__":
    main()
