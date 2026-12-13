"""Export five real CloudShop MP2 Q&A pairs without changing instructor CLI.

Run from the MP2 project root:
    python scripts/export_five_answers.py

This uses the real OpenAI/Qdrant pipeline and incurs five answer calls.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mp2_rag import answer  # noqa: E402


def load_questions(path: Path) -> list[dict]:
    with path.open('r', encoding='utf-8-sig') as file:
        return [json.loads(line) for line in file if line.strip()]


def main() -> None:
    questions = (
        load_questions(ROOT / 'data' / 'predefined_questions.jsonl')
        + load_questions(ROOT / 'data' / 'learner_questions.jsonl')
    )
    if len(questions) != 5:
        raise ValueError(f'Expected exactly 5 questions, found {len(questions)}')

    lines = [
        '# CloudShop MP2 — Five Actual Questions and Answers',
        '',
        'Generated using `mp2_rag.answer()` with dense retrieval (`k=3`).',
        'Check all claims against the cited training runbooks before submitting.',
        '',
    ]
    for number, item in enumerate(questions, start=1):
        question = item['question']
        print(f'Answering {number}/5: {item["id"]}...', flush=True)
        result = answer(question, k=3)
        citations = result.get('citations', [])
        retrieved = sorted({c['source'] for c in citations})
        source_hit = item['expected_source'] in retrieved
        lines += [
            f'## {number}. {item["id"]}',
            '',
            f'**Question:** {question}',
            '',
            '**Answer:**',
            '',
            result.get('answer', '').strip() or '*No answer generated.*',
            '',
            '**Retrieved references:**',
            '',
        ]
        if citations:
            for citation in citations:
                lines.append(f'- `{citation["source"]}` — {citation["section"]}')
        else:
            lines.append('- None')
        lines += [
            '',
            f'**Expected source retrieved:** {"Yes" if source_hit else "No"}',
            f'**Latency:** {result.get("latency_ms", "?")} ms',
            '',
        ]

    dest = ROOT / 'results' / 'mp2_five_qa.md'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Created {dest} with {len(questions)} actual Q&A pairs.')


if __name__ == '__main__':
    main()
