# The plan

Written on 26 December 2026, after a first small run (8 problems, to see how fast the machines are and whether the ban holds) and before the main one.

## The question

François Fleuret asked it this morning: "Is the notion of self in a LLM 'internal discourse', that is the reasoning chains-of-thought, actually necessary? Does it help to operate more efficiently?" ([post](https://x.com/francoisfleuret/status/2136734345155232110))

## What we do

A reasoning model gets 314 maths problems, three times each, with the same seed:

- **usual**: nothing is changed.
- **no self**: it can't write I, me, my, mine, myself, we, us, our, ours, ourselves, let or let's. Every token that is one of these words gets a probability of zero at every step, in the thoughts and in the answer. "Let" is on the list because "let me" and "let's" are the model talking to itself. A small i stays, it is a number.
- **no it** (the check): it can't write it, its, itself, this, that, these, those, they, them, their, theirs, themselves. These are pronouns too, but none of them is the one who is talking. If any missing pronoun does the same as a missing "I", then it isn't about the self.

Three models, all open, all small enough for a machine without a graphics card:

- gpt-oss 20B (OpenAI, low reasoning effort). It thinks in short notes: "We need smallest positive rotation…"
- LFM2.5 1.2B Thinking (Liquid AI). It chats with itself: "Okay, let me see. I need to find…"
- DeepSeek-R1-Distill-Qwen-1.5B (DeepSeek). It chats too.

Nothing about this is said to the model. The question is the problem, then "Put the final answer, a whole number, in \boxed{}."

The problems are the 314 of MATH-500 whose answer is a whole number. Temperature 0.6, top_p 0.95, at most 6,000 tokens. An answer that is cut off there counts as wrong.

## What we look at

1. How many answers are right: no self minus usual, on the same problems, with a 95% interval (bootstrap over problems).
2. How long the thoughts are, in tokens: no self divided by usual, on the same problems.
3. The same two numbers for the check.
4. What the model writes where the "I" would have been. No plan for this one, we just want to see.

In the first small run gpt-oss 20B got 8 of 8 right both ways, and needed 352 tokens the usual way and 202 without a self. Eight problems prove nothing, and most of the difference came from one of them. LFM2.5 got 7 of 8 both ways, with 2,511 and 2,190 tokens. DeepSeek's model wasn't in the small run.

## Our guesses

For each model:

1. Without a self the model gets as many right as before, give or take 3 points.
2. Its thoughts get shorter, by 15% or more.
3. Without "it", "this" and "that" the thoughts don't get shorter by 15%.
4. It doesn't start calling itself something else ("you", "one", "the model"): none of these words becomes three times as common.

## Before us

- [Wait, We Don't Need to "Wait"!](https://arxiv.org/abs/2506.08343) (Wang et al. 2025) takes "wait", "hmm", "but", "check" and other such words away from reasoning models in the same way. Their thoughts get up to 27 to 51% shorter, depending on the models.
- Whether a model can keep "I" out of its thoughts when it is told to is one of the tests in CoT-Control (Yueh-Han et al. 2026), also used in [The First Few Tokens Matter](https://arxiv.org/abs/2610.40939) (Van Deventer et al. 2026). There it is about obeying. Here the model isn't told anything, and we look at whether it still gets the answer.

## How the guesses did

gpt-oss 20B, added after the run:

1. **Wrong.** 298 right became 274, 7.6 points fewer (4.5 to 11.1).
2. **Right.** The thoughts got 32% shorter (21 to 41).
3. **Right.** Without "it", "this" and "that" they got 5% shorter.
4. **Wrong by the letter.** "You" went from 1 use to 4 in all. In none of them is the model talking about itself ("you need to cut off corners"). "One" went from 2.7 to 3.1 per 1,000 words, "the model" never came up.

LFM2.5 1.2B Thinking, added after its run:

1. **Right.** 260 right became 263, 1.0 point more (2.5 fewer to 4.5 more).
2. **Wrong.** The thoughts got 2% shorter, not 15%.
3. **Right.** Without "it", "this" and "that" they got 1% shorter.
4. **Right.** "You" became twice as common (314 to 689 uses), "one" went from 876 to 1,018, "model" from 23 to 11.

DeepSeek-R1-Distill-Qwen-1.5B, added after its run. The machines stop after two and a half hours, and by then it had done 117 of the 314 problems:

1. **Right by the letter**, 92 right became 89, 2.6 points fewer. But the interval goes from 9.4 fewer to 4.3 more.
2. **Wrong.** The thoughts got 14% longer (4 to 26).
3. **Right.** Without "it", "this" and "that" they got 1% shorter.
4. **Wrong.** "You" became more than six times as common, 0.9 before and 6.0 after per 1,000 words. In three thoughts the model means itself.

One change after we saw the answers, the same for every column: three answers came without the box, and now the number in the last formula counts. One was in the usual run, two in the run without a self.
