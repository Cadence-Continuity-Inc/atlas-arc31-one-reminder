"""Offline, independent recheck of ATLAS ARC31. Run with Python 3.10 or later."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import csv

ORDER = "ABT"
WEIGHT = {"A": 1, "B": -1, "-": 0}


def canon(items):
    seen = set(items)
    return "".join(x for x in ORDER if x in seen)


def sign(d):
    return "A" if d > 0 else "B" if d < 0 else "T"


def margins(log, duration, first, last):
    # Visits and starts are numbered from 1. Left and right endpoints are included.
    votes = [WEIGHT[x] for x in log]
    return [sum(votes[:t-1]) + sum(votes[t-1+duration:])
            for t in range(first, last+1)]


def feasible(log, duration, first, last):
    return canon(map(sign, margins(log, duration, first, last)))


def loose(log, duration, first, last):
    # Ignore the requirement that all visits refer to the same start.
    # Each visit contributes a fixed value, or independently 0 or its vote.
    # Every integer between the two totals is attainable in this relaxation
    # because independently optional votes change the total in unit steps.
    lo = hi = 0
    for i, v in enumerate(log, 1):
        w = WEIGHT[v]
        if i < first or i >= last + duration:
            lo += w
            hi += w
        elif not last <= i < first + duration:
            lo += min(w, 0)
            hi += max(w, 0)
    return canon(map(sign, range(lo, hi+1)))


def census():
    count = Counter()
    for n in range(3, 9):
        for letters in product("AB-", repeat=n):
            if not ("A" in letters and "B" in letters):
                continue
            word = "".join(letters)
            raw = sign(word.count("A") - word.count("B"))
            for a, b in combinations(range(1, n+1), 2):
                options = []
                for width in range(1, min(3, n-b+1)+1):
                    possible = feasible(word, width, a, b)
                    options.append(possible)
                    other = loose(word, width, a, b)
                    assert set(possible).issubset(other)
                    count["all"] += 1
                    count["extra"] += other != possible
                    count["false_ambiguity"] += len(possible) == 1 < len(other)
                    count["reversed"] += (raw, possible) in (("A", "B"), ("B", "A"))
                if len(options) == 3:
                    count["sensitivity"] += 1
                    if len(options[1]) == 1:
                        count["fixed_two"] += 1
                        count["lost_certainty"] += len(set("".join(options))) > 1
    print("Census", dict(count))
    assert count == dict(all=498702, extra=218500, false_ambiguity=109390,
                         reversed=1598, sensitivity=114272, fixed_two=56206,
                         lost_certainty=21902)

def score():
    by = {}
    with Path(__file__).with_name("trials.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = int(r["case"]), int(r["swap"]), r["view"]
            assert key not in by
            by[key] = r
            assert feasible(r["sequence"], int(r["duration"]), int(r["first"]),
                            int(r["last"])) == r["reference"]
    views = ["stream", "clean", "tallies"]
    assert len(by) == 336
    for i in range(56):
        ref = by[i, 0, "stream"]
        for s, v in product(range(2), views):
            r = by[i, s, v]
            for k in ["duration", "first", "last"]:
                assert r[k] == ref[k]
            expected = ref["sequence"]
            if s:
                expected = expected.translate(str.maketrans("AB", "BA"))
            assert r["sequence"] == expected
    for model, target in [("gemma", [35, 64, 112]), ("qwen", [20, 18, 15])]:
        good = {}
        for v, expected in zip(views, target):
            rows = [by[i, s, v] for i in range(56) for s in (0, 1)]
            assert Counter(x["reference"] for x in rows) == dict.fromkeys(
                ["A", "B", "T", "AB", "AT", "BT", "ABT"], 16)
            good[v] = [x[model] == x["reference"] for x in rows]
            paired = sum(a and b for a, b in zip(good[v][::2], good[v][1::2]))
            print(model, v, sum(good[v]), "/112, both labels", paired, "/56")
            assert sum(good[v]) == expected
            if model == "qwen" and v == "tallies":
                assert Counter(x[model] for x in rows) == {"ABT":110, "MISSING":2}
        for v in views[1:]:
            pairs = Counter(zip(good["stream"], good[v]))
            print("  timeline to", v, "gained", pairs[False, True], "lost", pairs[True, False])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please run without the -O option to enable assertions.")
    print("Puzzle, exact", feasible("AAAABBB", 2, 1, 3),
          "independent", loose("AAAABBB", 2, 1, 3))
    assert feasible("AAAABBB", 2, 1, 3) == "B"
    assert loose("AAAABBB", 2, 1, 3) == "ABT"
    score()
    census()
    print("All checks passed. This regrades stored answers without running a model.")

