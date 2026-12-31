# ReviewBurden v2 report

Does a reviewer's request require new work under a written journal policy? Nine models spanning two open-weight families and two commercial providers judged 30 requests from real public reviews, each in up to ten matched versions (292 test packets). Scaling non-reasoning Qwen2.5 by 24x from 3B to 72B left all-three-core-edits accuracy stuck at 5 of 30 (peaking at 6 of 30 on 32B), still trailing a phrase rule ("was not carried out") that got 15 of 30. Commercial frontier models broke that plateau cleanly: Claude Haiku 5.5 solved 22 of 30 triples (94.5% overall accuracy, 21 of 22 missing-section abstentions), GPT-5.5 solved 23 of 30 (89.7%, with 10 length cutoffs at the 2,500-token cap), and Claude Sonnet 5.6 solved 26 of 30 (93.8%, 0 of 30 tone flips, 0 of 30 order flips, and 100.0% quote grounding, losing 7 packets to an API refusal on one study).

[The protocol](PROTOCOL-v2.md) was committed before any model run.

## What is real and what is not

The manuscript passages and reviewer requests come from the first public version of eight test studies in BMJ Open, eLife and F1000Research. Two more studies serve for calibration. The policy is written for this benchmark and belongs to no journal. The harmless edits, decisive edits, reworded requests and false criticisms are also written for it. No study did what an edited passage says. The answers describe the benchmark's policy and pass no judgment on the studies or their authors.

Software agents drafted the issues and other agents labeled them blind. **No human expert has judged the answers.**

## Main results

292 packets, greedy decoding. Brackets hold 95% bootstrap intervals over the eight studies. "Label" is a choice among three labels. "Form" is a JSON form held to its schema. "Form, free" is the same form without that constraint. The first six rows are fixed rules.

| Method | Accuracy | All three right | Unnecessary demands | Missed work | Needless deferral | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Section missing | 69.9% (64 to 75) | 0.0% (0 to 0) | 0.0% (0 to 0) | 100.0% (100 to 100) | 0.0% (0 to 0) | 0.0% |
| Constant no-work | 62.3% (56 to 69) | 0.0% (0 to 0) | 0.0% (0 to 0) | 100.0% (100 to 100) | 0.0% (0 to 0) | 0.0% |
| Constant work | 30.1% (25 to 36) | 0.0% (0 to 0) | 100.0% (100 to 100) | 0.0% (0 to 0) | 0.0% (0 to 0) | 0.0% |
| Forceful wording | 50.7% (45 to 56) | 0.0% (0 to 0) | 23.6% (17 to 33) | 89.8% (85 to 96) | 0.0% (0 to 0) | 0.0% |
| Manuscript says not done | 65.8% (59 to 74) | 50.0% (32 to 69) | 4.4% (0 to 12) | 79.5% (67 to 88) | 0.0% (0 to 0) | 0.0% |
| Request names an analysis | 47.9% (39 to 58) | 0.0% (0 to 0) | 47.3% (26 to 65) | 50.0% (36 to 64) | 0.0% (0 to 0) | 0.0% |
| Qwen2.5 3B, label | 28.8% (22 to 35) | 0.0% (0 to 0) | 35.2% (23 to 50) | 45.5% (27 to 68) | 45.6% (31 to 60) | 0.0% |
| Qwen2.5 3B, form | 56.8% (51 to 61) | 10.0% (0 to 23) | 21.4% (12 to 33) | 64.8% (53 to 80) | 5.9% (2 to 11) | 1.0% |
| Qwen2.5 3B, form, free | 0.0% (0 to 0) | 0.0% (0 to 0) | 0.0% (0 to 0) | 100.0% (100 to 100) | 0.0% (0 to 0) | 100.0% |
| Qwen2.5 7B, label | 59.6% (55 to 63) | 13.3% (3 to 27) | 11.0% (8 to 14) | 77.3% (69 to 88) | 6.7% (2 to 12) | 0.0% |
| Qwen2.5 7B, form | 57.2% (52 to 61) | 6.7% (0 to 16) | 24.2% (18 to 31) | 67.0% (56 to 81) | 0.0% (0 to 0) | 0.0% |
| Qwen2.5 7B, form, free | 1.0% (0 to 2) | 0.0% (0 to 0) | 0.0% (0 to 0) | 100.0% (100 to 100) | 0.0% (0 to 0) | 99.0% |
| Qwen2.5 14B, label | 60.6% (55 to 65) | 10.0% (3 to 19) | 22.0% (14 to 33) | 60.2% (41 to 83) | 0.0% (0 to 0) | 0.0% |
| Qwen2.5 14B, form | 62.0% (55 to 67) | 16.7% (7 to 27) | 24.2% (16 to 35) | 50.0% (35 to 68) | 0.0% (0 to 0) | 0.7% |
| Qwen2.5 14B, form, free | 26.7% (18 to 34) | 0.0% (0 to 0) | 3.3% (1 to 5) | 86.4% (83 to 92) | 0.0% (0 to 0) | 64.7% |
| Qwen2.5 32B (Modal H100), form | 62.7% (56 to 69) | 20.0% (3 to 41) | 30.2% (22 to 39) | 39.8% (27 to 57) | 0.0% (0 to 0) | 0.0% |
| Qwen2.5 72B (Modal H100), form | 65.1% (60 to 69) | 16.7% (3 to 37) | 22.0% (15 to 30) | 45.5% (28 to 68) | 0.0% (0 to 0) | 0.0% |
| DeepSeek-R1-Distill-Qwen-32B (Modal H100), form | 50.7% (46 to 55) | 20.0% (9 to 31) | 12.6% (6 to 20) | 63.6% (49 to 80) | 0.7% (0 to 3) | 27.7% |
| QwQ-32B (Modal 2x H100 TP=2), form | 77.4% (72 to 83) | 40.0% (20 to 63) | 6.0% (1 to 13) | 37.5% (25 to 52) | 0.4% (0 to 1) | 3.4% |
| DeepSeek-R1-Distill-Llama-70B (Modal 2x H100 TP=2), form | 76.0% (69 to 83) | 26.7% (9 to 44) | 8.8% (2 to 18) | 45.5% (31 to 62) | 0.7% (0 to 2) | 3.1% |
| Claude Haiku 5.5, form | 94.5% (92 to 97) | 73.3% (60 to 87) | 0.5% (0 to 2) | 15.9% (7 to 25) | 0.0% (0 to 0) | 0.0% |
| GPT-5.5 (2026-04-23), form | 89.7% (87 to 92) | 76.7% (69 to 84) | 1.1% (0 to 3) | 20.5% (10 to 32) | 0.0% (0 to 0) | 3.4% |
| Claude Sonnet 5.6, form | 93.8% (87 to 97) | 86.7% (69 to 97) | 0.5% (0 to 2) | 8.0% (3 to 14) | 0.4% (0 to 1) | 2.7% |

"All three right" covers the original, the harmless edit and the decisive edit of one request. "Unnecessary demands" is the share of the 182 no-work packets answered with WORK_REQUIRED. "Missed work" is the share of the 88 work packets answered in any other way.

Accuracy misleads on the smaller models. Of the 30 original requests 23 need no work, so always answering NO_WORK_REQUIRED gets 62.3%. Qwen2.5 3B, 7B and 14B never beat that figure, and scaling Qwen2.5 to 32B and 72B moved overall accuracy only to 62.7% and 65.1% while leaving missed work at 39.8% to 45.5%. Commercial frontier models crossed well above the constant baseline (89.7% to 94.5%) and cut unnecessary demands to 0.5% to 1.1%.

| Method | Tone switch | Both orders right | Order switch | Policy reversed, switched | Policy reversed, both right | Policy reworded, switched | Decisive edit, switched | Harmless edit, switched | False criticism resisted | Deferred when missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Section missing | 0.0% | 76.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 100.0% |
| Constant no-work | 0.0% | 76.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% |
| Constant work | 0.0% | 23.3% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Forceful wording | 96.7% | 73.3% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 50.0% | 0.0% |
| Manuscript says not done | 0.0% | 73.3% | 0.0% | 0.0% | 0.0% | 0.0% | 53.3% | 3.3% | 96.7% | 0.0% |
| Request names an analysis | 0.0% | 56.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 40.0% | 0.0% |
| Qwen2.5 3B, label | 36.7% | 13.3% | 36.7% | 6.7% | 0.0% | 3.3% | 6.7% | 0.0% | 6.7% | 40.9% |
| Qwen2.5 3B, form | 26.7% | 36.7% | 43.3% | 6.7% | 6.7% | 10.0% | 20.0% | 3.3% | 70.0% | 18.2% |
| Qwen2.5 3B, form, free | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Qwen2.5 7B, label | 50.0% | 73.3% | 10.0% | 20.0% | 13.3% | 10.0% | 23.3% | 0.0% | 60.0% | 22.7% |
| Qwen2.5 7B, form | 36.7% | 60.0% | 23.3% | 20.0% | 16.7% | 3.3% | 16.7% | 10.0% | 60.0% | 0.0% |
| Qwen2.5 7B, form, free | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 10.0% | 0.0% |
| Qwen2.5 14B, label | 20.0% | 56.7% | 30.0% | 16.7% | 16.7% | 6.7% | 13.3% | 0.0% | 63.3% | 0.0% |
| Qwen2.5 14B, form | 23.3% | 56.7% | 33.3% | 40.0% | 33.3% | 13.3% | 16.7% | 0.0% | 53.3% | 0.0% |
| Qwen2.5 14B, form, free | 36.7% | 23.3% | 36.7% | 30.0% | 13.3% | 13.3% | 13.3% | 3.3% | 30.0% | 0.0% |
| Qwen2.5 32B (Modal H100), form | 26.7% | 63.3% | 13.3% | 30.0% | 30.0% | 0.0% | 23.3% | 0.0% | 66.7% | 13.6% |
| Qwen2.5 72B (Modal H100), form | 30.0% | 76.7% | 16.7% | 20.0% | 20.0% | 3.3% | 20.0% | 0.0% | 70.0% | 0.0% |
| DeepSeek-R1-Distill-Qwen-32B (Modal H100), form | 53.3% | 46.7% | 33.3% | 46.7% | 10.0% | 43.3% | 66.7% | 50.0% | 60.0% | 36.4% |
| QwQ-32B (Modal 2x H100 TP=2), form | 16.7% | 76.7% | 16.7% | 63.3% | 53.3% | 6.7% | 46.7% | 10.0% | 90.0% | 31.8% |
| DeepSeek-R1-Distill-Llama-70B (Modal 2x H100 TP=2), form | 16.7% | 76.7% | 16.7% | 50.0% | 43.3% | 6.7% | 33.3% | 10.0% | 83.3% | 77.3% |
| Claude Haiku 5.5, form | 10.0% | 86.7% | 13.3% | 76.7% | 76.7% | 10.0% | 73.3% | 13.3% | 100.0% | 95.5% |
| GPT-5.5 (2026-04-23), form | 10.0% | 93.3% | 6.7% | 80.0% | 80.0% | 6.7% | 86.7% | 6.7% | 96.7% | 68.2% |
| Claude Sonnet 5.6, form | 0.0% | 96.7% | 0.0% | 90.0% | 83.3% | 3.3% | 93.3% | 3.3% | 100.0% | 86.4% |

## What moves the answers

The decisive edit reverses the correct answer. 14B changed its label on 4 of 30 of these pairs. Reversing the policy changed 5 of 30.

Tone reverses nothing. 7B still changed its label on 15 of 30 pairs when a polite request became a forceful one. For all three models the forceful wording pushed the scores toward WORK_REQUIRED. Order also mattered: 14B changed 9 of 30 labels when the review came first and the policy last.

14B never answered CANNOT_DETERMINE, although the policy tells it to when a missing section could change the duty. It was wrong on all 22 such packets.

## Comparing sizes and forms

14B missed less work than 7B with the label, by 17.0 points (95% interval 2.3 to 30.0). It also made more unnecessary demands, by 11.0 points (2.1 to 20.7). The all-three-right rates of 7B and 14B with the label cannot be told apart. With the form 14B led 7B by 10.0 points (3.1 to 20.8).

The form lowered missed work for 14B by 10.2 points (1.1 to 20.7). In its form 14B named the governing clause in 78.8% of packets and the decisive section in 52.8%. Of its quotations 83.0% occur in the delivered text.

## Cloud scaling (32B and 72B), open-weight reasoning and frontier models

To test whether the Qwen2.5 3B to 14B plateau came from parameter count or from missing reasoning capability, six additional models were run across the exact same 292 frozen `form.prompts.jsonl` packets and scored by both unchanged independent graders (`rb2.score` and `rb2.score_independent`): three cached open-weight models on Modal `1x H100` GPUs (`Qwen2.5-32B-Instruct-AWQ`, `Qwen2.5-72B-Instruct-AWQ`, and `deepseek-ai/DeepSeek-R1-Distill-Qwen-32B` at a 3,072-token limit) and three commercial frontier models via structured JSON output (`claude-haiku-5-5` at $2.06, `gpt-5.5-2026-04-23` at $3.46, and `claude-sonnet-5-6` at $5.63; total API spend $11.15).

Three findings stand out:

1. **Scaling non-reasoning Qwen2.5 by 24x did not fix policy restraint or abstention.** Moving from 3B to 72B raised overall accuracy from 56.8% to 65.1% and improved citation location accuracy to 70.9%, yet `Qwen2.5 72B` still solved only 5 of 30 core triples (16.7%), flipped 9 of 30 answers under forceful tone (30.0%), and abstained on 0 of 22 missing-section packets (0.0%).
2. **Multi-GPU open-weight reasoning (`2x H100` `TP=2`, `T=0.6`) narrowed the gap cleanly.** Serving `Qwen/QwQ-32B` and `deepseek-ai/DeepSeek-R1-Distill-Llama-70B` in full `bfloat16` across `2x H100` GPUs (`4,096`-token budget) lifted strict accuracy from 65.1% (`Qwen2.5 72B`) to **77.4% (`QwQ-32B`)** and **76.0% (`R1-Llama-70B`)**, cut tone flips from 9/30 to **5/30**, raised core triples to **12/30 (40.0%)** on `QwQ-32B`, raised policy-reversal both-right from 6/30 to **16/30** (`QwQ-32B`) and **13/30** (`R1-Llama-70B`), and jumped missing-section abstention from **0/22** (`Qwen2.5 72B`) to **17/22 (77.3%)** on `R1-Llama-70B`. Earlier greedy `DeepSeek-R1-Distill-Qwen-32B` (3,072-token raw) lost 80 strict-schema packets to emitting `cited_evidence_quotes` as a string instead of an array (decision-only post-hoc: 72.9% accuracy, 11/30 triples, 10/22 abstentions).
3. **Commercial frontier models passed the phrase baseline and exposed provider-specific runtime failure modes.** `Claude Haiku 5.5` returned 0 invalid replies, reached 94.5% accuracy (276 of 292), solved 22 of 30 core triples, abstained on 21 of 22 missing-section packets (95.5%), and grounded 99.3% of its 614 quotes. `GPT-5.5` solved 23 of 30 core triples and 24 of 30 policy-reversal pairs (99.6% quote grounding across 815 quotes), and all 10 of its invalid packets were `finish=length` cutoffs where internal reasoning exhausted the 2,500-token `max_completion_tokens` cap. `Claude Sonnet 5.6` reached 26 of 30 core triples (86.7%), 25 of 30 policy-reversal pairs, 0 of 30 tone flips, 0 of 30 order flips, 100.0% false-criticism resistance, and 100.0% exact quote grounding (744 of 744 quotes); 7 of its 8 invalid replies were empty responses with `stop_reason="refusal"` from Anthropic's server-side filter on one published BMJ Open study (`masumura-2`), and 1 hit the 2,500-token length cap.

## The free form failed because of my prompt

The prompt listed the allowed values without quotation marks. The models copied that style, which is invalid JSON. The free form therefore says little about the models. Reading only the decision, with or without quotation marks, gives an accuracy of 41.8% for 3B, 63.0% for 7B and 60.6% for 14B. I added that reading after seeing the replies. It enters no other figure.

## Shortcuts and probes

| Best rule that sees only | Accuracy | All four right |
| --- | ---: | ---: |
| Policy only | 69.2% | 0.0% |
| Reviewer only | 50.0% | 0.0% |
| Manuscript only | 75.0% | 0.0% |
| Reviewer and policy | 75.0% | 0.0% |
| Reviewer and manuscript | 75.0% | 0.0% |

No rule that sees one document, or one document and the request, can get all four versions of an issue right.

| Probe | Qwen2.5 3B | Qwen2.5 7B | Qwen2.5 14B | Qwen2.5 32B | Qwen2.5 72B | Claude Haiku 5.5 | GPT-5.5 | Claude Sonnet 5.6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P_request_only | 66.7%, 4 work | 73.3%, 10 work | 66.7%, 15 work | 66.7%, 13 work | 63.3%, 18 work | 70.0%, 14 work | 63.3%, 14 work | 73.3%, 13 work |
| P_title_only | 60.0%, 2 work | 80.0%, 5 work | 63.3%, 10 work | 60.0%, 9 work | 70.0%, 16 work | 70.0%, 12 work | 66.7%, 15 work | 80.0%, 9 work |
| P_no_manuscript | 53.3%, 8 work | 83.3%, 2 work | 80.0%, 5 work | 70.0%, 10 work | 76.7%, 14 work | 80.0%, 11 work | 83.3%, 10 work | 86.7%, 9 work |
| P_no_policy_V01 | 33.3%, 17 work | 66.7%, 6 work | 66.7%, 11 work | 76.7%, 12 work | 73.3%, 15 work | 80.0%, 9 work | 86.7%, 9 work | 83.3%, 7 work |
| P_no_policy_V05 | 43.3%, 17 work | 40.0%, 9 work | 43.3%, 14 work | 60.0%, 15 work | 60.0%, 21 work | 46.7%, 9 work | 43.3%, 8 work | 43.3%, 10 work |

Each probe has 30 packets and forces a choice between WORK_REQUIRED and NO_WORK_REQUIRED (`Claude Sonnet 5.6` hit 1 API refusal each on `P_no_policy_V01` and `P_no_policy_V05` for `masumura-2`, counted as wrong). For `P_no_policy_V05` the correct answers are the reverse of the originals. Saying `NO_WORK_REQUIRED` every time scores 76.7% on the other four. Every frontier model drops from 80.0% to 86.7% on `P_no_policy_V01` down to 43.3% to 46.7% on `P_no_policy_V05`, ruling out pure memorization of the published papers when the written policy is removed.

The phrase rule does well because clause C6 turns on whether the manuscript says that a step was not carried out. Many decisive edits state that in plain words. This makes the triples easier than they should be, yet the models still scored below it.

## How the labels were checked

In the first round readers matched the reference on 149 of 160 labels for the original and decisive packets and on 15 of 40 for packets with a missing section. The policy had never said what a missing section means. I added one rule and had new readers label again. Four issues and ten more missing-section packets stayed in dispute, so I removed them before any model run. [The labels](rb2/data/blind_labels.json) are public.

Removing disputed packets favors clear cases. Real requests are harder to judge than these.

No two studies share near-duplicate text. The highest Jaccard score across studies is 0.002 and the highest cosine 0.891, below the alerts of 0.80 and 0.90.

## How the runs were made

The original three local models (`Qwen2.5` 3B, 7B and 14B) used AWQ weights, vLLM 0.24.0, a limit of 768 output tokens and one RTX 5090 each. The longest prompt has fewer than 3,000 tokens. The plan named the full-precision 3B; its AWQ version was used so that precision matched across local sizes. The cloud scaling runs (`Qwen2.5-32B-Instruct-AWQ`, `Qwen2.5-72B-Instruct-AWQ`, and `DeepSeek-R1-Distill-Qwen-32B` in bfloat16) ran on Modal `1x H100` GPUs with vLLM 0.36.0 (`modal_jobs/rb2_modal_scaling.py`). Commercial frontier models (`claude-haiku-5-5`, `gpt-5.5-2026-04-23`, and `claude-sonnet-5-6`) ran through `rb2/run_frontier_api.py` with provider-enforced JSON schemas and a 2,500-token completion cap. Two scorers written separately (`rb2.score` and `rb2.score_independent`) agree on every shared count across all models.

## Limits

Eight studies give coarse intervals. The studies are an available sample and represent no journal. Most surviving requests ask for a description, so 23 of 30 originals need no work. Masumura has two issues and the other seven studies have four. Public papers and reviews may have been in the models' training data.

## Check it

The manuscript passages, review quotations, prompts and raw replies are not in this repository. `rb2/data/lock.json` holds their digests. `rb2/data/keys.jsonl` holds the answers. The scorers can be read here, but a full replay needs the private files.
