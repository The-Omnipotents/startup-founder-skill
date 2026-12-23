import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import economics  # noqa: E402
import quote  # noqa: E402

TOOL = os.path.join(ROOT, "scripts", "company.py")


class Gates(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name

    def run_tool(self, *args):
        r = subprocess.run([sys.executable, TOOL, "--root", self.d] + list(args),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        return r.returncode, r.stdout

    def ok(self, *args):
        code, out = self.run_tool(*args)
        self.assertEqual(code, 0, out)
        return out

    def no(self, words, *args):
        code, out = self.run_tool(*args)
        self.assertNotEqual(code, 0, out)
        self.assertIn(words, out)

    def write(self, name, body):
        with open(os.path.join(self.d, name), "w") as f:
            f.write(body if isinstance(body, str) else json.dumps(body))

    def defined(self, mode="auto", track="small", stakes="normal"):
        self.ok("init", "--name", "Demo", "--track", track, "--mode", mode)
        self.write("company/brief.md", "# Demo")
        self.write("company/domain.md", "# Domain\n- Stakes: %s\n" % stakes)
        self.write("company/requirements.md", "### R1: Add\n- Accept: 1+1 prints 2\n- Blocking: none\n")

    def planned(self, **task):
        t = dict(id="T1", title="Add", covers=["R1"], depends=[], status="todo", done_when="test passes")
        t.update(task)
        self.write("company/plan.md", "# Plan")
        self.write("company/backlog.json", {"tasks": [t]})

    def test_full_path(self):
        self.defined()
        self.no("not approved", "check", "plan")
        self.ok("approve", "define", "--by", "auto", "--note", "complete")
        self.planned()
        self.ok("approve", "plan", "--by", "auto", "--note", "complete")
        self.assertIn("T1", self.ok("ready"))
        self.no("needs --evidence", "task", "T1", "done")
        self.write("app.py", "print(2)")
        self.ok("task", "T1", "done", "--evidence", "ran app.py, printed 2")
        self.ok("check", "build")
        fp = self.ok("fingerprint").strip()
        self.write("company/verification.json", {
            "fingerprint": fp, "requirements": {"R1": {"result": "pass", "evidence": "printed 2"}}, "findings": []})
        self.write("company/release.md", "# Release")
        self.ok("check", "release")
        self.no("always needs the owner", "approve", "release", "--by", "auto", "--note", "x")
        self.ok("approve", "release", "--by", "owner", "--note", "ship it")
        self.assertIn("All stages are complete", self.ok("status"))
        self.write("app.py", "print(3)")
        self.no("changed after verification.json", "check", "verify")
        self.no("not released yet", "cycle", "--name", "Subtract")
        self.write("app.py", "print(2)")
        self.write("company/market.md", "kept")
        self.ok("cycle", "--name", "Subtract")
        here = os.listdir(os.path.join(self.d, "company"))
        self.assertIn("market.md", here)
        self.assertNotIn("plan.md", here)
        self.assertTrue(os.path.exists(os.path.join(self.d, "company/archive/01-demo/plan.md")))
        self.assertIn("Cycle 2: Subtract", self.ok("status"))
        self.no("not approved", "check", "plan")

    def test_high_stakes_needs_domain_review(self):
        self.defined(stakes="high")
        self.ok("approve", "define", "--by", "auto", "--note", "x")
        self.planned(status="done", evidence="ran")
        self.ok("approve", "plan", "--by", "auto", "--note", "x")
        fp = self.ok("fingerprint").strip()
        self.write("company/verification.json", {
            "fingerprint": fp, "requirements": {"R1": {"result": "pass", "evidence": "y"}}})
        self.no("domain-review.json is needed", "check", "verify")
        self.write("company/domain-review.json", {"result": "pass", "evidence": "z", "fingerprint": fp})
        self.ok("check", "verify")

    def test_init_leaves_an_existing_company_folder_alone(self):
        os.mkdir(os.path.join(self.d, "company"))
        self.write("company/models.py", "x = 1")
        self.no("already has its own company/ folder", "init", "--name", "Demo")
        self.assertEqual(os.listdir(os.path.join(self.d, "company")), ["models.py"])

    def test_guided_refuses_auto(self):
        self.defined(mode="guided")
        self.no("only the owner", "approve", "define", "--by", "auto", "--note", "x")

    def test_changed_requirements_void_approval(self):
        self.defined()
        self.ok("approve", "define", "--by", "auto", "--note", "x")
        self.write("company/requirements.md", "### R1: Add\n- Accept: 1+1 prints 3\n")
        self.planned()
        self.no("changed after the define approval", "check", "plan")

    def test_blocking_question(self):
        self.defined()
        self.write("company/requirements.md", "### R1: Add\n- Accept: x\n- Blocking: which currency?\n")
        self.no("which currency?", "check", "define")

    def test_plan_errors(self):
        self.defined()
        self.ok("approve", "define", "--by", "auto", "--note", "x")
        self.planned(covers=[], depends=["T1"])
        self.no("no task covers R1", "check", "plan")
        self.no("in a circle", "check", "plan")

    def test_open_blocker(self):
        self.defined()
        self.ok("approve", "define", "--by", "auto", "--note", "x")
        self.planned(status="done", evidence="ran")
        self.ok("approve", "plan", "--by", "auto", "--note", "x")
        self.write("company/verification.json", {
            "fingerprint": self.ok("fingerprint").strip(),
            "requirements": {"R1": {"result": "pass", "evidence": "y"}},
            "findings": [{"severity": "blocker", "title": "loses data", "status": "open"}]})
        self.no("open blocker: loses data", "check", "verify")

    def test_business_track_needs_numbers(self):
        self.defined(track="business")
        self.no("finance.md is missing", "check", "validate")


    def code(self, want, words, *args):
        code, out = self.run_tool(*args)
        self.assertEqual(code, want, out)
        self.assertIn(words, out)

    def test_roles_call_out_what_is_missing(self):
        self.code(1, "First: define", "before", "engineer")
        self.code(2, "no requirements here", "before", "qa")
        self.code(0, "clear", "before", "product-manager")
        self.defined()
        self.code(1, "not approved", "before", "engineer")
        self.code(1, "market.md is missing", "before", "finance")
        self.ok("approve", "define", "--by", "auto", "--note", "x")
        self.code(2, "already approved", "before", "product-manager")
        self.code(1, "First: plan", "before", "engineer")
        self.planned()
        self.ok("approve", "plan", "--by", "auto", "--note", "x")
        self.code(0, "clear", "before", "engineer")
        self.code(2, "Nothing new has been built", "before", "qa")
        self.code(1, "First: build", "before", "launch-lead")
        self.ok("task", "T1", "done", "--evidence", "ran")
        self.code(2, "nothing left to build", "before", "engineer")
        self.code(0, "clear", "before", "qa")
        v = {"fingerprint": self.ok("fingerprint").strip(),
             "requirements": {"R1": {"result": "fail", "evidence": "y"}}}
        self.write("company/verification.json", v)
        self.code(1, "did not pass", "before", "qa")
        self.code(0, "clear", "before", "engineer")
        v["requirements"]["R1"]["result"] = "pass"
        self.write("company/verification.json", v)
        self.code(2, "Nothing new has been built since the last test", "before", "qa")
        self.code(0, "clear", "before", "launch-lead")

    def test_client_material_goes_to_the_consultant_first(self):
        self.ok("init", "--name", "Demo")
        self.code(1, "First: define", "before", "finance")
        os.mkdir(os.path.join(self.d, "company/client"))
        self.code(1, "First: consult", "before", "product-manager")
        self.write("company/consult.md", "x")
        self.write("company/estimate.json", {"options": []})
        self.code(0, "clear", "before", "product-manager")
        self.code(0, "clear", "before", "finance")

    def tasks(self, *files):
        self.write("company/backlog.json", {"tasks": [
            dict(id="T%d" % i, title="t", covers=["R1"], depends=[], files=f, status="todo", done_when="x")
            for i, f in enumerate(files, 1)]})

    def test_parallel_tasks_and_hiring(self):
        self.defined()
        self.tasks(["a.py"], ["a.py"], ["src"], ["src/b.py"], ["c.py"], [])
        out = self.ok("ready")
        starts = [x.split()[1] for x in out.splitlines() if x.startswith("start")]
        self.assertEqual(starts, ["T1", "T3"])
        self.assertIn("1 more could start now", out)
        self.no("owner's words", "team", "add", "--role", "engineer", "--reason", "x")
        self.ok("team", "propose", "--role", "engineer", "--reason", "T5 is waiting", "--until", "T5")
        self.assertIn("Hire waiting for the owner: H1", self.ok("status"))
        self.assertNotIn("start  T5", self.ok("ready"))
        self.no("owner's words", "team", "approve", "H1")
        self.ok("team", "approve", "H1", "--note", "yes")
        self.assertIn("start  T5", self.ok("ready"))
        self.assertRegex(self.ok("team"), r"engineer +3 at once")
        self.ok("task", "T5", "done", "--evidence", "ran")
        self.assertRegex(self.ok("team"), r"engineer +2 at once")

    def test_contracts_end_with_the_cycle(self):
        self.defined()
        for kind in ("contract", "permanent"):
            self.ok("team", "add", "--role", "qa", "--type", kind, "--reason", "x", "--note", "hire one")
        self.assertRegex(self.ok("team"), r"qa +3 at once")
        self.assertIn("Contracts ended: H1 qa", self.ok("cycle", "--name", "Next", "--abandon", "test"))
        self.assertRegex(self.ok("team"), r"qa +2 at once")

    def test_parallel_updates_are_all_kept(self):
        self.defined()
        self.tasks(*[["f%d" % i] for i in range(12)])
        ps = [subprocess.Popen([sys.executable, TOOL, "--root", self.d, "task", "T%d" % i, "done",
                                "--evidence", "ran"], stdout=subprocess.DEVNULL) for i in range(1, 13)]
        self.assertEqual([p.wait() for p in ps], [0] * 12)
        with open(os.path.join(self.d, "company/backlog.json")) as f:
            self.assertEqual({t["status"] for t in json.load(f)["tasks"]}, {"done"})

    def test_merge_testers(self):
        self.defined()
        fp = self.ok("fingerprint").strip()
        os.mkdir(os.path.join(self.d, "company/qa"))
        self.write("company/verification.json", {"findings": [
            {"title": "old", "severity": "blocker", "status": "open"},
            {"title": "gone", "severity": "blocker", "status": "open"}]})
        self.write("company/qa/a.json", {"fingerprint": fp, "requirements": {
            "R1": {"result": "pass", "evidence": "a"}}, "findings": [{"title": "gone", "status": "fixed"}]})
        self.write("company/qa/b.json", {"fingerprint": "other", "requirements": {}})
        self.no("different version", "merge-qa")
        self.write("company/qa/b.json", {"fingerprint": fp, "requirements": {
            "R1": {"result": "fail", "evidence": "b"}, "R2": {"result": "pass", "evidence": "b"}}})
        self.ok("merge-qa")
        with open(os.path.join(self.d, "company/verification.json")) as f:
            v = json.load(f)
        self.assertEqual({k: x["result"] for k, x in v["requirements"].items()}, {"R1": "fail", "R2": "pass"})
        self.assertEqual({f["title"]: f["status"] for f in v["findings"]}, {"old": "open", "gone": "fixed"})


class Economics(unittest.TestCase):
    N = dict(currency="USD", price_per_month=20, variable_cost_per_month=5,
             fixed_cost_per_month=300, acquisition_cost=45, monthly_churn=0.05)

    def test_numbers(self):
        r = economics.compute(self.N)
        self.assertEqual((r["contribution"], r["margin"], r["break_even"], r["payback"]), (15, .75, 20, 3))
        self.assertAlmostEqual(r["ltv"], 300)
        self.assertAlmostEqual(r["ltv_to_cac"], 300 / 45)

    def test_loss(self):
        self.assertIn("loses money", economics.report(dict(self.N, variable_cost_per_month=25)))

    def test_bad_input(self):
        for bad in ({"monthly_churn": 5}, {"price_per_month": "20"}, {"price_per_month": 0}):
            with self.assertRaises(ValueError):
                economics.compute(dict(self.N, **bad))
        with self.assertRaises(ValueError):
            economics.compute({"currency": "USD"})


class Quote(unittest.TestCase):
    E = {"currency": "USD", "day_rate": 100, "basis": "one developer", "options": [{
        "name": "Pilot", "work": [{"item": "a", "low": 1, "likely": 2, "high": 4},
                                  {"item": "b", "low": 1, "likely": 1, "high": 2}],
        "one_off": [{"item": "licence", "low": 0, "high": 50}],
        "monthly": [{"item": "hosting", "low": 5, "high": 9}]}]}

    def test_totals(self):
        r = quote.compute(self.E, self.E["options"][0])
        self.assertEqual(r["days"], {"low": 2, "likely": 3, "high": 6})
        self.assertEqual(r["build"], {"low": 200, "likely": 325, "high": 650})
        self.assertIn("200 to 650 USD (325) | 5 to 9 USD", quote.report(self.E))

    def test_no_rate_means_no_price(self):
        self.assertIn("no day rate yet", quote.report(dict(self.E, day_rate=None)))

    def test_bad_range(self):
        bad = {"name": "x", "work": [{"item": "a", "low": 5, "likely": 2, "high": 9}]}
        with self.assertRaises(ValueError):
            quote.compute(self.E, bad)


if __name__ == "__main__":
    unittest.main()
