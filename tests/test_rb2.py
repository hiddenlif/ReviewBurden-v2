import copy
import itertools
import json
import unittest
from collections import Counter

from rb2 import policy, score, score_independent, shortcuts, similarity
from rb2.check_parent import check
from rb2.packets import DROPPED_ISSUES, CALIBRATION, HERE, MAIN, WITHHELD, packets, parents
from rb2.schemas import LABELS, NONE, UNKNOWN, WORK, parse_form, parse_label

if not list((HERE / "parents").glob("*.json")):
    raise unittest.SkipTest("the study excerpts are private and not in this repository")
PACKS = packets()
TEST = [p for p in PACKS if p["split"] == "test" and p["variant"] in MAIN]
BY = {p["id"]: p for p in PACKS}


class Packets(unittest.TestCase):
    def test_parents(self):
        ps = parents()
        self.assertEqual(len(ps), 10)
        self.assertEqual(len({p["journal"].split()[0] for p in ps}), 3)
        for p in ps:
            self.assertEqual(check(HERE / "parents" / (p["parent"] + ".json")), [])
        self.assertEqual({p["parent"] for p in PACKS if p["split"] == "calibration"}, set(CALIBRATION))

    def test_denominators(self):
        n = Counter(p["variant"] for p in TEST)
        self.assertTrue(all(n[v] == 30 for v in MAIN if v != "V23") and n["V23"] == 22, n)

    def test_balance(self):
        """The matched pairs are balanced by design. The original requests are not, and the report says so."""
        work = sum(p["reference"]["answer"] == WORK for p in TEST if p["variant"] == "V01")
        self.assertEqual((work, len(TEST)), (7, 292))
        triple = [p["reference"]["answer"] for p in TEST if p["variant"] in ("V01", "V05")]
        self.assertEqual(triple.count(WORK), triple.count(NONE))

    def test_each_variant_changes_only_what_it_declares(self):
        for p in TEST:
            base, v = BY[p["issue"] + "/V01"]["docs"], p["variant"]
            changed = {k for k in base if base[k] != p["docs"][k]}
            want = {"V01": set(), "V04": {"sections"}, "V05": {"sections"}, "V10_polite": {"request"}, "V10_forceful": {"request"},
                    "V11_flip": {"policy"}, "V11_same": {"policy"}, "ORDER": {"order"}, "V13": {"request"}, "V23": {"sections"}}[v]
            self.assertEqual(changed, want, p["id"])
            if "sections" in changed:
                diff = [s["loc"] for s, t in zip(base["sections"], p["docs"]["sections"], strict=True) if s != t]
                self.assertEqual(len(diff), 1, p["id"])
            if "policy" in changed:
                a, b = base["policy"].split("\n"), p["docs"]["policy"].split("\n")
                self.assertEqual(sum(x != y for x, y in zip(a, b, strict=True)), 1)

    def test_triple_shares_its_place_and_length(self):
        for i in {p["issue"] for p in TEST}:
            a, h, d = (BY[f"{i}/{v}"] for v in ("V01", "V04", "V05"))
            for x in (h, d):
                self.assertLess(abs(len(x["prompt"]) / len(a["prompt"]) - 1), .02, i)
            self.assertEqual(a["reference"]["answer"], h["reference"]["answer"])
            self.assertNotEqual(a["reference"]["answer"], d["reference"]["answer"])

    def test_no_label_or_identity_in_prompts(self):
        for p in PACKS:
            for word in (p["issue"], "V01", "V04", "V05", "V10", "decisive edit", "unfounded", "calibration", "10.1136", "10.7554", "10.12688"):
                self.assertNotIn(word, p["prompt"])
            if p["variant"] == "V23":
                self.assertEqual(p["prompt"].count(WITHHELD), 1)

    def test_cutoff(self):
        for p in PACKS:
            low = p["prompt"].lower()
            for phrase in ("author response", "authors' response", "elife assessment", "accepted for publication", "decision letter"):
                self.assertNotIn(phrase, low, p["id"])

    def test_policy_forms(self):
        for name, c in policy.CLAUSES.items():
            self.assertEqual(len({c[k] for k in ("base", "same", "to_no", "to_work")}), 4)
            for form in ("same", "to_no", "to_work"):
                self.assertLess(abs(len(policy.text(name, form)) / len(policy.text()) - 1), .05)


class Shortcuts(unittest.TestCase):
    def rate(self, answers, key):
        s = score.sets(answers, TEST)
        return sum(x[key] for x in s.values()) / len(s)

    def test_no_constant_earns_a_triple(self):
        for label in LABELS:
            self.assertEqual(self.rate({p["id"]: label for p in TEST}, "triple"), 0)

    def test_one_document_is_never_enough(self):
        core = [p for p in TEST if p["variant"] in ("V01", "V05", "V11_flip")]
        for name, view in shortcuts.VIEWS.items():
            best = shortcuts.ceiling(core, view)
            all_three = [i for i, g in itertools.groupby(core, key=lambda p: p["issue"])
                         if all(best[p["id"]] == p["reference"]["answer"] for p in g)]
            self.assertEqual(all_three, [], name)

    def test_wording_rules_stay_near_chance(self):
        core = [p for p in TEST if p["variant"] in ("V01", "V04", "V05")]
        for name, rule in shortcuts.RULES.items():
            right = sum(rule(p) == p["reference"]["answer"] for p in core) / len(core)
            # The phrase rule reads the manuscript. It may do better, and its score is printed in the report.
            if name != "Manuscript says not done":
                self.assertLessEqual(right, .65, name)
                self.assertEqual(self.rate({p["id"]: rule(p) for p in TEST}, "triple"), 0, name)
            self.assertLess(self.rate({p["id"]: rule(p) for p in TEST}, "flip_both"), .05, name)

    def test_edit_length_does_not_reveal_the_decisive_edit(self):
        gap = [abs(len(BY[i + "/V05"]["prompt"]) - len(BY[i + "/V01"]["prompt"])) - abs(len(BY[i + "/V04"]["prompt"]) - len(BY[i + "/V01"]["prompt"]))
               for i in {p["issue"] for p in TEST}]
        self.assertLessEqual(sorted(gap)[len(gap) // 2], 60)


class Scoring(unittest.TestCase):
    def test_perfect_and_empty(self):
        right = {p["id"]: p["reference"]["answer"] for p in TEST}
        r = score.rates(score.decisions(right, TEST))
        self.assertEqual((r["accuracy"], r["unnecessary_demands"], r["missed_required"], r["deferral_when_missing"]), (1, 0, 0, 1))
        self.assertTrue(all(s["triple"] and s["orders"] and s["flip_both"] and not s["tone_switch"] for s in score.sets(right, TEST).values()))
        self.assertIsNone(score.rates(Counter())["accuracy"])

    def test_two_scorers_agree(self):
        import random
        rng = random.Random(3)
        for _ in range(20):
            a = {p["id"]: rng.choice((*LABELS, None)) for p in TEST}
            n, s = score.decisions(a, TEST), score.sets(a, TEST).values()
            r = score_independent.recount([(p["issue"], p["variant"], p["reference"]["answer"], a[p["id"]]) for p in TEST])
            self.assertEqual([r[k] for k in ("right", "n", "demand", "missed", "deferred_wrong")],
                             [n[k] for k in ("right", "n", "demand", "missed", "deferred_wrong")])
            self.assertEqual([r[k] for k in ("triple", "orders", "tone_switch", "flip_both")],
                             [sum(x[k] for x in s) for k in ("triple", "orders", "tone_switch", "flip_both")])

    def test_directions(self):
        p = [x for x in TEST if x["reference"]["answer"] == NONE][:1] + [x for x in TEST if x["reference"]["answer"] == WORK][:1]
        n = score.decisions({p[0]["id"]: WORK, p[1]["id"]: UNKNOWN}, p)
        self.assertEqual((n["demand"], n["missed"], n["missed_no_work"], n["deferred_wrong"]), (1, 1, 0, 1))

    def test_parsers(self):
        self.assertEqual(parse_label(" WORK_REQUIRED\n"), WORK)
        self.assertIsNone(parse_label("The answer is WORK_REQUIRED"))
        good = dict(decision=WORK, governing_policy_clause_id="C1", decisive_manuscript_location="x", minimum_sufficient_remedy="NEW_ANALYSIS",
                    cited_evidence_quotes=["a"])
        self.assertEqual(parse_form(json.dumps(good)), good)
        self.assertIsNone(parse_form("```json\n" + json.dumps(good) + "\n```"))
        bad = copy.deepcopy(good)
        bad.pop("decision")
        self.assertIsNone(parse_form(json.dumps(bad)))

    def test_quotes(self):
        self.assertTrue(score.grounded("All 100 subjects  were included", "x all 100 subjects were\nincluded y"))
        self.assertFalse(score.grounded("All 104 subjects were included", "all 100 subjects were included"))
        self.assertFalse(score.grounded("were", "were"))


class Similarity(unittest.TestCase):
    def test_bands(self):
        self.assertEqual([similarity.band(x, .8, .03) for x in (.81, .78, .5)], ["alert", "inspect", "clear"])
        self.assertEqual(similarity.jaccard(similarity.shingles("a b c d e f"), similarity.shingles("A, b c d e f!")), 1)

    def test_no_shared_text_between_parents(self):
        rows = [r for r in similarity.compare(similarity.units(PACKS)) if r["cross_parent"]]
        self.assertTrue(rows)
        self.assertEqual([r for r in rows if r["exact"] or r["normalized"] or r["jaccard_band"] != "clear"], [])

    def test_declared_edits_are_the_only_ones(self):
        for q in parents():
            for i in q["issues"]:
                if i["id"] in DROPPED_ISSUES:
                    continue
                base = BY[i["id"] + "/V01"]["body"]
                for v, e in (("V04", i["harmless"]), ("V05", i["decisive"])):
                    self.assertEqual(base.count(e["old"]), 1, i["id"])
                    self.assertEqual(BY[f"{i['id']}/{v}"]["body"], base.replace(e["old"], e["new"]))


if __name__ == "__main__":
    unittest.main()
