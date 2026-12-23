#!/usr/bin/env python3
"""Project state and stage gates for the omnifounder plugin. Standard library only.

The gates are computed from the files in company/, so "ready" is never a matter
of opinion. They stop mistakes, not a determined liar: approvals are recorded in
a plain file anyone with write access can edit.
"""
import argparse
import contextlib
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import time

STAGES = ["define", "validate", "plan", "build", "verify", "release"]
TRACKS = ["small", "product", "business"]
GATES = {
    "define": ["brief.md", "domain.md", "requirements.md"],
    "plan": ["plan.md", "backlog.json"],
    "release": ["release.md", "verification.json"],
}
# Files that belong to one cycle of work. Everything else in company/ (facts,
# decisions, domain, market, money, architecture) carries over to the next one.
CYCLE_FILES = ["consult.md", "client-questions.md", "estimate.json", "client", "brief.md", "requirements.md", "design.md", "plan.md", "backlog.json",
               "verification.json", "domain-review.json", "release.md", "retro.md"]
# Who produces each stage, so a missing one can be named and started.
STAGE_HELP = {
    "define": "define (product-manager, domain-expert)",
    "validate": "validate (researcher, finance)",
    "plan": "plan (designer, architect)",
    "build": "build (engineer)",
    "verify": "verify (qa)",
}
# Stages that must be finished before a role can do its job properly.
UPSTREAM = {
    "consultant": [], "product-manager": [], "domain-expert": [], "researcher": [], "finance": [],
    "designer": ["define"],
    "architect": ["define", "validate"],
    "engineer": ["define", "validate", "plan"],
    "qa": ["define", "validate", "plan", "build"],
    "launch-lead": ["define", "validate", "plan", "build", "verify"],
}
# How many of a role may work at once before anyone is hired. Others have one.
BASE_SEATS = {"engineer": 2}
TASK_STATUS = ["todo", "doing", "done", "blocked"]


class Company:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.dir = os.path.join(self.root, "company")

    def path(self, name):
        return os.path.join(self.dir, name)

    def text(self, name):
        try:
            with open(self.path(name), encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def data(self, name):
        raw = self.text(name)
        if not raw.strip():
            return None
        try:
            return json.loads(raw)
        except ValueError as e:
            raise SystemExit("company/%s is not valid JSON: %s" % (name, e))

    def save(self, name, value):
        tmp = self.path(name) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(value, f, indent=2, ensure_ascii=False)
            f.write("\n")
        os.replace(tmp, self.path(name))

    def state(self):
        s = self.data("state.json")
        if s is None:
            raise SystemExit("No company/state.json here. Run init first.")
        return s

    @contextlib.contextmanager
    def lock(self):
        """Agents working side by side must not overwrite each other's updates."""
        name, waited = self.path(".lock"), 0.0
        while True:
            try:
                os.close(os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                break
            except FileExistsError:
                if waited > 20:
                    raise SystemExit("company/.lock has been held for 20 seconds. If no agent is "
                                     "running, delete that file and try again.")
                time.sleep(0.05)
                waited += 0.05
        try:
            yield
        finally:
            os.remove(name)

    # Team ---------------------------------------------------------------
    def team(self):
        return self.data("team.json") or {"members": []}

    def active(self, member):
        if member["status"] != "active":
            return False
        until = member.get("until")
        return not any(t.get("id") == until and t.get("status") == "done" for t in self.tasks())

    def seats(self, role):
        base = BASE_SEATS.get(role, 1) if role in UPSTREAM else 0
        return base + sum(m["count"] for m in self.team()["members"]
                          if m["role"] == role and self.active(m))

    # Requirements -------------------------------------------------------
    def requirements(self):
        """{'R1': number of acceptance criteria}, in file order."""
        found, current = {}, None
        for line in self.text("requirements.md").splitlines():
            head = re.match(r"^#{2,4}\s+(R\d+)\b", line)
            if head:
                current = head.group(1)
                if current in found:
                    raise SystemExit("requirements.md defines %s twice" % current)
                found[current] = 0
            elif re.match(r"^#{1,4}\s", line):
                current = None
            elif current and re.match(r"^\s*[-*]\s+(\*\*)?Accept:(\*\*)?\s*\S", line):
                found[current] += 1
        return found

    def tasks(self):
        b = self.data("backlog.json")
        tasks = b.get("tasks") if isinstance(b, dict) else None
        if not isinstance(tasks, list) or not all(isinstance(t, dict) for t in tasks):
            return []
        return tasks

    def digest(self, stage):
        h = hashlib.sha256()
        for name in GATES[stage]:
            body = self.text(name)
            if name == "backlog.json":
                # Progress on a task must not void the approval of the plan.
                body = json.dumps(
                    [{k: v for k, v in t.items() if k not in ("status", "evidence")}
                     for t in self.tasks()], sort_keys=True)
            h.update(name.encode() + b"\0" + body.encode("utf-8") + b"\0")
        return h.hexdigest()

    def approval(self, stage):
        """'missing', 'changed' or 'ok'."""
        a = self.state().get("approvals", {}).get(stage)
        if not a:
            return "missing"
        return "ok" if a["digest"] == self.digest(stage) else "changed"

    def need_approval(self, stage):
        a = self.approval(stage)
        if a == "missing":
            return ["the %s stage is not approved yet" % stage]
        if a == "changed":
            return ["%s changed after the %s approval; approve it again"
                    % (" or ".join(GATES[stage]), stage)]
        return []

    def stakes(self):
        m = re.search(r"^\s*[-*]\s+(?:\*\*)?Stakes:(?:\*\*)?\s*(high|normal)\b",
                      self.text("domain.md"), re.M | re.I)
        return m.group(1).lower() if m else None

    # Checks -------------------------------------------------------------
    def problems(self, stage):
        return getattr(self, "check_" + stage)()

    def check_define(self):
        out = [] if self.text("brief.md").strip() else ["company/brief.md is missing"]
        if self.stakes() is None:
            out.append("company/domain.md needs a '- Stakes: high' or '- Stakes: normal' line")
        reqs = self.requirements()
        if not reqs:
            out.append("company/requirements.md has no '### R1: ...' requirement")
        out += ["%s has no '- Accept: ...' line" % r for r, n in reqs.items() if not n]
        for line in self.text("requirements.md").splitlines():
            m = re.match(r"^\s*[-*]\s+(\*\*)?Blocking:(\*\*)?\s*(\S.*)", line)
            if m and m.group(3).strip(" .").lower() != "none":
                out.append("open blocking question: " + m.group(3))
        return out

    def check_validate(self):
        track = self.state()["track"]
        need = {"small": [], "product": ["market.md"],
                "business": ["market.md", "numbers.json", "finance.md"]}[track]
        return ["company/%s is missing" % n for n in need if not self.text(n).strip()]

    def check_plan(self):
        out = self.need_approval("define") + self.check_validate()
        if not self.text("plan.md").strip():
            out.append("company/plan.md is missing")
        tasks, reqs = self.tasks(), self.requirements()
        if not tasks:
            return out + ["company/backlog.json has no tasks"]
        ids = [t.get("id") for t in tasks]
        out += ["task id %s is missing or repeated" % i
                for i in sorted({str(i) for i in ids if not i or ids.count(i) > 1})]
        covered = set()
        for t in tasks:
            tid = t.get("id")
            if t.get("status") not in TASK_STATUS:
                out.append("%s status must be one of %s" % (tid, ", ".join(TASK_STATUS)))
            if not t.get("done_when"):
                out.append("%s has no done_when" % tid)
            covers = t.get("covers") or []
            covered.update(covers)
            out += ["%s covers unknown requirement %s" % (tid, r) for r in covers if r not in reqs]
            out += ["%s depends on unknown task %s" % (tid, d)
                    for d in t.get("depends") or [] if d not in ids]
        out += ["no task covers %s" % r for r in reqs if r not in covered]
        left = {t.get("id"): set(t.get("depends") or []) & set(ids) for t in tasks}
        while left:
            free = [i for i, deps in left.items() if not deps & set(left)]
            if not free:
                out.append("tasks depend on each other in a circle: "
                           + ", ".join(sorted(map(str, left))))
                break
            for i in free:
                del left[i]
        return out

    def check_build(self):
        out = self.need_approval("define") + self.need_approval("plan")
        tasks = self.tasks()
        if not tasks:
            out.append("company/backlog.json has no tasks")
        for t in tasks:
            if t.get("status") != "done":
                out.append("%s is %s: %s" % (t.get("id"), t.get("status"), t.get("title", "")))
            elif not t.get("evidence"):
                out.append("%s is done with no evidence" % t.get("id"))
        return out

    def check_verify(self):
        out = self.check_build()
        v = self.data("verification.json")
        if not isinstance(v, dict):
            return out + ["company/verification.json is missing"]
        results = v.get("requirements") or {}
        for r in self.requirements():
            got = results.get(r) or {}
            if got.get("result") != "pass":
                out.append("%s is not verified (%s)" % (r, got.get("result", "no result")))
            elif not got.get("evidence"):
                out.append("%s passed with no evidence" % r)
        for f in v.get("findings") or []:
            if f.get("severity") == "blocker" and f.get("status") != "fixed":
                out.append("open blocker: " + str(f.get("title", "untitled")))
        out += self.stale(v, "verification.json")
        if self.stakes() == "high":
            d = self.data("domain-review.json")
            if not isinstance(d, dict):
                out.append("stakes are high, so company/domain-review.json is needed")
            elif d.get("result") != "pass" or not d.get("evidence"):
                out.append("the domain review has not passed with evidence")
            else:
                out += self.stale(d, "domain-review.json")
        return out

    def stale(self, v, name):
        """The verdict must be about the work as it is now."""
        now = self.fingerprint()
        if not v.get("fingerprint"):
            return ["%s has no fingerprint; run the fingerprint command" % name]
        return [] if v["fingerprint"] == now else [
            "the work changed after %s was written; verify it again" % name]

    def fingerprint(self):
        """Hash of every project file outside company/ that git does not ignore."""
        try:
            raw = subprocess.run(
                ["git", "-C", self.root, "ls-files", "-z", "-co", "--exclude-standard"],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True).stdout
            names = [os.fsdecode(n) for n in raw.split(b"\0") if n]
        except (OSError, subprocess.CalledProcessError):
            skip = {".git", "node_modules", "__pycache__", ".venv", "venv"}
            names = []
            for base, dirs, files in os.walk(self.root):
                dirs[:] = [d for d in dirs if d not in skip]
                names += [os.path.relpath(os.path.join(base, f), self.root) for f in files]
        h = hashlib.sha256()
        for n in sorted(set(names)):
            full = os.path.join(self.root, n)
            if n.replace(os.sep, "/").startswith("company/") or not os.path.isfile(full):
                continue
            with open(full, "rb") as f:
                h.update(os.fsencode(n) + b"\0" + hashlib.sha256(f.read()).digest())
        return h.hexdigest()[:16]

    def check_release(self):
        out = self.check_verify()
        if not self.text("release.md").strip():
            out.append("company/release.md is missing")
        return out

    def unfinished(self, stage):
        out = self.problems(stage)
        return out or (self.need_approval(stage) if stage in GATES else [])

    def before(self, role):
        """(code, lines). 0: go ahead. 1: another role goes first. 2: ask the owner."""
        if self.data("state.json") is None:
            if role in ("consultant", "product-manager", "domain-expert"):
                return 0, []
            if role == "qa":
                return 2, ["There are no requirements here to test against.",
                           "Ask: test the existing product, and against what? Or define the work first?"]
            return 1, ["There are no requirements here yet.", "First: " + STAGE_HELP["define"]]
        if role == "product-manager" and os.path.isdir(self.path("client")) \
                and "estimate.json" not in os.listdir(self.dir):
            return 1, ["The client's material has not been worked through yet: no direction or cost.",
                       "First: consult (consultant)"]
        early = self.text("brief.md").strip() or (role == "finance" and self.text("consult.md").strip())
        if role in ("researcher", "finance") and not early:
            return 1, ["company/brief.md is missing", "First: " + STAGE_HELP["define"]]
        if role == "finance" and not self.text("market.md").strip() \
                and not (self.data("estimate.json") and not self.text("brief.md").strip()):
            return 1, ["company/market.md is missing, so there are no prices to compare with",
                       "First: validate (researcher)"]
        if role == "product-manager" and self.approval("define") == "ok":
            return 2, ["The requirements are already approved.",
                       "Ask: change them, which voids the approval, or start a new cycle?"]
        for stage in UPSTREAM[role]:
            bad = self.unfinished(stage)
            if not bad:
                continue
            if role == "qa" and stage == "build":
                return self.before_qa_build(bad)
            return 1, bad + ["First: " + STAGE_HELP[stage]]
        if role == "architect" and self.approval("plan") == "ok":
            return 2, ["The plan is already approved.", "Ask: change it, which voids the approval?"]
        if role == "engineer" and self.to_fix():
            return 0, []
        if role == "engineer" and all(t.get("status") == "done" for t in self.tasks()):
            return 2, ["Every task in the plan is done, so there is nothing left to build.",
                       "Ask: test it (verify), fix something specific, or start new work?"]
        if role == "qa":
            v = self.data("verification.json")
            if isinstance(v, dict) and v.get("fingerprint") == self.fingerprint():
                if self.problems("verify"):
                    return 1, ["Nothing has changed since the last test, which did not pass:"] \
                        + self.problems("verify") + ["First: " + STAGE_HELP["build"]]
                return 2, ["Nothing new has been built since the last test%s, which passed."
                           % (" on " + v["date"] if v.get("date") else ""),
                           "Ask: test the existing work again, or build something new first?"]
        return 0, []

    def to_fix(self):
        v = self.data("verification.json")
        if not isinstance(v, dict):
            return False
        return any(r.get("result") == "fail" for r in (v.get("requirements") or {}).values()) or any(
            f.get("severity") == "blocker" and f.get("status") != "fixed" for f in v.get("findings") or [])

    def before_qa_build(self, bad):
        if not any(t.get("status") == "done" for t in self.tasks()):
            return 2, ["Nothing new has been built in this cycle yet.",
                       "Ask: test the existing product, or build first?"]
        return 2, ["The build is not finished:"] + bad + [
            "Ask: finish it first (recommended), or test only the finished tasks?"]

    def current(self):
        """First stage that is not finished, or None."""
        for s in STAGES:
            if self.problems(s) or (s in GATES and self.approval(s) != "ok"):
                return s
        return None


def cmd_init(c, a):
    if os.path.exists(c.path("state.json")):
        raise SystemExit("company/state.json already exists; use set to change it.")
    if os.path.isdir(c.dir) and os.listdir(c.dir):
        raise SystemExit("This project already has its own company/ folder. Nothing was written. "
                         "Ask the owner before using it.")
    os.makedirs(c.dir, exist_ok=True)
    c.save("state.json", {"name": a.name, "track": a.track, "mode": a.mode,
                          "created": today(), "approvals": {}})
    for name, title in (("facts.md", "Facts"), ("decisions.md", "Decisions")):
        if not os.path.exists(c.path(name)):
            with open(c.path(name), "w", encoding="utf-8") as f:
                f.write("# %s\n" % title)
    print("Created company/ for %s (%s track, %s mode)" % (a.name, a.track, a.mode))


def cmd_set(c, a):
    s = c.state()
    for k in ("track", "mode"):
        if getattr(a, k):
            s[k] = getattr(a, k)
    c.save("state.json", s)
    print("%s track, %s mode" % (s["track"], s["mode"]))


def cmd_check(c, a):
    c.state()
    bad = c.problems(a.stage)
    for p in bad:
        print("- " + p)
    print("%s: %s" % (a.stage, "NOT READY" if bad else "READY"))
    return 1 if bad else 0


def cmd_approve(c, a):
    s = c.state()
    if a.by == "auto" and s["mode"] != "auto":
        raise SystemExit("This project is in guided mode: only the owner approves.")
    if a.by == "auto" and a.stage == "release":
        raise SystemExit("A release always needs the owner. Stop here and ask.")
    bad = c.problems(a.stage)
    if bad:
        raise SystemExit("Cannot approve %s:\n- %s" % (a.stage, "\n- ".join(bad)))
    s["approvals"][a.stage] = {"by": a.by, "note": a.note, "date": today(),
                               "digest": c.digest(a.stage)}
    c.save("state.json", s)
    print("%s approved by %s" % (a.stage, a.by))


def cmd_cycle(c, a):
    s = c.state()
    if c.current() is not None and not a.abandon:
        raise SystemExit("This cycle is not released yet. Finish it, or pass --abandon \"why\".")
    n = len(s.setdefault("history", [])) + 1
    slug = re.sub(r"[^a-z0-9]+", "-", s.get("cycle", s["name"]).lower()).strip("-") or "cycle"
    folder = "archive/%02d-%s" % (n, slug)
    os.makedirs(c.path(folder))
    for name in CYCLE_FILES:
        if os.path.exists(c.path(name)):
            os.replace(c.path(name), c.path(os.path.join(folder, name)))
    s["history"].append({"cycle": s.get("cycle", s["name"]), "folder": folder, "closed": today(),
                         "outcome": "abandoned: " + a.abandon if a.abandon else "released",
                         "approvals": s["approvals"]})
    team = c.team()
    ended = [m for m in team["members"] if m["type"] == "contract" and m["status"] == "active"]
    for m in ended:
        m.update(status="ended", ended=today())
    if ended:
        c.save("team.json", team)
        print("Contracts ended: " + ", ".join("%s %s" % (m["id"], m["role"]) for m in ended))
    s.update(cycle=a.name, approvals={}, track=a.track or s["track"], mode=a.mode or s["mode"])
    c.save("state.json", s)
    print("Archived to company/%s. Now working on: %s" % (folder, a.name))


def cmd_before(c, a):
    code, lines = c.before(a.role)
    print("\n".join(lines) if lines else "%s: clear to start" % a.role)
    return code


def cmd_task(c, a):
    if a.status == "done" and not a.evidence:
        raise SystemExit("done needs --evidence: what you ran and what it printed")
    c.state()
    with c.lock():
        b = c.data("backlog.json") or {}
        for t in b.get("tasks", []):
            if t.get("id") == a.id:
                t["status"] = a.status
                if a.evidence:
                    t["evidence"] = a.evidence
                c.save("backlog.json", b)
                print("%s is %s" % (a.id, a.status))
                return
    raise SystemExit("No task %s in company/backlog.json" % a.id)


def overlap(a, b):
    """Tasks clash if they share a file, one holds the other's folder, or files are unknown."""
    fa, fb = ([os.path.normpath(f) for f in t.get("files") or []] for t in (a, b))
    if not fa or not fb:
        return True
    return any(x == y or x == "." or y == "." or x.startswith(y + os.sep) or y.startswith(x + os.sep)
               for x in fa for y in fb)


def cmd_ready(c, a):
    tasks = c.tasks()
    done = {t.get("id") for t in tasks if t.get("status") == "done"}
    busy = [t for t in tasks if t.get("status") == "doing"]
    start, extra, seats = [], [], c.seats("engineer")
    for t in tasks:
        if t.get("status") != "todo" or not set(t.get("depends") or []) <= done:
            continue
        clash = next((o for o in busy + start + extra if overlap(t, o)), None)
        if clash:
            print("wait   %s  %s (shares files with %s, or files are not listed)"
                  % (t["id"], t.get("title", ""), clash["id"]))
        elif len(busy) + len(start) < seats:
            start.append(t)
            print("start  %s  %s" % (t["id"], t.get("title", "")))
        else:
            extra.append(t)
            print("wait   %s  %s (no free engineer)" % (t["id"], t.get("title", "")))
    if extra:
        print("%d more could start now. There are %d engineer seats; consider a hire."
              % (len(extra), seats))


def cmd_team(c, a):
    c.state()
    with c.lock():
        team = c.team()
        members = team["members"]
        if a.action == "list":
            for role in UPSTREAM:
                print("%-16s %d at once" % (role, c.seats(role)))
            for m in members:
                state = m["status"] if m["status"] != "active" or c.active(m) else "ended"
                print("%s  %s x%d  %s%s  %s: %s" % (
                    m["id"], m["role"], m["count"], m["type"],
                    " until " + m["until"] if m.get("until") else "", state, m["reason"]))
            return
        if a.action in ("propose", "add"):
            if not a.role or not a.reason:
                raise SystemExit("needs --role and --reason")
            if a.count < 1:
                raise SystemExit("--count must be 1 or more")
            if a.action == "add" and not a.note:
                raise SystemExit("add needs --note with the owner's words. Without them, use propose.")
            if a.type == "permanent" and a.until:
                raise SystemExit("a permanent hire has no --until")
            if a.until and a.until != "cycle" and a.until not in [t.get("id") for t in c.tasks()]:
                raise SystemExit("--until is a task id or cycle")
            m = {"id": "H%d" % (len(members) + 1), "role": a.role, "count": a.count, "type": a.type,
                 "reason": a.reason, "status": "proposed", "proposed": today()}
            if a.type == "contract":
                m["until"] = a.until or "cycle"
            members.append(m)
        else:
            m = next((m for m in members if m["id"] == a.id), None)
            if not m:
                raise SystemExit("No hire %s" % a.id)
            need = "active" if a.action == "end" else "proposed"
            if m["status"] != need:
                raise SystemExit("%s is %s, not %s" % (m["id"], m["status"], need))
            if not a.note:
                raise SystemExit("needs --note with the owner's words")
        if a.action in ("add", "approve"):
            m.update(status="active", approved=today(), note=a.note)
        elif a.action in ("reject", "end"):
            m.update(status="rejected" if a.action == "reject" else "ended", ended=today(), note_end=a.note)
        c.save("team.json", team)
        print("%s %s x%d (%s): %s" % (m["id"], m["role"], m["count"], m["type"], m["status"]))


def cmd_merge_qa(c, a):
    """Join the parts written by several testers into one verdict."""
    c.state()
    folder = c.path("qa")
    names = sorted(n for n in os.listdir(folder) if n.endswith(".json")) if os.path.isdir(folder) else []
    if not names:
        raise SystemExit("No parts in company/qa/")
    now, rank = c.fingerprint(), {"pass": 0, "blocked": 1, "fail": 2}
    old = c.data("verification.json") or {}
    findings = {f.get("title"): f for f in old.get("findings") or []}
    results, seen = {}, {}
    for n in names:
        part = c.data("qa/" + n) or {}
        if part.get("fingerprint") != now:
            raise SystemExit("company/qa/%s tested a different version of the work. Test that part again." % n)
        for req, got in (part.get("requirements") or {}).items():
            if got.get("result") not in rank:
                raise SystemExit("company/qa/%s: %s has no valid result" % (n, req))
            if req not in results or rank[got["result"]] > rank[results[req]["result"]]:
                results[req] = got
        for f in part.get("findings") or []:
            # Two testers disagreeing about one finding keeps it open.
            if f.get("title") not in seen or f.get("status") != "fixed":
                seen[f.get("title")] = f
    findings.update(seen)
    c.save("verification.json", {"fingerprint": now, "date": today(), "requirements": results,
                                 "findings": list(findings.values())})
    for n in names:
        os.remove(os.path.join(folder, n))
    print("Merged %d parts covering %s" % (len(names), ", ".join(results) or "nothing"))


def cmd_fingerprint(c, a):
    print(c.fingerprint())


def cmd_status(c, a):
    s, now = c.state(), c.current()
    print("%s | %s track | %s mode | stakes: %s"
          % (s["name"], s["track"], s["mode"], c.stakes() or "not set"))
    if s.get("cycle"):
        print("Cycle %d: %s" % (len(s.get("history", [])) + 1, s["cycle"]))
    for st in STAGES:
        if now is None or STAGES.index(st) < STAGES.index(now):
            mark = "done"
        else:
            mark = "current" if st == now else "later"
        ap = s["approvals"].get(st)
        print("  %-9s %-8s%s" % (st, mark, "approved by %s on %s" % (ap["by"], ap["date"]) if ap else ""))
    tasks = c.tasks()
    if tasks:
        print("Tasks: %d of %d done" % (sum(t.get("status") == "done" for t in tasks), len(tasks)))
    if now:
        print("To finish %s:" % now)
        for p in c.unfinished(now):
            print("- " + p)
    else:
        print("All stages are complete.")
    for m in c.team()["members"]:
        if m["status"] == "proposed":
            print("Hire waiting for the owner: %s %s x%d (%s): %s"
                  % (m["id"], m["role"], m["count"], m["type"], m["reason"]))


def today():
    return datetime.date.today().isoformat()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=".", help="project folder (default: here)")
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("init", help="start a project")
    q.add_argument("--name", required=True)
    q.add_argument("--track", choices=TRACKS, default="product")
    q.add_argument("--mode", choices=["guided", "auto"], default="guided")
    q = sub.add_parser("set", help="change the track or mode")
    q.add_argument("--track", choices=TRACKS)
    q.add_argument("--mode", choices=["guided", "auto"])
    q = sub.add_parser("cycle", help="archive this cycle and start the next piece of work")
    q.add_argument("--name", required=True, help="the new piece of work")
    q.add_argument("--track", choices=TRACKS)
    q.add_argument("--mode", choices=["guided", "auto"])
    q.add_argument("--abandon", metavar="WHY", help="close an unreleased cycle")
    q = sub.add_parser("check", help="is a stage finished?")
    q.add_argument("stage", choices=STAGES)
    q = sub.add_parser("approve", help="record an approval")
    q.add_argument("stage", choices=sorted(GATES))
    q.add_argument("--by", choices=["owner", "auto"], required=True)
    q.add_argument("--note", required=True, help="the owner's words, or why auto approved")
    q = sub.add_parser("task", help="set a task's status")
    q.add_argument("id")
    q.add_argument("status", choices=TASK_STATUS)
    q.add_argument("--evidence")
    q = sub.add_parser("before", help="does this role have what it needs to start?")
    q.add_argument("role", choices=list(UPSTREAM))
    q = sub.add_parser("team", help="see or change who is on the team")
    q.add_argument("action", nargs="?", default="list",
                   choices=["list", "propose", "add", "approve", "reject", "end"])
    q.add_argument("id", nargs="?", help="a hire, such as H1")
    q.add_argument("--role")
    q.add_argument("--count", type=int, default=1)
    q.add_argument("--type", choices=["contract", "permanent"], default="contract")
    q.add_argument("--until", help="contract end: a task id or cycle (the default)")
    q.add_argument("--reason")
    q.add_argument("--note", help="the owner's words")
    sub.add_parser("merge-qa", help="join the parts in company/qa/ into one verdict")
    sub.add_parser("ready", help="tasks that can start now, side by side")
    sub.add_parser("fingerprint", help="hash of the work being verified")
    sub.add_parser("status", help="where the project stands")
    a = p.parse_args(argv)
    return globals()["cmd_" + a.cmd.replace("-", "_")](Company(a.root), a) or 0


if __name__ == "__main__":
    sys.exit(main())
