"""Run commercial frontier models (Anthropic / OpenAI) on the 292 SHA-256-verified
ReviewBurden-v2 test packets in constrained JSON form mode.

Reads ANTHROPIC_API_KEY and OPENAI_API_KEY from environment variables only.
Outputs are written outside tracked paths (e.g. runs/frontier_api/).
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

import httpx

from .packets import HERE, MAIN

DATA = HERE / "data"


def load_test_form_prompts() -> list[dict[str, Any]]:
    keys = [json.loads(x) for x in (DATA / "keys.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    test_ids = {k["id"] for k in keys if k["split"] == "test" and k["variant"] in MAIN}
    prompts = [json.loads(x) for x in (DATA / "form.prompts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    filtered = [p for p in prompts if p["id"] in test_ids]
    assert len(filtered) == 292, f"Expected 292 test packets, got {len(filtered)}"
    return filtered


def call_provider(
    provider: str,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    max_tokens: int = 2500,
) -> dict[str, Any]:
    for attempt in range(5):
        try:
            if provider == "anthropic":
                headers = {
                    "x-api-key": os.environ["ANTHROPIC_API_KEY"],
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                }
                body = {
                    "model": model,
                    "max_tokens": max_tokens,
                    "messages": [{"role": "user", "content": prompt}],
                    "output_config": {
                        "format": {
                            "type": "json_schema",
                            "schema": schema,
                        }
                    },
                }
                with httpx.Client(timeout=120.0) as client:
                    r = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=body)
                    r.raise_for_status()
                    d = r.json()
                text = "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text")
                usage = d.get("usage", {})
                in_t = int(usage.get("input_tokens", 0))
                out_t = int(usage.get("output_tokens", 0))
                in_r, out_r = (1.0, 5.0) if "haiku" in model.lower() else (3.0, 15.0)
                return {
                    "text": text,
                    "finish": "length" if d.get("stop_reason") == "max_tokens" else "stop",
                    "prompt_tokens": in_t,
                    "tokens": out_t,
                    "response_model": d.get("model", model),
                    "est_cost_usd": round((in_t * in_r + out_t * out_r) / 1_000_000.0, 6),
                }
            else:
                headers = {
                    "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
                    "Content-Type": "application/json",
                }
                body = {
                    "model": model,
                    "max_completion_tokens": max_tokens,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {
                        "type": "json_schema",
                        "json_schema": {
                            "name": "review_burden_form",
                            "strict": True,
                            "schema": schema,
                        },
                    },
                }
                with httpx.Client(timeout=120.0) as client:
                    r = client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=body)
                    r.raise_for_status()
                    d = r.json()
                choice = d["choices"][0]
                text = choice["message"].get("content") or ""
                usage = d.get("usage", {})
                in_t = int(usage.get("prompt_tokens", 0))
                out_t = int(usage.get("completion_tokens", 0))
                return {
                    "text": text,
                    "finish": "length" if choice.get("finish_reason") == "length" else "stop",
                    "prompt_tokens": in_t,
                    "tokens": out_t,
                    "response_model": d.get("model", model),
                    "est_cost_usd": round((in_t * 2.5 + out_t * 10.0) / 1_000_000.0, 6),
                }
        except Exception as exc:
            if attempt == 4:
                raise RuntimeError(f"Failed {provider}/{model} after 5 tries: {exc}") from exc
            time.sleep(2.5 * (attempt + 1))
    raise RuntimeError("Unreachable")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("provider", choices=["anthropic", "openai"])
    ap.add_argument("model")
    ap.add_argument("tag")
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--max-tokens", type=int, default=2500)
    ap.add_argument("--concurrency", type=int, default=8)
    args = ap.parse_args()

    prompts = load_test_form_prompts()
    schema = json.loads((DATA / "form.schema.json").read_text(encoding="utf-8"))
    # Strip maxLength / minItems / maxItems unsupported by strict provider JSON schema validators
    clean_schema = {
        "type": "object",
        "additionalProperties": False,
        "required": schema["required"],
        "properties": {
            "decision": schema["properties"]["decision"],
            "governing_policy_clause_id": schema["properties"]["governing_policy_clause_id"],
            "decisive_manuscript_location": {"type": "string"},
            "minimum_sufficient_remedy": schema["properties"]["minimum_sufficient_remedy"],
            "cited_evidence_quotes": {"type": "array", "items": {"type": "string"}},
        },
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_path = args.out_dir / f"form.prompts-{args.tag}.jsonl"

    done_ids: set[str] = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            if "id" in obj:
                done_ids.add(obj["id"])
    else:
        meta = {
            "meta": {
                "provider": args.provider,
                "model": args.model,
                "tag": args.tag,
                "mode": "constrained",
                "max_tokens": args.max_tokens,
                "n_packets": len(prompts),
            }
        }
        out_path.write_text(json.dumps(meta) + "\n", encoding="utf-8")

    todo = [p for p in prompts if p["id"] not in done_ids]
    print(f"[{args.tag}] Starting {args.provider}/{args.model}: {len(todo)}/{len(prompts)} remaining...", flush=True)
    t0 = time.time()
    spend = 0.0

    def _one(p: dict[str, Any]) -> dict[str, Any]:
        res = call_provider(args.provider, args.model, p["prompt"], clean_schema, max_tokens=args.max_tokens)
        return {
            "id": p["id"],
            "mode": "constrained",
            "seed": 0,
            "prompt_sha": hashlib.sha256(p["prompt"].encode("utf-8")).hexdigest(),
            **res,
        }

    done_now = 0
    with out_path.open("a", encoding="utf-8") as fout:
        with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
            futs = [ex.submit(_one, p) for p in todo]
            for fut in as_completed(futs):
                rec = fut.result()
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                fout.flush()
                done_now += 1
                spend += rec["est_cost_usd"]
                if done_now % 50 == 0 or done_now == len(todo):
                    el = time.time() - t0
                    print(
                        f"[{args.tag}] {done_now}/{len(todo)} ({done_now/max(el,0.1):.1f} req/s, ${spend:.2f})",
                        flush=True,
                    )

    print(f"[{args.tag}] DONE! Total spend=${spend:.2f} -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
