#!/usr/bin/env python3
"""Cost range for each direction in company/estimate.json. Standard library only.

A missing day rate gives days only. Nothing is ever filled in by guessing.
"""
import json
import math
import sys


def number(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
        raise ValueError("%s must be a number, zero or more" % what)
    return v


def span(items, what, keys=("low", "high")):
    """Add up ranges, checking that each runs from low to high."""
    total = dict.fromkeys(keys, 0)
    for i in items:
        name = "%s '%s'" % (what, i.get("item", "?"))
        got = [number(i.get(k), "%s %s" % (name, k)) for k in keys]
        if got != sorted(got):
            raise ValueError("%s must run from low to high" % name)
        for k, v in zip(keys, got):
            total[k] += v
    return total


def compute(e, option):
    if not option.get("work"):
        raise ValueError("option '%s' has no work items" % option.get("name", "?"))
    days = span(option["work"], "work", ("low", "likely", "high"))
    one_off = span(option.get("one_off") or [], "one-off cost")
    monthly = span(option.get("monthly") or [], "monthly cost")
    rate = e.get("day_rate")
    build = None
    if rate is not None:
        number(rate, "day_rate")
        build = {"low": days["low"] * rate + one_off["low"],
                 "likely": days["likely"] * rate + (one_off["low"] + one_off["high"]) / 2,
                 "high": days["high"] * rate + one_off["high"]}
    return {"days": days, "one_off": one_off, "monthly": monthly, "build": build}


def report(e):
    for k in ("currency", "basis", "options"):
        if not e.get(k):
            raise ValueError("estimate.json is missing %s" % k)
    cur = e["currency"]

    def money(r):
        return "{:,.0f} to {:,.0f} {}".format(r["low"], r["high"], cur)
    out = ["| Direction | Days (likely) | To build (likely) | Running cost a month |",
           "| --- | --- | --- | --- |"]
    for o in e["options"]:
        r = compute(e, o)
        d, b = r["days"], r["build"]
        out.append("| %s | %g to %g (%g) | %s | %s |" % (
            o.get("name", "?"), d["low"], d["high"], d["likely"],
            "%s (%s)" % (money(b), "{:,.0f}".format(b["likely"])) if b else
            "no day rate yet; other one-off costs " + money(r["one_off"]),
            money(r["monthly"])))
    return "\n".join(out + ["", "Basis: " + e["basis"]])


if __name__ == "__main__":
    try:
        with open(sys.argv[1] if len(sys.argv) > 1 else "company/estimate.json", encoding="utf-8") as f:
            print(report(json.load(f)))
    except (OSError, ValueError) as err:
        sys.exit(str(err))
