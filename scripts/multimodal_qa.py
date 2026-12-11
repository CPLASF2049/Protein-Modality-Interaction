#!/usr/bin/env python3
"""Run multimodal protein-understanding questions through the SciForge Model Router."""
from __future__ import annotations

import argparse
import base64
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

ROUTER_URL = os.environ.get("SCIFORGE_MODEL_ROUTER_URL", "http://127.0.0.1:3892/v1/chat/completions")
MODEL = os.environ.get("SCIFORGE_MODEL_ROUTER_MODEL", "sciforge-router")


def data_url(path: Path) -> str:
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def ask(prompt: str, images: list[Path], max_tokens: int = 2000, retries: int = 6) -> str:
    key = os.environ.get("SCIFORGE_MODEL_ROUTER_RUNTIME_API_KEY", "")
    if not key:
        raise SystemExit("Set SCIFORGE_MODEL_ROUTER_RUNTIME_API_KEY before running.")
    content: list[dict] = [{"type": "text", "text": prompt}]
    for image in images:
        content.append({"type": "image_url", "image_url": {"url": data_url(image)}})
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens,
        "stream": False,
    }).encode("utf-8")
    for attempt in range(1, retries + 1):
        request = urllib.request.Request(
            ROUTER_URL, data=body, method="POST",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                payload = json.loads(response.read())
            message = payload["choices"][0]["message"]
            text = (message.get("content") or "").strip()
            if text:
                return text
            reasoning = (message.get("reasoning_content") or "").strip()
            if reasoning:
                return reasoning
            raise RuntimeError(f"empty content: {payload}")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            if exc.code == 429 and attempt < retries:
                wait = min(30, 5 * attempt)
                print(f"429 rate limit, retrying in {wait}s ({attempt}/{retries})")
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    raise RuntimeError("retries exhausted")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    images = root / "images"
    analysis = json.loads((root / "analysis" / "image-summary.json").read_text(encoding="utf-8"))

    questions = [
        {
            "modality": "image + text",
            "prompt": (
                "In one sentence, what does this protein structure image show? "
                "Mention the fold, the color coding, and one labeled residue."
            ),
            "images": [images / "structure-overview.png"],
        },
        {
            "modality": "image + text",
            "prompt": (
                "Name one labeled residue visible in this image other than Lys8. "
                "Answer with one label only."
            ),
            "images": [images / "structure-overview.png"],
        },
        {
            "modality": "image + text",
            "prompt": (
                "The grey line is native 1L2Y and the blue line is a ProteinMPNN design. "
                "Does the blue line follow the grey line? Answer yes or no only."
            ),
            "images": [images / "design-comparison.png"],
        },
        {
            "modality": "tool result + text",
            "prompt": (
                "A structure-analysis tool returned the JSON below. In 2 sentences, state the best design, "
                "its RMSD, and one thing this result does NOT prove.\n\n"
                + json.dumps(analysis, indent=2)
            ),
            "images": [],
        },
    ]

    transcript = []
    for item in questions:
        print(f"[{item['modality']}] asking...")
        try:
            answer = ask(item["prompt"], item["images"])
        except Exception as exc:
            answer = f"[error] {exc}"
        transcript.append({**item, "images": [str(x) for x in item["images"]], "answer": answer})
        print(answer[:400])

    (root / "reports").mkdir(exist_ok=True)
    (root / "reports" / "multimodal-qa.json").write_text(
        json.dumps(transcript, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = ["# Multimodal Protein Understanding 鈥?Q&A Transcript", ""]
    for index, item in enumerate(transcript, start=1):
        lines += [f"## Q{index} 路 {item['modality']}", "", item["prompt"], "", "**Answer**", "", item["answer"], ""]
    (root / "reports" / "multimodal-qa.md").write_text("\n".join(lines), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

