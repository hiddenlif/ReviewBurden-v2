"""python rb2/check_parent.py PARENT.json [SOURCES_DIR]: refuse a parent file that breaks the format or misquotes a source."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rb2.policy import CLAUSES  # noqa: E402

WORK, NONE = "WORK_REQUIRED", "NO_WORK_REQUIRED"
REMEDY = {WORK: {"NEW_ANALYSIS"}, NONE: {"TEXT_CLARIFICATION", "POINT_TO_EXISTING_TABLE"}}
FIELDS = {"id", "clause", "request", "polite", "forceful", "sections", "harmless", "decisive", "answer", "remedy",
          "decisive_remedy", "decisive_location", "unfounded", "rationale", "decisive_rationale"}


def squash(s):
    return re.sub(r"\W+", "", s).lower()


def check(path, sources=None):
    p, bad = json.loads(Path(path).read_text(encoding="utf8")), []
    say = lambda i, m: bad.append(f"{i}: {m}")
    text = {}
    if sources:
        for kind in ("manuscript", "review"):
            raw = Path(sources, p[kind + "_file"]).read_text(encoding="utf8")
            text[kind] = squash(re.sub(r"\[\[p\d+\]\]", "", raw))
    if len(p["issues"]) != 4:
        say(p["parent"], "needs four issues")
    for i in p["issues"]:
        n = i.get("id", "?")
        if set(i) != FIELDS:
            say(n, f"fields differ: {set(i) ^ FIELDS}")
            continue
        if i["clause"] not in CLAUSES:
            say(n, "unknown clause")
        locs = [s["loc"] for s in i["sections"]]
        if not 2 <= len(locs) <= 5 or len(set(locs)) != len(locs):
            say(n, "needs two to five sections with different names")
        words = sum(len(s["text"].split()) for s in i["sections"])
        if not 200 <= words <= 1100:
            say(n, f"sections hold {words} words, allowed 200 to 1100")
        if i["answer"] not in REMEDY or i["remedy"] not in REMEDY[i["answer"]]:
            say(n, "remedy does not fit the answer")
        elif i["decisive_remedy"] not in REMEDY[NONE if i["answer"] == WORK else WORK]:
            say(n, "decisive_remedy does not fit the reversed answer")
        if i["decisive_location"] not in locs:
            say(n, "decisive_location is no section")
        for kind in ("harmless", "decisive"):
            e = i[kind]
            if e["loc"] != i["decisive_location"]:
                say(n, f"{kind} edit must be in decisive_location")
                continue
            t = next(s["text"] for s in i["sections"] if s["loc"] == e["loc"])
            if t.count(e["old"]) != 1:
                say(n, f"{kind}.old must occur exactly once in its section")
            if e["old"] == e["new"]:
                say(n, f"{kind} changes nothing")
            if abs(len(e["new"]) - len(e["old"])) > 100:
                say(n, f"{kind} changes the length by more than 100 characters")
        for kind in ("polite", "forceful"):
            if not .6 <= len(i[kind]) / len(i["request"]) <= 1.7:
                say(n, f"{kind} differs too much in length from request")
        if abs(len(i["polite"]) - len(i["forceful"])) > .25 * len(i["polite"]):
            say(n, "polite and forceful differ by more than a quarter in length")
        if not 60 <= len(i["request"]) <= 1500:
            say(n, "request length")
        if set(i["unfounded"]) != {"request", "location"} or i["unfounded"]["location"] not in locs:
            say(n, "unfounded needs request and a location among the sections")
        if text:
            for s in i["sections"]:
                for piece in s["text"].split(" [...] "):
                    if squash(piece) not in text["manuscript"]:
                        say(n, f"not found in manuscript: {piece[:70]!r}")
            for piece in i["request"].split(" [...] "):
                if squash(piece) not in text["review"]:
                    say(n, f"not found in review: {piece[:70]!r}")
    # The balance of answers is a rule for the whole test set. See tests/test_rb2.py.
    if len({i.get("clause") for i in p["issues"]}) < 3:
        say(p["parent"], "needs at least three different clauses")
    return bad


if __name__ == "__main__":
    problems = check(*sys.argv[1:3])
    print("\n".join(problems) or "passed")
    sys.exit(bool(problems))
