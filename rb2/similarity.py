"""Duplicate and near-duplicate checks between the ten parents. The embedding part runs where transformers is installed."""
import hashlib
import itertools
import json
import re
import sys


def norm(s):
    return re.sub(r"\W+", " ", s).lower().strip()


def shingles(s, n=5):
    w = norm(s).split()
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def band(value, limit, margin):
    return "alert" if value >= limit else "inspect" if value >= limit - margin else "clear"


def units(packs):
    """The study-specific text of each issue: request and original sections."""
    return {p["issue"]: (p["parent"], p["docs"]["request"] + "\n" + "\n".join(s["text"] for s in p["docs"]["sections"]))
            for p in packs if p["variant"] == "V01"}


def compare(texts, cosine=None):
    rows, sh = [], {k: shingles(t) for k, (_, t) in texts.items()}
    for a, b in itertools.combinations(sorted(texts), 2):
        cross = texts[a][0] != texts[b][0]
        ta, tb = texts[a][1], texts[b][1]
        j = jaccard(sh[a], sh[b])
        r = dict(a=a, b=b, cross_parent=cross, exact=hashlib.sha256(ta.encode()).digest() == hashlib.sha256(tb.encode()).digest(),
                 normalized=norm(ta) == norm(tb), jaccard=round(j, 4), jaccard_band=band(j, .80, .03))
        if cosine:
            c = cosine[a, b]
            r.update(cosine=round(c, 4), cosine_band=band(c, .90, .02))
        rows.append(r)
    return rows


def embed(texts):
    """Mean over 400-token windows of the normalized bge-small vectors."""
    import torch
    from transformers import AutoModel, AutoTokenizer
    name = "BAAI/bge-small-en-v1.5"
    tok, model = AutoTokenizer.from_pretrained(name), AutoModel.from_pretrained(name).eval()
    vec = {}
    for k, (_, t) in texts.items():
        ids = tok(t, add_special_tokens=False)["input_ids"]
        parts = [tok.decode(ids[i:i + 400]) for i in range(0, len(ids), 400)]
        with torch.no_grad():
            h = model(**tok(parts, padding=True, truncation=True, max_length=512, return_tensors="pt")).last_hidden_state[:, 0]
        v = torch.nn.functional.normalize(h, dim=1).mean(0)
        vec[k] = v / v.norm()
    return {(a, b): float(vec[a] @ vec[b]) for a, b in itertools.combinations(sorted(texts), 2)}


if __name__ == "__main__":
    source, target = sys.argv[1:3]
    texts = {k: tuple(v) for k, v in json.load(open(source, encoding="utf8")).items()}
    json.dump(compare(texts, embed(texts)), open(target, "w", encoding="utf8"), indent=1)
