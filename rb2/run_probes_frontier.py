"""Run the 5 ReviewBurden-v2 partial-input ablation probes (150 test packets)
against commercial frontier models (Anthropic / OpenAI) with strict binary choice
(WORK_REQUIRED vs NO_WORK_REQUIRED) matching rb2/analyze.py's probe protocol.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from .packets import HERE, PROBES

DATA = HERE / "data"

BINARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["WORK_REQUIRED", "NO_WORK_REQUIRED"]}
    },
    "required": ["decision"],
    "additionalProperties": False,
}

PRICING = {
    "claude-sonnet-5-6": (3.0, 15.0),
    "claude-haiku-5-5": (1.0, 5.0),
    "gpt-5.5-2026-04-23": (2.5, 15.0),
}


def load_test_probes() -> list[dict[str, Any]]:
    keys = [json.loads(l) for l in (DATA / "keys.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    prompts = {
        json.loads(l)["id"]: json.loads(l)["prompt"]
        for l in (DATA / "label.prompts.jsonl").read_text(encoding="utf-8").splitlines()
        if l.strip()
    }
    out = []
    for k in keys:
        if k["split"] == "test" and k["variant"] in PROBES:
            p = dict(k)
            p["prompt"] = prompts[k["id"]]
            p["prompt_sha"] = hashlib.sha256(p["prompt"].encode("utf-8")).hexdigest()
            out.append(p)
    assert len(out) == 150, f"Expected 150 test probe packets, got {len(out)}"
    return out


def call_one(provider: str, model: str, pack: dict[str, Any]) -> dict[str, Any]:
    t0 = time.time()
    in_tok = out_tok = 0
    finish = "stop"
    decision_text = ""

    if provider == "anthropic":
        import anthropic

        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        resp = client.messages.create(
            model=model,
            max_tokens=2048,
            messages=[{"role": "user", "content": pack["prompt"]}],
            output_config={"format": {"type": "json_schema", "schema": BINARY_SCHEMA}},
        )
        in_tok = getattr(resp.usage, "input_tokens", 0) or 0
        out_tok = getattr(resp.usage, "output_tokens", 0) or 0
        finish = resp.stop_reason or "stop"
        raw = "".join(getattr(b, "text", "") for b in resp.content)
        try:
            decision_text = json.loads(raw)["decision"]
        except Exception:
            decision_text = raw.strip()
    elif provider == "openai":
        import openai

        client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        resp = client.chat.completions.create(
            model=model,
            max_completion_tokens=2048,
            messages=[{"role": "user", "content": pack["prompt"]}],
            response_format={
                "type": "json_schema",
                "json_schema": {"name": "rb2_probe", "strict": True, "schema": BINARY_SCHEMA},
            },
        )
        in_tok = getattr(resp.usage, "prompt_tokens", 0) or 0
        out_tok = getattr(resp.usage, "completion_tokens", 0) or 0
        choice = resp.choices[0]
        finish = choice.finish_reason or "stop"
        raw = (choice.message.content or "").strip()
        try:
            decision_text = json.loads(raw)["decision"]
        except Exception:
            decision_text = raw
    else:
        raise ValueError(f"Unknown provider: {provider}")

    p_in, p_out = PRICING.get(model, (0.0, 0.0))
    cost = (in_tok * p_in + out_tok * p_out) / 1_000_000.0
    return {
        "id": pack["id"],
        "mode": "choice",
        "prompt_sha": pack["prompt_sha"],
        "text": decision_text,
        "finish": finish,
        "in_tokens": in_tok,
        "out_tokens": out_tok,
        "est_cost_usd": round(cost, 6),
        "elapsed_s": round(time.time() - t0, 3),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("provider", choices=["anthropic", "openai"])
    ap.add_argument("model")
    ap.add_argument("tag")
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--concurrency", type=int, default=8)
    args = ap.parse_args()

    packs = load_test_probes()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_path = args.out_dir / f"probes-{args.tag}.jsonl"

    done: dict[str, dict[str, Any]] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if "id" in r:
                done[r["id"]] = r

    todo = [p for p in packs if p["id"] not in done]
    print(f"[{args.tag}] Starting {args.provider}/{args.model}: {len(todo)}/{len(packs)} probe packets remaining...", flush=True)

    with out_path.open("a", encoding="utf-8") as fh:
        if not done:
            fh.write(json.dumps({"meta": {"provider": args.provider, "model": args.model, "tag": args.tag, "mode": "choice_probes"}}) + "\n")
            fh.flush()
        with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
            futs = {ex.submit(call_one, args.provider, args.model, p): p for p in todo}
            completed = len(done)
            total_cost = sum(r.get("est_cost_usd", 0.0) for r in done.values())
            for fut in as_completed(futs):
                rec = fut.result()
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                completed += 1
                total_cost += rec["est_cost_usd"]
                if completed % 50 == 0 or completed == len(packs):
                    print(f"[{args.tag}] {completed}/{len(packs)} (${total_cost:.2f})", flush=True)
    print(f"[{args.tag}] DONE -> {out_path} (${total_cost:.2f})", flush=True)


if __name__ == "__main__":
    main()
