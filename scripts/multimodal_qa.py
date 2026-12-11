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


def write_markdown(transcript: list[dict], path: Path, note: str | None = None) -> None:
    lines = ["# Multimodal Protein Understanding — Q&A Transcript", ""]
    if note:
        lines += [f"> {note}", ""]
    for index, item in enumerate(transcript, start=1):
        lines += [
            f"## Q{index} · {item['modality']}", "",
            item["prompt"], "",
            "**Answer**", "",
            item["answer"], "",
        ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--render-only",
        action="store_true",
        help="Re-render the Markdown from the stored transcript without calling the router.",
    )
    parser.add_argument(
        "--note",
        default="",
        help="Optional note rendered as a blockquote at the top of the Markdown.",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    images = root / "images"
    analysis = json.loads((root / "analysis" / "image-summary.json").read_text(encoding="utf-8"))
    # Exclude the residue the figure centres on, so the question stays answerable
    # from the image rather than from a label hard-coded here.
    excluded_label = analysis["structure-overview.png"]["labelled_residues"][0]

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
                f"Name one labeled residue visible in this image other than {excluded_label}. "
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

    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    transcript_path = reports / "multimodal-qa.json"

    if args.render_only:
        transcript = json.loads(transcript_path.read_text(encoding="utf-8"))
    else:
        transcript = []
        for item in questions:
            print(f"[{item['modality']}] asking...")
            try:
                answer = ask(item["prompt"], item["images"])
            except Exception as exc:
                answer = f"[error] {exc}"
            transcript.append({**item, "images": [str(x) for x in item["images"]], "answer": answer})
            print(answer[:400])
        transcript_path.write_text(
            json.dumps(transcript, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    write_markdown(transcript, reports / "multimodal-qa.md", note=args.note or None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

