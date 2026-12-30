"""Score frontier API and Modal scaling runs on ReviewBurden-v2 using the exact unchanged
dual independent graders (rb2.score + rb2.score_independent) and 10,000-draw parent-clustered
bootstrap, then merge cleanly into results-v2.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from . import analyze, score, score_independent
from .packets import HERE, MAIN
from .schemas import parse_form

DATA = HERE / "data"


def load_test_packs() -> list[dict[str, Any]]:
    keys = [json.loads(x) for x in (DATA / "keys.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    prompts = {
        json.loads(x)["id"]: json.loads(x)["prompt"]
        for x in (DATA / "form.prompts.jsonl").read_text(encoding="utf-8").splitlines()
        if x.strip()
    }
    packs = []
    for k in keys:
        if k["split"] == "test" and k["variant"] in MAIN:
            p = dict(k)
            p["form_prompt"] = prompts[k["id"]]
            p["body"] = prompts[k["id"]]
            packs.append(p)
    assert len(packs) == 292, f"Expected 292 test packs, got {len(packs)}"
    return packs


def score_file(path: Path, packs: list[dict[str, Any]]) -> dict[str, Any]:
    sha = {p["id"]: hashlib.sha256(p["form_prompt"].encode("utf-8")).hexdigest() for p in packs}
    meta: list[dict[str, Any]] = []
    replies: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if "meta" in r:
            meta.append(r["meta"])
            continue
        assert r["prompt_sha"] == sha[r["id"]], f"Prompt SHA mismatch on {r['id']}"
        replies[r["id"]] = r

    assert len(replies) == len(packs), f"{path.name}: expected {len(packs)} replies, got {len(replies)}"
    parsed = {p["id"]: parse_form(replies[p["id"]]["text"]) for p in packs}
    ans = {k: (v["decision"] if v is not None else None) for k, v in parsed.items()}

    r = analyze.measure(ans, packs)
    check = score_independent.recount(
        [(p["issue"], p["variant"], p["reference"]["answer"], ans[p["id"]]) for p in packs]
    )
    n = score.decisions(ans, packs)
    s = score.sets(ans, packs).values()
    assert all(check[k] == n[k] for k in ("right", "n", "demand", "missed", "deferred_wrong")), "Dual grader count mismatch"
    assert all(check[k] == sum(x[k] for x in s) for k in ("triple", "orders", "tone_switch", "flip_both")), "Dual grader set mismatch"

    r["by_variant"] = {
        v: sum(ans[p["id"]] == p["reference"]["answer"] for p in packs if p["variant"] == v)
        / sum(p["variant"] == v for p in packs)
        for v in MAIN
    }
    r["answers"] = {str(x): sum(a == x for a in ans.values()) for x in sorted(set(ans.values()), key=str)}
    r["supporting"] = score.supporting(parsed, packs)
    r["truncated"] = sum(replies[p["id"]].get("finish") == "length" for p in packs)
    r["ci95"], r["leave_one_out"], _ = analyze.resample(ans, packs)
    r["by_journal"] = {
        j: sum(ans[p["id"]] == p["reference"]["answer"] for p in packs if p["journal"] == j)
        / sum(p["journal"] == j for p in packs)
        for j in sorted({p["journal"] for p in packs})
    }
    r["est_cost_usd"] = round(sum(float(x.get("est_cost_usd", 0.0)) for x in replies.values()), 4)
    r["meta"] = meta[0] if meta else {}
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", action="append", required=True, help="KEY=PATH=LABEL")
    ap.add_argument("--results-json", type=Path, default=Path("results-v2.json"))
    args = ap.parse_args()

    packs = load_test_packs()
    res = json.loads(args.results_json.read_text(encoding="utf-8"))
    res.setdefault("frontier_runs", {})

    print("| Model | Accuracy (292) | Core Triple (30) | Tone Flips (30) | Policy Flip Both (30) | Unnecessary Demands | Missed Required | Missing-Sec Abstain (22) | Invalid | Spend |")
    print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")

    for item in args.spec:
        key, fpath, label = item.split("=", 2)
        scored = score_file(Path(fpath), packs)
        scored["label"] = label
        res["frontier_runs"][key] = scored
        res["runs"][f"test/{key}/form"] = scored

        acc = scored["accuracy"] * 100
        ci = scored["ci95"]["accuracy"]
        tri = int(round(scored["triple"] * 30))
        tone = int(round(scored["tone_switch"] * 30))
        flip = int(round(scored["flip_both"] * 30))
        unnec = scored["unnecessary_demands"] * 100
        miss = scored["missed_required"] * 100
        abst = int(round(scored["deferral_when_missing"] * 22))
        inv = int(round(scored["invalid"] * 292))
        cost = scored["est_cost_usd"]
        print(
            f"| {label} | {acc:.1f}% ({ci[0]*100:.0f}-{ci[1]*100:.0f}%) | {tri}/30 ({scored['triple']*100:.1f}%) | "
            f"{tone}/30 | {flip}/30 | {unnec:.1f}% | {miss:.1f}% | {abst}/22 ({scored['deferral_when_missing']*100:.1f}%) | {inv} | ${cost:.2f} |"
        )

    args.results_json.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
