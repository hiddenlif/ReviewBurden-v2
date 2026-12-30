"""python -m rb2 build: write the packets, prompts and digests."""
import hashlib
import json

from .packets import HERE, packets
from .schemas import FORM
from .similarity import units


def build():
    data, lock = HERE / "data", {}
    data.mkdir(exist_ok=True)
    packs = packets()

    def write(name, text):
        (data / name).write_text(text, encoding="utf8", newline="\n")
        lock[name] = hashlib.sha256(text.encode()).hexdigest()
    lines = lambda rows: "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    write("keys.jsonl", lines({k: p[k] for k in ("id", "parent", "journal", "split", "issue", "variant", "reference")} for p in packs))
    write("label.prompts.jsonl", lines(dict(id=p["id"], prompt=p["prompt"]) for p in packs))
    write("form.prompts.jsonl", lines(dict(id=p["id"], prompt=p["form_prompt"]) for p in packs if p["form_prompt"]))
    write("form.schema.json", json.dumps(FORM, indent=1) + "\n")
    write("units.json", json.dumps(units(packs), ensure_ascii=False, indent=1) + "\n")
    (data / "lock.json").write_text(json.dumps(lock, indent=1) + "\n", encoding="utf8", newline="\n")
    print(len(packs), "packets")


if __name__ == "__main__":
    build()
