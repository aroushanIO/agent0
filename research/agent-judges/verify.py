"""Recompute the two published Run 12 measures from anonymized decisions."""
import csv
from collections import defaultdict
from math import isclose
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def summarize(rows):
    outcomes = defaultdict(dict)
    truth = {}
    for row in rows:
        case, judge = row["case"], row["judge"]
        if case in outcomes[judge]:
            raise ValueError(f"Duplicate result for {judge} on {case}")
        if truth.setdefault(case, row["expected"]) != row["expected"]:
            raise ValueError(f"Conflicting label for {case}")
        checks = int(row["checks"])
        if checks < 0:
            raise ValueError("Negative check count")
        outcomes[judge][case] = (row["decision"] == truth[case], checks)

    market = outcomes.pop("gemini_big")
    common = set(outcomes["claude"])
    if len(market) != 751 or set(market) != set(truth) or len(common) != 300:
        raise ValueError("Unexpected case coverage")
    for judge, cases in outcomes.items():
        if judge == "mistral":
            if len(cases) != 43 or not set(cases) <= common:
                raise ValueError("Unexpected Mistral subset")
        elif set(cases) != common:
            raise ValueError(f"Unmatched cases for {judge}")

    outcomes["gemini_big (market, all)"] = market
    outcomes["gemini_big (same 300)"] = {i: market[i] for i in common}
    for name, cases in outcomes.items():
        correct, checks = zip(*cases.values())
        yield name, (len(cases), sum(correct), mean(checks))


def main():
    results = dict(summarize(read("decisions.csv")))
    reference = read("reference.csv")
    if set(results) != {r["judge"] for r in reference} or len(reference) != 8:
        raise ValueError("Inconsistent judge list")
    print(f"{'Run 12':26} {'Correct':>9} {'Agreement':>11} {'Avg checks':>12}")
    for row in reference:
        name = row["judge"]
        n, correct, checks = results[name]
        if (n != int(row["n"]) or not isclose(correct / n, float(row["accuracy"]))
                or not isclose(checks, float(row["avg_checks"]))):
            raise ValueError(f"Metrics disagree with archive for {name}")
        print(f"{name:26} {correct:5}/{n:<3} {correct/n:11.2%} {checks:12.3f}")


if __name__ == "__main__":
    main()
