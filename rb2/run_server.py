"""Send a prompt file to a vLLM server and save replies in the format of run_vllm.py.

python run_server.py MODEL URL PROMPTS OUT [--modes raw constrained choice] [--seeds 0 29 71] [--schema FILE] [--choices A B]
The access token comes from the environment variable VLLM_API_KEY. The server must hold the pinned revision and run vLLM 0.24.0."""
import argparse
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PINS = {"3b": ("Qwen/Qwen2.5-3B-Instruct-AWQ", "3559b226e8ce77211e2c1bd7ddfb7686fec4d6dd"),
        "7b": ("Qwen/Qwen2.5-7B-Instruct-AWQ", "b25037543e9394b818fdfca67ab2a00ecc7dd641"),
        "14b": ("Qwen/Qwen2.5-14B-Instruct-AWQ", "539535859b135b0244c91f3e59816150c8056698")}


def call(url, body=None, tries=6):
    head = {"Authorization": "Bearer " + os.environ["VLLM_API_KEY"], "Content-Type": "application/json", "User-Agent": "run-server/1"}
    for n in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=head)
            with urllib.request.urlopen(req, timeout=95) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429 or n == tries - 1:
                raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if n == tries - 1:
                raise
        time.sleep(3 * (n + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("model", choices=PINS)
    ap.add_argument("url")
    ap.add_argument("prompts", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--modes", nargs="+", default=["raw", "constrained"], choices=["raw", "constrained", "choice"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 29, 71])
    ap.add_argument("--schema", type=Path)
    ap.add_argument("--choices", nargs="+")
    ap.add_argument("--tokens", type=int, default=768)
    ap.add_argument("--gpu", default="")
    a = ap.parse_args()
    name, revision = PINS[a.model]
    version = call(a.url + "/version")["version"]
    served = call(a.url + "/v1/models")["data"][0]
    assert version == "0.24.0" and served["id"] == name, (version, served["id"])
    raw = a.prompts.read_bytes()
    rows = [json.loads(x) for x in raw.decode().splitlines()]
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / f"{a.prompts.stem}-{a.model}.jsonl"
    with path.open("x", encoding="utf8", newline="\n") as out:
        meta = dict(model=name, revision=revision, precision="awq", vllm=version, gpu=a.gpu, tokens=a.tokens,
                    context=served["max_model_len"], prompts=hashlib.sha256(raw).hexdigest(), modes=a.modes, seeds=a.seeds, route="server")
        print(json.dumps({"meta": meta}), file=out)
        for mode in a.modes:
            for seed in a.seeds:
                extra = dict(temperature=.25, top_p=.95, seed=seed) if seed else dict(temperature=0)
                if mode == "constrained":
                    extra["structured_outputs"] = {"json": json.loads(a.schema.read_text())}
                if mode == "choice":
                    extra.update(structured_outputs={"choice": a.choices}, logprobs=True, top_logprobs=20)

                def one(r):
                    # The server otherwise takes top_k and repetition_penalty from the model repository. run_vllm.py uses neither.
                    d = call(a.url + "/v1/chat/completions", dict(model=name, messages=[{"role": "user", "content": r["prompt"]}],
                                                                  max_tokens=a.tokens, **extra))
                    c = d["choices"][0]
                    rec = dict(id=r["id"], mode=mode, seed=seed, text=c["message"]["content"] or "", finish=c["finish_reason"],
                               tokens=d["usage"]["completion_tokens"], prompt_tokens=d["usage"]["prompt_tokens"],
                               prompt_sha=hashlib.sha256(r["prompt"].encode()).hexdigest())
                    if mode == "choice":
                        rec["first"] = {v["token"]: round(v["logprob"], 4) for v in c["logprobs"]["content"][0]["top_logprobs"]}
                    return rec
                start = time.time()
                with ThreadPoolExecutor(48) as pool:
                    for rec in pool.map(one, rows):
                        print(json.dumps(rec), file=out)
                out.flush()
                print(a.model, a.prompts.stem, mode, seed, len(rows), round(time.time() - start, 1), "s", flush=True)


if __name__ == "__main__":
    main()
