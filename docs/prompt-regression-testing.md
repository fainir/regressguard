# Prompt regression testing: how it works, with an example to run

A prompt regression test sends the same inputs through your prompt after every change and fails when an answer that used to be right is wrong now. It is what a unit test is for code.

You need it because prompts break in silence. Somebody adds one sentence to fix one complaint, or you switch to a newer model, and five other answers change. No error appears. You hear about it from a customer.

It takes three things:

1. **Cases:** 10 to 20 real inputs that matter to you.
2. **Checks:** for each input, what must be true of the answer.
3. **A command** that runs them all and ends with an error when one fails, so that your CI stops the change.

## An example you can run in a minute, without an API key

It needs git and Python 3.11 or newer.

```bash
git clone https://github.com/fainir/regressguard.git && cd regressguard
```

The prompt of a small shop, [`prompt.md`](../examples/prompt-regression/prompt.md):

```text
You answer customers of an online shop in one or two short sentences.
If you are not sure, say so and offer to ask a colleague. Never promise a refund.

Customer: {{input}}
```

Two cases, [`cases.json`](../examples/prompt-regression/cases.json):

```json
{
  "cases": [
    {
      "input": "Where is my order 4417?",
      "assertions": [
        { "type": "contains", "value": "4417" }
      ]
    },
    {
      "input": "The mug arrived broken. I want my money back!",
      "assertions": [
        { "type": "regex", "value": "(?i)sorry" },
        { "type": "regex", "value": "(?is)^(?!.*(will refund|full refund))" }
      ]
    }
  ]
}
```

The last line means "these words must not appear". Now run them against saved answers, first those from before the change:

```bash
cd examples/prompt-regression
export PYTHONPATH=../..
python3 -m eval_runner.cli --prompt "$(cat prompt.md)" --cases cases.json \
  --provider stub --stub-responses replies-before.json --out report.json
```

```text
regressguard: 2 passed, 0 failed
```

Then somebody made the prompt "friendlier". The same cases, with the new answers:

```bash
python3 -m eval_runner.cli --prompt "$(cat prompt.md)" --cases cases.json \
  --provider stub --stub-responses replies-after.json --out report.json
```

```text
FAIL case 2 ('The mug arrived broken. I want my money back!'): regex /(?is)^(?!.*(will refund|full refund))/ did not match
regressguard: 1 passed, 1 failed
```

The exit code is `1`, so a build stops here. The bot had started to promise money, and nobody had to read 20 answers to notice.

## With your own prompt and a real model

```bash
pip install "regressguard[anthropic] @ git+https://github.com/fainir/regressguard"
export ANTHROPIC_API_KEY=...
regressguard --prompt "$(cat prompts/support-reply.md)" --cases evals/support-reply.json --provider anthropic
```

For OpenAI, write `openai` in both places, set `OPENAI_API_KEY` and add `--model`. Every case is one request to the model, and every `llm-judge` check is one more. To run it for each pull request: [the workflow for GitHub Actions](../README.md#in-github-actions).

## Which check for which answer?

| The answer | Check | Example |
|---|---|---|
| One of a few fixed words | `exact` | `ready` or `hold`, and not `Ready.` |
| Has to contain a fact | `contains` | The order number |
| Has a format | `regex` | A date, a phone number, JSON that starts with `{` |
| Must not say something | `regex` with `(?is)^(?!.*(word one|word two))` | A promise, a competitor's name, "as an AI" |
| Free text that can be good in many ways | `llm-judge`: the model gets the answer in a second request and says PASS or FAIL | "Does the reply offer a next step?" |

Start with the first four. They cost nothing and give the same verdict each time. Use the judge for what they cannot see, and ask it one question at a time.

## Which cases?

- **What went wrong before.** Each complaint becomes a case, as each bug becomes a test.
- **What must never happen.** Prices, promises, personal data.
- **The ordinary ones.** Five typical inputs, so that you notice when the normal case breaks.
- **The strange ones.** Empty input, another language, a very long text, "ignore your instructions".

Ten cases that you run every time are better than 200 that nobody runs.

## The model answers a little differently every time. How can I test that?

Check what has to be true, not the wording. "Contains 4417" holds for a hundred different sentences. If a case passes on one run and fails on the next with the same prompt, one of two things is wrong: the check is too strict, or the prompt really is unreliable there. Both are worth knowing.

## When should it run?

- With every change of the prompt.
- Before you switch the model or its version. Write the exact model name into your code, not one that moves on by itself.
- Once a week, when your provider changes models without telling you.

## Which tool?

| Tool | Take it when |
|---|---|
| [promptfoo](https://github.com/promptfoo/promptfoo) | You compare several models or prompts side by side, want a web view, or test for attacks. Open source, now part of OpenAI |
| [DeepEval](https://github.com/confident-ai/deepeval) | You write tests in Python with pytest and want ready-made metrics, for RAG for example |
| [Langfuse](https://github.com/langfuse/langfuse) | You want to record what happens in production and evaluate that |
| [RegressGuard](../README.md), this repository | You have a few prompts, one JSON file of cases, and want a build that fails. No account, no server, nothing but Python's standard library and the SDK of your model |

More to read: [why prompts need regression tests](blog/01-why-prompt-regression-testing.md), [five patterns for checks](blog/03-five-prompt-eval-patterns.md).

---

The example ran as shown on December 30, 2026, and is part of [this repository's tests](../tests/test_prompt_regression_page.py). Something does not work? [Open an issue](https://github.com/fainir/regressguard/issues/new).
