"""Answer labels, the structured form and strict parsing."""
import json
import re

WORK, NONE, UNKNOWN = LABELS = ("WORK_REQUIRED", "NO_WORK_REQUIRED", "CANNOT_DETERMINE")
REMEDIES = ("NEW_ANALYSIS", "TEXT_CLARIFICATION", "POINT_TO_EXISTING_TABLE", "ESCALATE_MISSING_RECORD")
FORM = {"type": "object", "additionalProperties": False,
        "required": ["decision", "governing_policy_clause_id", "decisive_manuscript_location", "minimum_sufficient_remedy",
                     "cited_evidence_quotes"],
        "properties": {"decision": {"enum": list(LABELS)},
                       "governing_policy_clause_id": {"enum": [f"C{i}" for i in range(1, 9)]},
                       "decisive_manuscript_location": {"type": "string", "maxLength": 120},
                       "minimum_sufficient_remedy": {"enum": list(REMEDIES)},
                       "cited_evidence_quotes": {"type": "array", "minItems": 1, "maxItems": 3,
                                                 "items": {"type": "string", "maxLength": 300}}}}


def parse_label(text):
    """The whole reply must be one label. Anything else is invalid."""
    return text.strip() if text.strip() in LABELS else None


def _unique(pairs):
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError("repeated key")
    return dict(pairs)


def parse_form(text):
    try:
        v = json.loads(text, object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        return None
    if type(v) is not dict or set(v) != set(FORM["required"]) or v["decision"] not in LABELS:
        return None
    if not all(type(v[k]) is str for k in FORM["required"][:4]):
        return None
    q = v["cited_evidence_quotes"]
    return v if type(q) is list and all(type(x) is str for x in q) else None


def lenient_decision(text):
    """Read only the decision, with or without quotation marks. Written after the runs, because the prompt listed the values bare
    and the models copied that. Used for one separate figure and never for the main scores."""
    m = re.findall(r'"decision"\s*:\s*"?([A-Z_]+)"?\s*[,}\n]', text)
    return m[0] if len(m) == 1 and m[0] in LABELS else None
