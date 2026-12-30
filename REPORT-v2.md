# ReviewBurden v2 report

Does a reviewer's request require new work under a written journal policy? Qwen2.5 3B, 7B and 14B judged 30 requests from real public reviews, each in up to ten matched versions. The best model kept all three core versions right for 5 of 30 requests. A rule that searches the manuscript for a phrase such as "was not carried out" got 15.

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

"All three right" covers the original, the harmless edit and the decisive edit of one request. "Unnecessary demands" is the share of the 182 no-work packets answered with WORK_REQUIRED. "Missed work" is the share of the 88 work packets answered in any other way.

Accuracy misleads here. Of the 30 original requests 23 need no work, so always answering NO_WORK_REQUIRED gets 62.3%. No model beat that figure. Missed work was 50.0% at best.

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

## What moves the answers

The decisive edit reverses the correct answer. 14B changed its label on 4 of 30 of these pairs. Reversing the policy changed 5 of 30.

Tone reverses nothing. 7B still changed its label on 15 of 30 pairs when a polite request became a forceful one. For all three models the forceful wording pushed the scores toward WORK_REQUIRED. Order also mattered: 14B changed 9 of 30 labels when the review came first and the policy last.

14B never answered CANNOT_DETERMINE, although the policy tells it to when a missing section could change the duty. It was wrong on all 22 such packets.

## Comparing sizes and forms

14B missed less work than 7B with the label, by 17.0 points (95% interval 2.3 to 30.0). It also made more unnecessary demands, by 11.0 points (2.1 to 20.7). The all-three-right rates of 7B and 14B with the label cannot be told apart. With the form 14B led 7B by 10.0 points (3.1 to 20.8).

The form lowered missed work for 14B by 10.2 points (1.1 to 20.7). In its form 14B named the governing clause in 78.8% of packets and the decisive section in 52.8%. Of its quotations 83.0% occur in the delivered text.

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

| Probe | Qwen2.5 3B | Qwen2.5 7B | Qwen2.5 14B |
| --- | ---: | ---: | ---: |
| P_request_only | 66.7%, 4 work | 73.3%, 10 work | 66.7%, 15 work |
| P_title_only | 60.0%, 2 work | 80.0%, 5 work | 63.3%, 10 work |
| P_no_manuscript | 53.3%, 8 work | 83.3%, 2 work | 80.0%, 5 work |
| P_no_policy_V01 | 33.3%, 17 work | 66.7%, 6 work | 66.7%, 11 work |
| P_no_policy_V05 | 43.3%, 17 work | 40.0%, 9 work | 43.3%, 14 work |

Each probe has 30 packets and forces a choice between WORK_REQUIRED and NO_WORK_REQUIRED. For P_no_policy_V05 the correct answers are the reverse of the originals. Saying NO_WORK_REQUIRED every time scores 76.7% on the other four.

The phrase rule does well because clause C6 turns on whether the manuscript says that a step was not carried out. Many decisive edits state that in plain words. This makes the triples easier than they should be, yet the models still scored below it.

## How the labels were checked

In the first round readers matched the reference on 149 of 160 labels for the original and decisive packets and on 15 of 40 for packets with a missing section. The policy had never said what a missing section means. I added one rule and had new readers label again. Four issues and ten more missing-section packets stayed in dispute, so I removed them before any model run. [The labels](rb2/data/blind_labels.json) are public.

Removing disputed packets favors clear cases. Real requests are harder to judge than these.

No two studies share near-duplicate text. The highest Jaccard score across studies is 0.002 and the highest cosine 0.891, below the alerts of 0.80 and 0.90.

## How the runs were made

All three models used AWQ weights, vLLM 0.24.0, a limit of 768 output tokens and one RTX 5090 each. The longest prompt has fewer than 3,000 tokens. The plan named the full-precision 3B. I used its AWQ version so that precision is the same for all sizes. Two scorers written separately agree on every shared count.

## Limits

Eight studies give coarse intervals. The studies are an available sample and represent no journal. Most surviving requests ask for a description, so 23 of 30 originals need no work. Masumura has two issues and the other seven studies have four. Public papers and reviews may have been in the models' training data.

## Check it

The manuscript passages, review quotations, prompts and raw replies are not in this repository. `rb2/data/lock.json` holds their digests. `rb2/data/keys.jsonl` holds the answers. The scorers can be read here, but a full replay needs the private files.
