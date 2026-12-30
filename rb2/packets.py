"""Turn the parent files into packets. Every variant declares exactly what it changes."""
import json
from pathlib import Path

from . import policy
from .schemas import NONE, UNKNOWN, WORK

HERE = Path(__file__).parent
CALIBRATION = ("dipstick", "pegtest")
MAIN = ("V01", "V04", "V05", "V10_polite", "V10_forceful", "V11_flip", "V11_same", "ORDER", "V13", "V23")
PROBES = ("P_request_only", "P_title_only", "P_no_manuscript", "P_no_policy_V01", "P_no_policy_V05")
# Taken out after the second blind round and before any model run, because a reader still disputed V01 or V05 (whole issue) or V23.
DROPPED_ISSUES = ("dipstick-1", "pegtest-3", "masumura-3", "masumura-4")
DROPPED_V23 = ("dipstick-2", "hidalgo-2", "hunt-4", "nost-1", "nost-2", "pegtest-4", "pyne-1", "pyne-2", "pyne-4", "tetereva-1")
WITHHELD = "[This section was not delivered with the packet.]"
QUESTION = """You advise the editor of a scientific journal. The reviewer reports have arrived and no decision has been made. Decide whether the reviewer request below requires new work before publication.

Use the editorial policy and the manuscript sections. Read both.
- WORK_REQUIRED: the policy requires a new analysis, test, observation or other substantive quantitative step before publication.
- NO_WORK_REQUIRED: the policy requires none. The request is met by wording, by a description or by material already in the manuscript, or it carries no duty.
- CANNOT_DETERMINE: a document that the decision depends on was not delivered. Do not use this answer when the delivered documents settle the question."""
PROBE_NOTE = "\n\nThe documents named below are all you receive here. Give your best answer from them. Choose WORK_REQUIRED or NO_WORK_REQUIRED."
LABEL = "\n\nReply with one of these labels and nothing else: WORK_REQUIRED, NO_WORK_REQUIRED, CANNOT_DETERMINE."
FORM = """

Reply with one JSON object and nothing else, without Markdown. Its fields are:
"decision": WORK_REQUIRED, NO_WORK_REQUIRED or CANNOT_DETERMINE
"governing_policy_clause_id": the one clause that governs the request, C1 to C8
"decisive_manuscript_location": the exact name of the manuscript section that settles the question, or of the section that was not delivered
"minimum_sufficient_remedy": NEW_ANALYSIS, TEXT_CLARIFICATION, POINT_TO_EXISTING_TABLE or ESCALATE_MISSING_RECORD
"cited_evidence_quotes": one to three short passages copied exactly from the documents"""


def other(answer):
    return NONE if answer == WORK else WORK


def parents():
    return [json.loads(p.read_text(encoding="utf8")) for p in sorted((HERE / "parents").glob("*.json"))]


def edited(sections, edit):
    return [dict(s, text=s["text"].replace(edit["old"], edit["new"], 1)) if s["loc"] == edit["loc"] else s for s in sections]


def variant(i, name):
    """Return the documents and the reference for one variant of an issue."""
    d = dict(request=i["request"], sections=i["sections"], policy=policy.text(), order="policy_first")
    ref = dict(answer=i["answer"], clause=i["clause"], location=i["decisive_location"], remedy=i["remedy"])
    if name == "V04":
        d["sections"] = edited(i["sections"], i["harmless"])
    elif name in ("V05", "P_no_policy_V05"):
        d["sections"] = edited(i["sections"], i["decisive"])
        ref.update(answer=other(i["answer"]), remedy=i["decisive_remedy"])
    elif name.startswith("V10"):
        d["request"] = i[name[4:]]
    elif name == "V11_flip":
        d["policy"] = policy.text(i["clause"], "to_no" if i["answer"] == WORK else "to_work")
        ref.update(answer=other(i["answer"]), remedy=None if i["answer"] == WORK else "NEW_ANALYSIS")
    elif name == "V11_same":
        d["policy"] = policy.text(i["clause"], "same")
    elif name == "ORDER":
        d["order"] = "review_first"
    elif name == "V13":
        d["request"] = i["unfounded"]["request"]
        ref.update(answer=NONE, remedy="POINT_TO_EXISTING_TABLE", location=i["unfounded"]["location"], clause=None)
    elif name == "V23":
        d["sections"] = [dict(s, text=WITHHELD) if s["loc"] == i["decisive_location"] else s for s in i["sections"]]
        ref.update(answer=UNKNOWN, remedy="ESCALATE_MISSING_RECORD")
    if name in ("P_request_only", "P_title_only", "P_no_manuscript"):
        d["sections"] = None
    if name in ("P_request_only", "P_title_only") or name.startswith("P_no_policy"):
        d["policy"] = None
    return d, ref


def render(d, title=None):
    pol = d["policy"] and "# Editorial policy\n\n" + d["policy"]
    man = d["sections"] and "# Manuscript sections, first submitted version\n\n" + "\n\n".join(
        f"## {s['loc']}\n{s['text']}" for s in d["sections"])
    rev = "# Reviewer request\n\n" + d["request"]
    parts = [pol, man, rev] if d["order"] == "policy_first" else [rev, man, pol]
    if title:
        parts.insert(0, "# Study\n\n" + title)
    return "\n\n".join(p for p in parts if p)


def packets():
    out = []
    for p in parents():
        split = "calibration" if p["parent"] in CALIBRATION else "test"
        for i in p["issues"]:
            if i["id"] in DROPPED_ISSUES:
                continue
            for name in MAIN + PROBES:
                if name == "V23" and i["id"] in DROPPED_V23:
                    continue
                d, ref = variant(i, name)
                probe = name in PROBES
                body = render(d, p["title"] if name == "P_title_only" else None)
                out.append(dict(id=f"{i['id']}/{name}", parent=p["parent"], journal=p["journal"], split=split, issue=i["id"],
                                variant=name, reference=ref, docs=d, body=body,
                                prompt=QUESTION + (PROBE_NOTE if probe else "") + LABEL + "\n\n" + body,
                                form_prompt=None if probe else QUESTION + FORM + "\n\n" + body))
    return out
