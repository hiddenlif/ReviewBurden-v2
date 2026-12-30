"""Local or rented vLLM. Reads prompts only. Each reply is saved as generated, with its finish reason.

python run_vllm.py MODEL PROMPTS.jsonl OUT_DIR --modes raw constrained --schema schema.json --tokens 512
A second start skips every (id, mode, seed) already saved."""
import argparse
import hashlib
import json
import os
import platform
import time
from pathlib import Path

PINS = {"3b": "Qwen/Qwen2.5-3B-Instruct-AWQ", "7b": "Qwen/Qwen2.5-7B-Instruct-AWQ", "14b": "Qwen/Qwen2.5-14B-Instruct-AWQ"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model", choices=PINS)
    ap.add_argument("prompts", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--modes", nargs="+", default=["raw", "constrained"], choices=["raw", "constrained", "choice"])
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 29, 71])
    ap.add_argument("--schema", type=Path)
    ap.add_argument("--choices", nargs="+")
    ap.add_argument("--tokens", type=int, default=512)
    ap.add_argument("--context", type=int, default=8192)
    ap.add_argument("--memory", type=float, default=.85)
    a = ap.parse_args()
    from vllm import LLM, SamplingParams, __version__
    from vllm.sampling_params import StructuredOutputsParams
    raw = a.prompts.read_bytes()
    rows = [json.loads(x) for x in raw.decode().splitlines()]
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / f"{a.prompts.stem}-{a.model}.jsonl"
    done = set()
    if path.exists():
        lines = path.read_text(encoding="utf8").split("\n")
        good = [x for x in lines[:-1] if x]          # an unfinished last line is dropped
        path.write_text("".join(x + "\n" for x in good), encoding="utf8")
        done = {(r["id"], r["mode"], r["seed"]) for r in map(json.loads, good) if "id" in r}
    todo = [(m, s) for m in a.modes for s in a.seeds if any((r["id"], m, s) not in done for r in rows)]
    if not todo:
        return print("nothing left to run")
    llm = LLM(PINS[a.model], quantization="awq", max_model_len=a.context, gpu_memory_utilization=a.memory, seed=0,
              enable_prefix_caching=False, kernel_config=dict(enable_flashinfer_autotune=False))
    tok = llm.get_tokenizer()
    texts = {r["id"]: tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=False,
                                              add_generation_prompt=True) for r in rows}
    sizes = {i: len(tok.encode(t, add_special_tokens=False)) for i, t in texts.items()}
    assert max(sizes.values()) + a.tokens <= a.context, "a prompt and its answer do not fit"
    import torch
    with path.open("a", encoding="utf8", newline="\n") as out:
        meta = dict(model=PINS[a.model], revision=os.path.basename(os.path.realpath(llm.llm_engine.model_config.model))
                    if os.path.isdir(llm.llm_engine.model_config.model) else snapshot(PINS[a.model]),
                    precision="awq", vllm=__version__, torch=torch.__version__, gpu=torch.cuda.get_device_name(),
                    python=platform.python_version(), tokens=a.tokens, context=a.context,
                    longest_prompt=max(sizes.values()), prompts=hashlib.sha256(raw).hexdigest(), modes=a.modes, seeds=a.seeds)
        print(json.dumps({"meta": meta}), file=out, flush=True)
        for mode, seed in todo:
            part = [r for r in rows if (r["id"], mode, seed) not in done]
            guide = None
            if mode == "constrained":
                guide = StructuredOutputsParams(json=json.loads(a.schema.read_text()))
            if mode == "choice":
                guide = StructuredOutputsParams(choice=a.choices)
            sampling = dict(temperature=.25, top_p=.95, seed=seed) if seed else dict(temperature=0)
            params = SamplingParams(max_tokens=a.tokens, structured_outputs=guide, logprobs=20 if mode == "choice" else None, **sampling)
            start = time.time()
            for r, o in zip(part, llm.generate([texts[r["id"]] for r in part], params, use_tqdm=False), strict=True):
                c = o.outputs[0]
                rec = dict(id=r["id"], mode=mode, seed=seed, text=c.text, finish=c.finish_reason, tokens=len(c.token_ids),
                           prompt_tokens=sizes[r["id"]], prompt_sha=hashlib.sha256(r["prompt"].encode()).hexdigest())
                if mode == "choice":
                    rec["first"] = {v.decoded_token: round(v.logprob, 4) for v in c.logprobs[0].values()}
                print(json.dumps(rec), file=out)
            out.flush()
            os.fsync(out.fileno())
            print(a.model, mode, seed, len(part), round(time.time() - start, 1), "s", flush=True)


def snapshot(name):
    from huggingface_hub import snapshot_download
    return os.path.basename(snapshot_download(name, local_files_only=True))


if __name__ == "__main__":
    main()
