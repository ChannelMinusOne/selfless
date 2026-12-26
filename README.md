# selfless

A reasoning model talks to itself before it answers: "We need to find x. Let's check." Here it gets the same maths problems with those words taken away. It can't write I, me, my, we, us, our, let or let's, at any step.

The question is François Fleuret's. He [asked](https://x.com/francoisfleuret/status/2136734345155232110) whether the notion of self is actually necessary in a chain of thought. We can't speak for the self. But OpenAI's gpt-oss 20B needs the words.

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

This is one model. Two smaller ones, LFM2.5 1.2B Thinking and DeepSeek's R1 1.5B, are running now.

How it was done and what we expected, written before the run: [PROTOCOL.md](PROTOCOL.md). Every thought and every answer: `results/`. Count again with `python look.py results/gpt-oss-20b*.csv`.

Problems: the 314 of [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) whose answer is a whole number (Hendrycks et al. 2021, MIT licence).
