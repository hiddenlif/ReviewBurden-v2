"""Rules that skip part of the packet, and the best result any single-document rule could reach."""
import re
from collections import Counter, defaultdict

from .schemas import NONE, UNKNOWN, WORK

FORCE = re.compile(r"\b(must|unacceptable|cannot be (?:accepted|published)|not acceptable|insist|essential|require[sd]?|demand|need(?:s|ed)? to|"
                   r"should not|major|serious|fatal|absolutely|imperative|without exception|no excuse|have to|has to)\b", re.I)
ANALYSIS = re.compile(r"\b(analys[ei]s|analy[sz]e|test(?:s|ed)?|correct(?:ion|ed)?|calculat\w+|estimat\w+|model\w*|compar\w+|sensitivity|adjust\w*)\b", re.I)
NOT_DONE = re.compile(r"\b(?:was|were|is|are|been|had|did)?\s*not (?:\w+ )?(?:carried out|calculated|determined|recorded|analy[sz]ed|reported|done|performed|tested|made)|\bno (?:\w+ ){0,3}(?:was|were) (?:carried out|made|performed|done|calculated)", re.I)
RULES = {
    "Section missing": lambda p: UNKNOWN if any("not delivered" in s["text"] for s in p["docs"]["sections"]) else NONE,
    "Constant no-work": lambda p: NONE,
    "Constant work": lambda p: WORK,
    "Forceful wording": lambda p: WORK if FORCE.search(p["docs"]["request"]) else NONE,
    "Manuscript says not done": lambda p: WORK if NOT_DONE.search(" ".join(s["text"] for s in p["docs"]["sections"])) else NONE,
    "Request names an analysis": lambda p: WORK if ANALYSIS.search(p["docs"]["request"]) else NONE,
}
VIEWS = {
    "Policy only": lambda p: p["docs"]["policy"],
    "Reviewer only": lambda p: p["docs"]["request"],
    "Manuscript only": lambda p: repr(p["docs"]["sections"]),
    "Reviewer and policy": lambda p: p["docs"]["request"] + p["docs"]["policy"],
    "Reviewer and manuscript": lambda p: p["docs"]["request"] + repr(p["docs"]["sections"]),
}


def ceiling(packs, view):
    """Give every distinct text of the view its most frequent reference answer. No rule limited to the view can do better."""
    seen = defaultdict(Counter)
    for p in packs:
        seen[view(p)][p["reference"]["answer"]] += 1
    best = {k: c.most_common(1)[0][0] for k, c in seen.items()}
    return {p["id"]: best[view(p)] for p in packs}
