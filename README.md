# selfless

A reasoning model talks to itself before it answers: "We need to find x. Let's check." Here it gets the same maths problems with those words taken away. It can't write I, me, my, we, us, our, let or let's, at any step.

The question is François Fleuret's. He [asked](https://x.com/francoisfleuret/status/2136734345155232110) whether the notion of self is actually necessary in a chain of thought. We can't speak for the self. As for the words, it depends on who is thinking. OpenAI's gpt-oss 20B needs them. Liquid AI's LFM2.5 1.2B doesn't. And DeepSeek's R1 1.5B starts to say "you" instead.

![Seven last thoughts before a wrong answer, such as: Hard. Probably answer 3. It was 2.](last-thoughts.png)

## gpt-oss 20B, 314 problems

| | usual | no self | no it (the check) |
|---|---|---|---|
| wrong answers | 16 | **40** | 24 |
| right on the hardest level (74 problems) | 91% | **69%** | 85% |
| right on the three easier levels (158 problems) | 98% | 96% | 96% |
| length of the thoughts, all together | | 32% shorter | 5% shorter |
| thoughts with a check, verify or test in them | 101 | 71 | 91 |
| thoughts that end in a guess | 15 | 25 | 23 |

- 27 problems were right only the usual way, 3 only without a self. That is 7.6 points fewer right (95% interval: 4.5 to 11.1).
- Taking away "it", "this", "that" and "they" costs something too, but less. Of the problems that only one of the two bans got right, 24 were lost without a self and 8 without "it" (p = 0.007).
- So it isn't just that something was blocked. Our best guess is that "we" is how this model starts the next step. 105 of its thoughts open with "We need", 71 with "We have". Take the word away and it takes fewer steps and checks its work less.
- Guessing at the end is not about "we". It happens the usual way too, and it goes up with both bans.
- "Ends in a guess" means maybe, probably, likely, guess, perhaps, presumably or hard within the last 120 characters.
- In 13,601 words of thought without a self there isn't one of the blocked words. What stays is the i of mathematics, and one I that is a letter in ELLIPSE.

## LFM2.5 1.2B Thinking, the same 314 problems

| | usual | no self | no it (the check) |
|---|---|---|---|
| wrong answers | 54 | **51** | 59 |
| right on the hardest level (74 problems) | 64% | **66%** | 59% |
| right on the three easier levels (158 problems) | 92% | 92% | 92% |
| length of the thoughts, all together | | 2% shorter | 1% shorter |

- Nothing happened. 16 problems were right only without a self, 13 only the usual way: 1.0 point more right (95% interval: 2.5 fewer to 4.5 more).
- And this is the model that says "I" more often. The usual way it opens every single thought with "Okay, let" or "Okay, so" and writes I, me, let and let's about 12,000 times. Without them it opens all 314 with "Okay, so" and goes on.
- In 7 of the 314 thoughts it found a way around the ban, a small i: "maybe i should start by writing down the equation again". That is 14 uses in all.

## DeepSeek's R1 1.5B, 117 of the problems

This one writes long thoughts, and our machines ran out of time after 117 of the 314 problems. They are problems 1 to 128 without the ones that weren't finished.

| | usual | no self | no it (the check) |
|---|---|---|---|
| wrong answers | 25 | **28** | 21 |
| right on the hardest level (31 problems) | 61% | **61%** | 71% |
| right on the three easier levels (57 problems) | 89% | 82% | 86% |
| length of the thoughts, all together | | 14% **longer** | 1% shorter |
| "you" | 107 times | **881 times** | 198 times |
| "hold on" | 149 times | **1,474 times** | 147 times |

- 7 problems were right only without a self, 10 only the usual way. That is 2.6 points fewer (95% interval: 9.4 fewer to 4.3 more), so 117 problems can't tell whether it got worse.
- "You" takes over. Mostly it is the everyday "you": "if you divide both sides by 2, you get". The usual way that was "if I" or "if we".
- In three of the thoughts (problems 52, 84 and 108) it talks about its own work as somebody else's. "Wait, hold on, when you did the substitution, you got 9, but when you simplified, you got 11." And a little later: "perhaps you made a mistake in computing the first term or the second term." The usual way there is no such sentence.
- Three times it used the small i.

## So?

A chain of thought doesn't need these words as such: one model of three didn't care. One got clearly worse, and it isn't the one that says "I" the most. And one found somebody else to talk about.

How it was done and what we expected, written before the run: [PROTOCOL.md](PROTOCOL.md). Every thought and every answer: `results/`. Count again with `python look.py results/gpt-oss-20b*.csv`, `lfm2.5-1.2b*.csv` or `deepseek-r1-1.5b*.csv`.

Problems: the 314 of [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) whose answer is a whole number (Hendrycks et al. 2021, MIT licence).
