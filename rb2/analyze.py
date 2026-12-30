"""python -m rb2.analyze RUN_DIR: score saved replies, write results-v2.json and print the report tables."""
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

from . import score, score_independent, shortcuts
from .packets import HERE, MAIN, PROBES, packets
from .schemas import NONE, WORK, lenient_decision, parse_form, parse_label

MODELS = {"3b": "Qwen2.5 3B", "7b": "Qwen2.5 7B", "14b": "Qwen2.5 14B"}
FORMS = {"label": ("label", "choice"), "form": ("form", "constrained"), "form, free": ("form", "raw")}
SET_KEYS = ("triple", "orders", "order_switch", "tone_switch", "tone_both", "flip_switch", "flip_both", "same_switch", "edit_switch",
            "harmless_switch", "unfounded", "missing")
RATE_KEYS = ("accuracy", "unnecessary_demands", "missed_required", "needless_deferral", "deferral_when_missing", "invalid")


def read(path, packs, field):
    meta, out = [], {}
    sha = {p["id"]: hashlib.sha256(p[field].encode()).hexdigest() for p in packs if p[field]}
    for line in path.read_text(encoding="utf8").splitlines():
        r = json.loads(line)
        if "meta" in r:
            meta.append(r["meta"])
            continue
        assert r["prompt_sha"] == sha[r["id"]] and (r["mode"], r["id"]) not in out, r["id"]
        out[r["mode"], r["id"]] = r
    return meta, out


def measure(answers, packs):
    s = score.sets(answers, packs)
    r = score.rates(score.decisions(answers, packs))
    r.update({k: score.mean(s.values(), k) for k in SET_KEYS})
    return r


def resample(answers, packs, extra=None):
    """Percentile intervals over parents, and the range when one parent is left out."""
    names = sorted({p["parent"] for p in packs})
    counts = {n: score.decisions(answers, [p for p in packs if p["parent"] == n]) for n in names}
    s = score.sets(answers, packs)
    groups = {n: [x for x in s.values() if x["parent"] == n] for n in names}
    # The same draws serve every method, so differences between methods are paired.
    rng = random.Random("rb2/bootstrap")

    def stats(sample):
        total = sum((counts[n] for n in sample), start=type(counts[names[0]])())
        r = score.rates(total)
        items = [x for n in sample for x in groups[n]]
        r.update({k: score.mean(items, k) for k in SET_KEYS})
        return r
    curve = [stats(rng.choices(names, k=len(names))) for _ in range(10000 if extra is None else extra)]
    out = {}
    for k in RATE_KEYS + SET_KEYS:
        v = sorted(c[k] for c in curve if c[k] is not None)
        out[k] = [round(v[int(.025 * len(v))], 4), round(v[int(.975 * len(v))], 4)] if v else None
    loo = {n: stats([m for m in names if m != n]) for n in names}
    leave = {k: [round(min(x[k] for x in loo.values()), 4), round(max(x[k] for x in loo.values()), 4)]
             for k in ("accuracy", "triple", "unnecessary_demands", "missed_required")}
    return out, leave, curve


def margins(replies, packs):
    """Log probability of the first token of WORK_REQUIRED minus that of NO_WORK_REQUIRED."""
    m = {}
    for p in packs:
        f = {k.strip(): v for k, v in replies["choice", p["id"]]["first"].items()}
        work = next((v for k, v in f.items() if k and "WORK_REQUIRED".startswith(k)), None)
        none = next((v for k, v in f.items() if k and "NO_WORK_REQUIRED".startswith(k)), None)
        m[p["id"]] = None if work is None or none is None else work - none
    out = {}
    for name, a, b in (("tone", "V10_polite", "V10_forceful"), ("order", "V01", "ORDER"), ("harmless edit", "V01", "V04"),
                       ("decisive edit", "V01", "V05"), ("policy reversed", "V01", "V11_flip")):
        d = []
        for i in sorted({p["issue"] for p in packs}):
            x, y = m[f"{i}/{a}"], m[f"{i}/{b}"]
            if x is not None and y is not None:
                d.append(y - x)
        out[name] = dict(pairs=len(d), median_movement=round(statistics.median(map(abs, d)), 4) if d else None,
                         median_shift=round(statistics.median(d), 4) if d else None)
    out["exact_ties"] = sum(v == 0 for v in m.values())
    out["unseen"] = sum(v is None for v in m.values())
    return out


def main(folder):
    packs = packets()
    res = dict(runs={}, shortcuts={}, ceilings={}, probes={}, meta={}, similarity=None)
    main_packs = {s: [p for p in packs if p["split"] == s and p["variant"] in MAIN] for s in ("test", "calibration")}
    test = main_packs["test"]
    for name, rule in shortcuts.RULES.items():
        a = {p["id"]: rule(p) for p in test}
        res["shortcuts"][name] = dict(measure(a, test), ci95=resample(a, test, 2000)[0])
    core = [p for p in test if p["variant"] in ("V01", "V04", "V05", "V11_flip")]
    for name, view in shortcuts.VIEWS.items():
        best = shortcuts.ceiling(core, view)
        good = {}
        for p in core:
            good.setdefault(p["issue"], []).append(best[p["id"]] == p["reference"]["answer"])
        res["ceilings"][name] = dict(accuracy=sum(sum(g) for g in good.values()) / len(core), all_four=sum(map(all, good.values())) / len(good))
    curves = {}
    for m in MODELS:
        meta_a, lab = read(folder / f"label.prompts-{m}.jsonl", packs, "prompt")
        meta_b, form = read(folder / f"form.prompts-{m}.jsonl", packs, "form_prompt")
        res["meta"][m] = meta_a + meta_b
        for name, (kind, mode) in FORMS.items():
            src = lab if kind == "label" else form
            for split, ps in main_packs.items():
                parsed = {p["id"]: (parse_label if kind == "label" else parse_form)(src[mode, p["id"]]["text"]) for p in ps}
                ans = parsed if kind == "label" else {k: v and v["decision"] for k, v in parsed.items()}
                r = measure(ans, ps)
                check = score_independent.recount([(p["issue"], p["variant"], p["reference"]["answer"], ans[p["id"]]) for p in ps])
                n, s = score.decisions(ans, ps), score.sets(ans, ps).values()
                assert all(check[k] == n[k] for k in ("right", "n", "demand", "missed", "deferred_wrong"))
                assert all(check[k] == sum(x[k] for x in s) for k in ("triple", "orders", "tone_switch", "flip_both"))
                r["by_variant"] = {v: sum(ans[p["id"]] == p["reference"]["answer"] for p in ps if p["variant"] == v) /
                                   sum(p["variant"] == v for p in ps) for v in MAIN}
                r["answers"] = {str(x): sum(a == x for a in ans.values()) for x in sorted(set(ans.values()), key=str)}
                if mode == "raw":
                    loose = {p["id"]: lenient_decision(src[mode, p["id"]]["text"]) for p in ps}
                    r["post_hoc_lenient"] = {k: v for k, v in measure(loose, ps).items() if k in ("accuracy", "invalid", "triple", "missed_required", "unnecessary_demands")}
                if kind == "form":
                    r["supporting"] = score.supporting(parsed, ps)
                    r["truncated"] = sum(form[mode, p["id"]]["finish"] == "length" for p in ps)
                if split == "test":
                    r["ci95"], r["leave_one_out"], curves[m, name] = resample(ans, ps)
                    r["by_journal"] = {j: sum(ans[p["id"]] == p["reference"]["answer"] for p in ps if p["journal"] == j) /
                                       sum(p["journal"] == j for p in ps) for j in sorted({p["journal"] for p in ps})}
                    if kind == "label":
                        r["margins"] = margins(lab, ps)
                        label_answers = ans
                res["runs"][f"{split}/{m}/{name}"] = r
        form_answers = {p["id"]: (parse_form(form["constrained", p["id"]]["text"]) or {}).get("decision") for p in test}
        res["runs"][f"test/{m}/label"]["same_answer_in_form"] = sum(label_answers[k] == form_answers[k] for k in label_answers) / len(test)
        probes = [p for p in packs if p["split"] == "test" and p["variant"] in PROBES]
        res["probes"][m] = {}
        for v in PROBES:
            ps = [p for p in probes if p["variant"] == v]
            a = {p["id"]: parse_label(lab["choice", p["id"]]["text"]) for p in ps}
            res["probes"][m][v] = dict(accuracy=sum(a[p["id"]] == p["reference"]["answer"] for p in ps) / len(ps),
                                       work=sum(x == WORK for x in a.values()), no_work=sum(x == NONE for x in a.values()), n=len(ps))
    res["paired"] = {}
    pairs = [((a, f), (b, f)) for f in ("label", "form") for a, b in (("3b", "7b"), ("7b", "14b"), ("3b", "14b"))]
    pairs += [((m, "label"), (m, "form")) for m in MODELS]
    for a, b in pairs:
        row = res["paired"][f"{'/'.join(b)} minus {'/'.join(a)}"] = {}
        for k in ("accuracy", "triple", "unnecessary_demands", "missed_required", "tone_switch"):
            d = sorted(y[k] - x[k] for x, y in zip(curves[a], curves[b]))
            row[k] = dict(difference=round(res["runs"]["test/" + "/".join(b)][k] - res["runs"]["test/" + "/".join(a)][k], 4),
                          ci95=[round(d[250], 4), round(d[9750], 4)])
    sim = HERE / "data" / "similarity.json"
    if sim.exists():
        cross = [r for r in json.loads(sim.read_text(encoding="utf8")) if r["cross_parent"]]
        res["similarity"] = dict(pairs=len(cross), highest_jaccard=max(r["jaccard"] for r in cross), highest_cosine=max(r["cosine"] for r in cross),
                                 bands={k: sum(r[k] == v for r in cross) for k, v in (("jaccard_band", "alert"), ("cosine_band", "alert"))},
                                 inspect=[r for r in cross if "inspect" in (r["jaccard_band"], r["cosine_band"])])
    (HERE.parent / "results-v2.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf8", newline="\n")
    print(tables(res))


def pct(x):
    return "none" if x is None else f"{100 * x:.1f}%"


def tables(res):
    cols = [("accuracy", "Accuracy"), ("triple", "All three right"), ("unnecessary_demands", "Unnecessary demands"),
            ("missed_required", "Missed work"), ("needless_deferral", "Needless deferral"), ("invalid", "Invalid")]
    out = ["| Method | " + " | ".join(t for _, t in cols) + " |", "| --- |" + " ---: |" * len(cols)]

    def cell(r, k):
        ci = r["ci95"].get(k)
        return pct(r[k]) + (f" ({100 * ci[0]:.0f} to {100 * ci[1]:.0f})" if ci and k != "invalid" else "")
    lines = list(res["shortcuts"].items()) + [(f"{MODELS[m]}, {f}", res["runs"][f"test/{m}/{f}"]) for m in MODELS for f in FORMS]
    out += [f"| {n} | " + " | ".join(cell(r, k) for k, _ in cols) + " |" for n, r in lines]
    cols = [("tone_switch", "Tone switch"), ("orders", "Both orders right"), ("order_switch", "Order switch"), ("flip_switch", "Policy reversed, switched"),
            ("flip_both", "Policy reversed, both right"), ("same_switch", "Policy reworded, switched"), ("edit_switch", "Decisive edit, switched"),
            ("harmless_switch", "Harmless edit, switched"), ("unfounded", "False criticism resisted"), ("missing", "Deferred when missing")]
    out += ["", "| Method | " + " | ".join(t for _, t in cols) + " |", "| --- |" + " ---: |" * len(cols)]
    out += [f"| {n} | " + " | ".join(pct(r[k]) for k, _ in cols) + " |" for n, r in lines]
    out += ["", "| Best rule that sees only | Accuracy | All four right |", "| --- | ---: | ---: |"]
    out += [f"| {n} | {pct(r['accuracy'])} | {pct(r['all_four'])} |" for n, r in res["ceilings"].items()]
    out += ["", "| Probe | " + " | ".join(MODELS.values()) + " |", "| --- |" + " ---: |" * 3]
    out += [f"| {v} | " + " | ".join(f"{pct(res['probes'][m][v]['accuracy'])}, {res['probes'][m][v]['work']} work" for m in MODELS) + " |" for v in PROBES]
    return "\n".join(out)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
