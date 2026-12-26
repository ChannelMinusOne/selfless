"""Gives a reasoning model the same maths problems again and again, with some words taken away from it.

    python think.py ask http://127.0.0.1:8080 out.csv --cuts none,self,other [--part 0/8] [--first 8] [--minutes 60] [--set enable_thinking=true] [--tokens 6000]
    python think.py count results/*.csv

A word that is taken away gets a probability of zero (logit bias of minus infinity) at every step, in the thoughts and in the answer.
The server is llama-server from llama.cpp."""
import csv
import glob
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

CUTS = {
    "none": [],
    # The self. "Let" goes too: "let me", "let us" and "let's" are the model talking to itself.
    "self": ["I", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves", "let", "lets", "let's", "let’s"],
    # The check: pronouns as well, but none of them means the one who is talking.
    "other": ["it", "its", "itself", "this", "that", "these", "those", "they", "them", "their", "theirs", "themselves"],
}
BEFORE = ["", " ", "\n", "\n\n", "\t", '"', ' "', "(", " (", "*", " *", "**", " **", "_", "“", " “", "'", " '", "-", "—", "$", "[", "\\text{"]
AFTER = ["", "'m", "'ll", "'ve", "'d", "'re", "’m", "’ll", "’ve", "’d", "’re", "'s", "’s"]
ASK = "\n\nPut the final answer, a whole number, in \\boxed{}."
WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")


def post(url, body, wait=3000):
    r = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=wait) as f:
        return json.load(f)


def tokens(url, words):
    """The number of every token that is one of the words, alone or with a space, a quote or a bracket before it."""
    found = {}
    for w in words:
        for v in {w} if w == "I" else {w, w.capitalize()}:
            for b in BEFORE:
                for a in AFTER:
                    t = post(url + "/tokenize", dict(content=b + v + a, add_special=False, parse_special=False))["tokens"]
                    if len(t) == 1:
                        found[t[0]] = b + v + a
    return found


def whole(b):
    """The whole number a formula stands for, or None."""
    b = re.sub(r"\\text\s*\{\s*([+-]?\d+)\s*\}", r"\1", b)
    b = re.sub(r"\\text\s*\{[^{}]*\}(?:\^\{?\d\}?)?|\\[,!;:$% ]|\{,\}|[,\s$%]|\^\\circ|\^\{\\circ\}", "", b)
    b = re.sub(r"\^\{(?:st|nd|rd|th)?\}", "", b)          # Grade 12^{th}
    m = re.fullmatch(r"(?:[a-zA-Z]=)?([+-]?\d+)(?:\.0+)?", b)
    return int(m[1]) if m else None


def boxed(answer):
    """The whole number in the last \\boxed{} of an answer. Without a box, the one in the last formula on its own line. Or None."""
    for at in reversed([m.end() for m in re.finditer(r"\\boxed\s*\{", answer)]):
        deep, end = 1, at
        while end < len(answer) and deep:
            deep += {"{": 1, "}": -1}.get(answer[end], 0)
            end += 1
        if not deep:
            return whole(answer[at:end - 1])
    lines = re.findall(r"\\\[(.*?)\\\]", answer, re.S)
    return whole(lines[-1]) if lines else None


def option(name, usual):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else usual


def run():
    url, out = sys.argv[2:4]
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "problems.json"), encoding="utf-8") as f:
        problems = json.load(f)
    part, parts = map(int, option("--part", "0/1").split("/"))
    problems = problems[part::parts][:int(option("--first", len(problems)))]
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set", "").split(",") if x)}
    end = time.time() + 60 * float(option("--minutes", 1000))
    cuts = option("--cuts", "none,self,other").split(",")
    ban = {c: tokens(url, CUTS[c]) for c in cuts}
    for c in cuts:
        print(c, len(ban[c]), json.dumps(list(ban[c].values()), ensure_ascii=False)[:600], flush=True)

    def ask(x):
        p, c = x
        if time.time() > end:
            return None
        body = dict(messages=[dict(role="user", content=p["problem"] + ASK)], temperature=0.6, top_k=0, top_p=0.95, min_p=0, repeat_penalty=1,
                    seed=p["n"], max_tokens=int(option("--tokens", 6000)), logit_bias=[[t, False] for t in ban[c]])
        if more:
            body["chat_template_kwargs"] = more
        t = time.time()
        for again in range(3):
            try:
                a = post(url + "/v1/chat/completions", body)
                break
            except OSError as e:
                if again == 2:
                    raise e
                time.sleep(5)
        m = a["choices"][0]
        answer, thought = m["message"].get("content") or "", m["message"].get("reasoning_content") or ""
        thinking = len(post(url + "/tokenize", dict(content=thought, add_special=False, parse_special=False))["tokens"])
        return [c, p["n"], p["level"], m["finish_reason"], a["usage"]["completion_tokens"], thinking, round(time.time() - t), int(boxed(answer) == p["answer"]), thought, answer]

    start, made = time.time(), 0
    with ThreadPoolExecutor(4) as pool, open(out, "w", encoding="utf-8", newline="") as f:
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow(["cut", "problem", "level", "ended", "tokens", "thinking", "seconds", "right", "thought", "answer"])
        for r in pool.map(ask, [(p, c) for p in problems for c in cuts]):
            if r:
                rows.writerow(r)
                f.flush()
                made += r[4]
    print(f"{made} tokens in {time.time() - start:.0f} s, {made / (time.time() - start):.1f} a second")


def said(text, words):
    """How often a text says the words. The self is counted with a capital I only: i is a number or an index in maths."""
    low = {w.lower().replace("’", "'") for w in words if w != "I"}
    n = 0
    for w in WORD.findall(text):
        w = w.replace("’", "'")
        n += w == "I" or w.startswith("I'") if "I" in words and w[0] == "I" and (len(w) == 1 or w[1] == "'") else w.lower() in low or w.lower().split("'")[0] in low
    return n


def count():
    csv.field_size_limit(10 ** 9)
    rows = []
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        with open(path, encoding="utf-8", newline="") as f:
            rows += csv.DictReader(f)
    top = {}
    for c in CUTS:
        r = [x for x in rows if x["cut"] == c]
        if not r:
            continue
        text = "\n".join(x["thought"] + "\n" + x["answer"] for x in r)
        w = WORD.findall(text)
        top[c] = Counter(x.lower() for x in w)
        print(f"{c}: {len(r)} answers | right {sum(x['right'] == '1' for x in r) / len(r):.1%} | {sum(int(x['tokens']) for x in r) / len(r):.0f} tokens, {sum(int(x['thinking']) for x in r) / len(r):.0f} of them thoughts | cut off {sum(x['ended'] == 'length' for x in r)}"
              f" | of 100 words: self {100 * said(text, CUTS['self']) / len(w):.2f}, other {100 * said(text, CUTS['other']) / len(w):.2f} | self words left {said(text, CUTS['self'])}, other words left {said(text, CUTS['other'])}")
    for c in top:
        print(c, ", ".join(f"{k} {100 * v / sum(top[c].values()):.1f}" for k, v in top[c].most_common(45)))


if __name__ == "__main__":
    {"ask": run, "count": count}[sys.argv[1]]()
