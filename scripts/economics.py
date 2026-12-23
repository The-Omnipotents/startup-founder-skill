#!/usr/bin/env python3
"""Unit economics from company/numbers.json. Standard library only.

Every figure traces to an input. A missing input is an error, never a guess.
"""
import json
import math
import sys

FIELDS = {
    "currency": "currency code, such as USD",
    "price_per_month": "what one customer pays a month",
    "variable_cost_per_month": "what one customer costs to serve a month, fees included",
    "fixed_cost_per_month": "costs that do not change with customers",
    "acquisition_cost": "cost to win one customer",
    "monthly_churn": "share of customers lost a month, 0 to 1",
}


def compute(n):
    for k, why in FIELDS.items():
        if k not in n:
            raise ValueError("numbers.json is missing %s: %s" % (k, why))
        if k != "currency" and (isinstance(n[k], bool) or not isinstance(n[k], (int, float))
                                or not math.isfinite(n[k]) or n[k] < 0):
            raise ValueError("%s must be a number, zero or more" % k)
    if n["monthly_churn"] > 1:
        raise ValueError("monthly_churn is a share from 0 to 1, so 5% is 0.05")
    if n["price_per_month"] == 0:
        raise ValueError("price_per_month is 0, so there are no unit economics to compute")
    c = n["price_per_month"] - n["variable_cost_per_month"]
    ok = c > 0
    ltv = c / n["monthly_churn"] if ok and n["monthly_churn"] else None
    return {
        "contribution": c,
        "margin": c / n["price_per_month"],
        "break_even": math.ceil(round(n["fixed_cost_per_month"] / c, 9)) if ok else None,
        "payback": n["acquisition_cost"] / c if ok else None,
        "ltv": ltv,
        "ltv_to_cac": ltv / n["acquisition_cost"] if ltv and n["acquisition_cost"] else None,
    }


def report(n):
    r, cur = compute(n), n["currency"]

    def show(v, form):
        return "n/a" if v is None else form.format(v)
    rows = [
        ("Contribution per customer per month", "{:,.2f} {}".format(r["contribution"], cur)),
        ("Contribution margin", "{:.0%}".format(r["margin"])),
        ("Customers to break even", show(r["break_even"], "{:,}")),
        ("Months to earn back acquisition cost", show(r["payback"], "{:.1f}")),
        ("Lifetime value", show(r["ltv"], "{:,.2f} " + cur)),
        ("Lifetime value / acquisition cost", show(r["ltv_to_cac"], "{:.1f}x")),
    ]
    out = ["| Measure | Result |", "| --- | --- |"] + ["| %s | %s |" % x for x in rows]
    if r["contribution"] <= 0:
        out += ["", "Each customer loses money before fixed costs. More customers make it worse."]
    return "\n".join(out)


if __name__ == "__main__":
    try:
        with open(sys.argv[1] if len(sys.argv) > 1 else "company/numbers.json", encoding="utf-8") as f:
            print(report(json.load(f)))
    except (OSError, ValueError) as e:
        sys.exit(str(e))
