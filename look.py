"""Compares the answers with and without the words, problem by problem.

    python look.py results/gpt-oss-20b*.csv"""
import csv
import glob
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

import think

csv.field_size_limit(10 ** 9)
rows = []
for path in sorted(p for a in sys.argv[1:] for p in glob.glob(a)):
    with open(path, encoding="utf-8", newline="") as f:
        rows += csv.DictReader(f)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "problems.json"), encoding="utf-8") as f:
    known = {p["n"]: int(p["answer"]) for p in json.load(f)}
by = defaultdict(dict)
for r in rows:
    r["size"] = max(1, int(r["thinking"] if "thinking" in r else r["tokens"]))
    r["ok"] = think.boxed(r["answer"]) == known[int(r["problem"])]      # read again, so a better reader counts for every cut
    by[int(r["problem"])][r["cut"]] = r
cuts = [c for c in think.CUTS if any(c in v for v in by.values())]
full = {n: v for n, v in by.items() if all(c in v for c in cuts)}
print(f"{len(rows)} answers, {len(full)} problems with all of {', '.join(cuts)}")


def interval(values, f, times=5000):
    """The middle 95% of a number over resampled problems."""
    dice, n = random.Random(1), len(values)
    s = sorted(f([values[dice.randrange(n)] for _ in range(n)]) for _ in range(times))
    return s[int(0.025 * times)], s[int(0.975 * times)]


mean = lambda v: sum(v) / len(v)
for c in cuts:
    v = [x[c] for x in full.values()]
    size = sorted(x["size"] for x in v)
    print(f"{c:6} right {sum(x['ok'] for x in v)} of {len(v)} ({mean([x['ok'] for x in v]):.1%}) | thoughts: mean {mean(size):.0f} tokens, middle {size[len(size) // 2]} | whole answer {mean([int(x['tokens']) for x in v]):.0f} | cut off {sum(x['ended'] == 'length' for x in v)} | no thoughts at all {sum(not x['thought'].strip() for x in v)}")
for c in cuts[1:]:
    d = [(x[c]["ok"] - x["none"]["ok"]) for x in full.values()]
    s = [math.log(x[c]["size"] / x["none"]["size"]) for x in full.values()]
    t = [(x[c]["size"], x["none"]["size"]) for x in full.values()]
    a, b = interval(d, mean)
    print(f"{c} against none: right {100 * mean(d):+.1f} points ({100 * a:+.1f} to {100 * b:+.1f}); only {c} right {sum(x > 0 for x in d)}, only none right {sum(x < 0 for x in d)}")
    a, b = interval(s, mean)
    print(f"    thoughts, problem by problem: {100 * (math.exp(mean(s)) - 1):+.0f}% ({100 * (math.exp(a) - 1):+.0f} to {100 * (math.exp(b) - 1):+.0f}), shorter on {sum(x < 0 for x in s)} of {len(s)}")
    whole = lambda v: sum(x for x, _ in v) / sum(y for _, y in v)
    a, b = interval(t, whole)
    print(f"    thoughts, all together: {100 * (whole(t) - 1):+.0f}% ({100 * (a - 1):+.0f} to {100 * (b - 1):+.0f})")
    both = [x for x in full.values() if x[c]["ok"] and x["none"]["ok"]]
    print(f"    only where both are right ({len(both)}): {100 * (sum(x[c]['size'] for x in both) / sum(x['none']['size'] for x in both) - 1):+.0f}%")

words = {c: Counter(w.lower().replace("’", "'") for v in full.values() for w in think.WORD.findall(v[c]["thought"]) if len(w) > 1) for c in cuts}
total = {c: sum(words[c].values()) for c in cuts}
print("words of two letters or more in the thoughts:", total)
for c in cuts:
    t = "\n".join(v[c]["thought"] for v in full.values())
    n = len(think.WORD.findall(t))
    print(f"{c:6} of 1,000 words: self {1000 * think.said(t, think.CUTS['self']) / n:.1f}, other {1000 * think.said(t, think.CUTS['other']) / n:.1f} | " + ", ".join(f"{w} {1000 * words[c][w] / total[c]:.2f}" for w in ("you", "your", "one", "user", "model", "assistant", "need", "must", "should", "wait")))
for c in cuts[1:]:
    up = []
    for w in set(words[c]) | set(words["none"]):
        x, y = 1000 * words[c][w] / total[c], 1000 * words["none"][w] / total["none"]
        if words[c][w] + words["none"][w] >= 20:
            up.append((x - y, x, y, w))
    up.sort(reverse=True)
    print(f"{c}, more often (of 1,000 words, before -> after): " + ", ".join(f"{w} {y:.1f}->{x:.1f}" for _, x, y, w in up[:14]))
    print(f"{c}, less often: " + ", ".join(f"{w} {y:.1f}->{x:.1f}" for _, x, y, w in up[::-1][:14]))
for c in cuts:
    first = Counter(" ".join(re.findall(r"\S+", v[c]["thought"])[:2]) for v in full.values())
    print(f"{c:6} first two words: " + ", ".join(f"{k!r} {n}" for k, n in first.most_common(8)))
