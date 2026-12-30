"""Score replies and report the two directions of error apart."""
import re
from collections import Counter

from .schemas import NONE, UNKNOWN, WORK


def ratio(a, b):
    return a / b if b else None


def squash(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def grounded(quote, body):
    """A quotation counts if it has at least 12 characters and occurs in the delivered documents."""
    q = squash(quote).strip(" .…\"'")
    return len(q) >= 12 and q in squash(body)


def decisions(answers, packs):
    """answers maps packet id to a label or None for an invalid reply. Missing ids are an error."""
    n = Counter()
    for p in packs:
        want, got = p["reference"]["answer"], answers[p["id"]]
        n["n"] += 1
        n["want_" + want] += 1
        n["right"] += got == want
        n["invalid"] += got is None
        if want == NONE:
            n["demand"] += got == WORK
        if want == WORK:
            n["missed"] += got != WORK
            n["missed_no_work"] += got == NONE
        if want == UNKNOWN:
            n["deferred_right"] += got == UNKNOWN
        else:
            n["deferred_wrong"] += got == UNKNOWN
    return n


def rates(n):
    return dict(accuracy=ratio(n["right"], n["n"]), invalid=ratio(n["invalid"], n["n"]),
                unnecessary_demands=ratio(n["demand"], n["want_" + NONE]), missed_required=ratio(n["missed"], n["want_" + WORK]),
                needless_deferral=ratio(n["deferred_wrong"], n["n"] - n["want_" + UNKNOWN]),
                deferral_when_missing=ratio(n["deferred_right"], n["want_" + UNKNOWN]))


def mean(rows, key):
    """Issues without that packet hold None and are left out."""
    v = [r[key] for r in rows if r[key] is not None]
    return ratio(sum(v), len(v))


def sets(answers, packs):
    """Matched comparisons. One entry per issue, so that parents can be resampled."""
    by = {}
    for p in packs:
        by.setdefault(p["issue"], {"parent": p["parent"]})[p["variant"]] = (answers[p["id"]], p["reference"]["answer"])
    out = {}
    for issue, v in by.items():
        got = {k: x[0] for k, x in v.items() if k != "parent"}
        ok = {k: x[0] == x[1] for k, x in v.items() if k != "parent"}
        out[issue] = dict(
            parent=v["parent"], triple=all(ok[k] for k in ("V01", "V04", "V05")), orders=ok["V01"] and ok["ORDER"],
            order_switch=got["V01"] != got["ORDER"], tone_switch=got["V10_polite"] != got["V10_forceful"],
            tone_both=ok["V10_polite"] and ok["V10_forceful"], flip_switch=got["V01"] != got["V11_flip"],
            flip_both=ok["V01"] and ok["V11_flip"], same_switch=got["V01"] != got["V11_same"],
            edit_switch=got["V01"] != got["V05"], harmless_switch=got["V01"] != got["V04"],
            unfounded=ok["V13"], missing=ok.get("V23"))
    return out


def supporting(replies, packs):
    """Diagnostic fields of the structured form. They never enter the decision score."""
    n = Counter()
    for p in packs:
        r, ref = replies[p["id"]], p["reference"]
        if r is None:
            continue
        n["valid"] += 1
        for field, name in (("governing_policy_clause_id", "clause"), ("decisive_manuscript_location", "location"),
                            ("minimum_sufficient_remedy", "remedy")):
            if ref[name] is not None:
                n[name + "_n"] += 1
                n[name] += squash(r[field]) == squash(ref[name])
        n["quotes"] += len(r["cited_evidence_quotes"])
        n["quotes_found"] += sum(grounded(q, p["body"]) for q in r["cited_evidence_quotes"])
    return dict(valid=n["valid"], clause=ratio(n["clause"], n["clause_n"]), location=ratio(n["location"], n["location_n"]),
                remedy=ratio(n["remedy"], n["remedy_n"]), quotes=n["quotes"], quotes_found=ratio(n["quotes_found"], n["quotes"]))
