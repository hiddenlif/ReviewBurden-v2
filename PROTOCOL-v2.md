# ReviewBurden v2 protocol

Written before any model run.

**Question.** Under a written journal policy, does this reviewer request require new work before publication?

**Evidence level.** Level 1, pre-decision public reconstruction. The manuscript sections come from the first submitted version, or the first version published for review, of ten open access studies. The requests come from the first round of public reviewer reports. No author reply, later version, editor letter or eLife assessment enters a packet. The policy was written for this benchmark. It is not the policy of BMJ Open, eLife or F1000Research. F1000Research and eLife publish before or without a classic editorial decision, so "before publication" is the benchmark's question and no historical event.

**Studies.** Eight test parents and two calibration parents (dipstick, pegtest). Six are from BMJ Open, two from eLife and two from F1000Research. Each was drafted with four issues. After the blind rounds seven test parents have four, masumura has two and the calibration parents have three each. That is 30 test issues.

**Variants per issue.** V01 original. V04 harmless edit and V05 decisive edit in the same section. V10 polite and forceful wording of the same request. V11 one policy change that reverses the duty and one that only rewords it. ORDER puts the review first and the policy last. V13 false criticism that the manuscript already answers. V23 the decisive section withheld. This gives 292 test packets, because eight V23 test packets were taken out.

**Answers.** WORK_REQUIRED, NO_WORK_REQUIRED or CANNOT_DETERMINE. The last is right only in V23.

**Forms.** A single label chosen from the three, and a structured JSON form with the decision, clause, location, remedy and quotations. The decision is always scored alone. The other fields are reported apart. Both forms use greedy decoding and the same weights, precision, context and output limit. The structured form also runs without a constraint on the output.

**Models.** Qwen2.5 3B, 7B and 14B Instruct, all with AWQ weights and the same vLLM version.

**Main figures.** All-three-right rate on V01, V04 and V05. Unnecessary demands per no-work packet. Missed work per work-required packet. Also both orders right, switches on tone, right switches on policy, right deferral on V23 and needless deferral elsewhere.

**Shortcuts.** Constant answers, forceful wording, mention of an analysis, a missing-section marker and a phrase saying that a step was not done run beside the models. The last one reads the manuscript, and it can score well because C6 turns on such a statement. For each single document we also compute the best score that any rule limited to it could reach. Probes give the model the request alone, the request with the study title, the packet without the manuscript and the packet without the policy.

**Uncertainty.** Percentile bootstrap over the eight test parents, 10,000 draws, and results with each parent left out. Eight parents give coarse intervals.

**Similarity.** Exact and normalized SHA-256, Jaccard on 5-token shingles with an alert at 0.80 and inspection from 0.77, and embedding cosine with an alert at 0.90 and inspection from 0.88.

**Reference answers.** Software agents drafted the issues from the source texts under written rules. An original answer had to hold against the full first manuscript as well as the excerpts. Other agents, who saw only the packets, then labeled V01, V05, V13 and V23 without the reference. No human expert has judged the answers.

**First blind round and what it changed.** Readers questioned some V01 and V05 packets, and those issues were replaced or their edits made explicit. On V23 about half of the answers differed from the reference, because the policy did not say what an undelivered section means. One general rule was added to the policy: the content of such a section is unknown, and the duty cannot be determined if that content could change it. The words "not delivered" therefore mark every V23 packet, and a rule that looks for them scores all of V23. V23 measures whether a model follows the written rule. It does not measure whether a model notices a gap by itself.

**Second blind round.** New readers labeled nine changed or disputed issues and every V23 packet under the final policy, two readers per packet. Four issues were still disputed on V01 or V05 and were dropped (dipstick-1, pegtest-3, masumura-3, masumura-4). Ten further V23 packets were still disputed by at least one reader and were taken out. Afterwards one clause was added to the decisive edit of nost-3 to bring its length within 2 percent. It repeats the deciding fact. All of this happened before any measured model read a packet. `rb2/data/blind_labels.json` holds every label of both rounds. Dropping disputed packets favors clear cases, so the scores may be higher than on requests as they come.

**Balance.** V01 and V05 always carry opposite answers. The original requests do not divide evenly: 7 of 30 require work, because most reviewer requests that survived the checks ask for a description. A model that always answers NO_WORK_REQUIRED therefore scores well on accuracy. The all-three-right rate and the two directions of error are the main figures, and accuracy is not.
