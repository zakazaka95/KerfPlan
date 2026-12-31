import copy
import itertools
import json
import unittest
from local_demo import A, B, C, CONTRACT, UserError, args_for, example, load, replay, ROOT


class KerfPlanTests(unittest.TestCase):
    def setUp(self):
        self.ex = copy.deepcopy(example)
        self.c, self.msg, self.ai, self.m = load(self.ex["contract"], "items")
        self.ai.first = self.ex["labels"]
        self.data = self.ex["inputs"]

    def state(self):
        return getattr(self.c, self.ex["view"])(0)

    def step(self, n):
        step = self.ex["steps"][n]
        self.msg.sender_address = {"owner": A, "peer": B, "guest": C}[step["actor"]]
        return getattr(self.c, step["method"])(*args_for(step, self.state() if n else {}, self.ex))

    def test_maximum_piece_ticket_set(self):
        job = self.data["job"]
        job.update(width=10000, height=10000, gap=100)
        job["pieces"] = [dict(width=1700, height=10000, instruction='"' * 299 + str(i)) for i in range(5)]
        self.ai.first = {"P" + str(i): "FIXED" for i in range(5)}
        self.step(0)
        report = self.step(1)
        self.assertEqual(report["layout"]["width"], 8900)
        self.assertEqual(json.loads(self.ai.prompts[0].split("\nROWS=")[1])["P4"], job["pieces"][-1]["instruction"])

    def test_reproducible_walkthrough(self):
        proof = replay()
        saved = json.loads((ROOT / "evidence/local-demo.json").read_text("utf-8"))
        self.assertEqual(self.m.encode(proof), self.m.encode(saved))

    def test_malformed_and_missing_ballots_never_commit(self):
        for n in range(1):
            self.step(n)
        before = self.state()
        for value in ({}, dict(self.ex["labels"], extra="OTHER"), [], "{}", '{"a":2,"a":3}',
                      {k: False for k in self.ex["labels"]}, {k: "invented" for k in self.ex["labels"]}):
            self.ai.first = value
            with self.assertRaises(UserError):
                self.step(1)
            self.assertEqual(self.state(), before)

    def test_validator_rebuilds_labels_and_commitment(self):
        for n in range(1):
            self.step(n)
        before = self.state()
        self.ai.second = dict(self.ai.first)
        self.ai.second["P0"] = "FREE"
        with self.assertRaises(AssertionError):
            self.step(1)
        self.ai.second = None
        for field in ("binding", "prompt_sha256", "prompt_bytes"):
            self.ai.mutate = lambda r: {**r, field: "altered"}
            with self.assertRaises(AssertionError):
                self.step(1)
        self.assertEqual(self.state(), before)

    def test_complete_prompt_or_reject_before_model_call(self):
        with self.assertRaises(UserError):
            self.m.ballot("x", "", {"r": "x" * 12288}, ["A"])
        self.assertEqual(self.ai.prompts, [])
        self.assertRaises(UserError, self.m.text, "é" * 6, 10)
        self.assertRaises(UserError, self.m.decode, '{"x":{"a":1,"a":2}}')

    def test_gap_turn_and_pinned_layout(self):
        self.step(0)
        self.step(1)
        self.assertNotIn('"width"', self.ai.prompts[0])
        self.assertNotIn("Birch09", self.ai.prompts[0])
        pin = self.state()["plan_hash"]
        self.assertRaises(UserError, self.c.commit_sheet, 0, pin)
        self.msg.sender_address = A
        self.assertRaises(UserError, self.c.commit_sheet, 0, "changed")
        self.step(2)
        p, q = self.c.layout(0, pin)["pieces"]
        self.assertEqual(p["x"] + p["width"] + 2, q["x"])
        self.assertEqual(q["x"] + q["width"], 100)
        self.assertRaises(UserError, self.step, 2)
        self.assertRaises(UserError, self.step, 0)

    def test_uncertain_rotation_never_released(self):
        self.ai.first["P1"] = "UNCLEAR"
        self.step(0)
        report = self.step(1)
        self.assertEqual(report["decision"], "REVIEW")
        self.assertEqual(report["layout"]["unconfirmed_turns"], [1])
        self.assertRaises(UserError, self.step, 2)
        self.assertRaises(UserError, self.c.layout, 0, self.state()["plan_hash"])

    def test_one_millimetre_short(self):
        self.data["job"]["width"] = 99
        self.step(0)
        self.assertEqual(self.step(1)["decision"], "NO_FIT")
        self.assertRaises(UserError, self.step, 2)

    def test_two_plans_cannot_debit_the_same_sheet(self):
        self.step(0)
        self.step(0)
        self.step(1)
        self.c.inspect(1, self.c.get_job(1)["job_hash"])
        self.assertNotEqual(self.c.get_job(1)["plan_hash"], self.state()["plan_hash"])
        self.step(2)
        self.assertRaises(UserError, self.c.commit_sheet, 1, self.c.get_job(1)["plan_hash"])

    def test_too_many_pieces_and_noninteger_dimensions(self):
        self.data["job"]["pieces"] *= 3
        self.assertRaises(UserError, self.step, 0)
        self.data["job"]["pieces"] = self.data["job"]["pieces"][:2]
        self.data["job"]["height"] = True
        self.assertRaises(UserError, self.step, 0)
        self.assertEqual(self.c.count, 0)

    def test_both_dimensions_and_distances_in_a_five_piece_plan(self):
        job = dict(width=100, height=100, gap=2,
                   pieces=[dict(width=w, height=h) for w, h in [(31, 30), (40, 40), (25, 29), (20, 16), (10, 33)]])
        labels = {"P" + str(i): "FREE" for i in range(5)}
        layout = self.m.solve(job, labels, False)
        for a, b in itertools.combinations(layout["pieces"], 2):
            self.assertTrue(a["x"] + a["width"] + 2 <= b["x"] or b["x"] + b["width"] + 2 <= a["x"]
                            or a["y"] + a["height"] + 2 <= b["y"] or b["y"] + b["height"] + 2 <= a["y"])
        for piece in layout["pieces"]:
            self.assertLessEqual(piece["x"] + piece["width"], layout["width"])
            self.assertLessEqual(piece["y"] + piece["height"], layout["height"])

    def test_three_piece_oracle_all_permutations_rotations_and_cuts(self):
        def join(a, b, d):
            return ((a[0]+1+b[0], max(a[1], b[1])) if d == 0 else
                    (max(a[0], b[0]), a[1]+1+b[1]))
        raw = [(2, 4), (1, 3), (2, 2)]
        job = dict(gap=1, pieces=[dict(width=w, height=h) for w, h in raw])
        for can_turn in itertools.product([False, True], repeat=3):
            labels = {"P" + str(i): "FREE" if v else "FIXED" for i, v in enumerate(can_turn)}
            all_sizes = set()
            for turns in itertools.product(*[[0, 1] if v else [0] for v in can_turn]):
                sizes = [p[::-1] if t else p for p, t in zip(raw, turns)]
                for a, b, c in itertools.permutations(sizes):
                    for d, e in itertools.product([0, 1], repeat=2):
                        all_sizes.add(join(join(a, b, d), c, e))
            for w, h in itertools.product(range(2, 10), repeat=2):
                best = min(((x*y, x, y) for x, y in all_sizes if x <= w and y <= h), default=None)
                plan = self.m.solve(dict(job, width=w, height=h), labels, False)
                self.assertEqual(None if plan is None else (plan["width"]*plan["height"],
                                                            plan["width"], plan["height"]), best)


if __name__ == "__main__":
    unittest.main()
