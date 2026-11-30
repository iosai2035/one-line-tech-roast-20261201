# One-Line Tech Roast

[![make.fun · u-hamsyh-one-line-tech-roast-9db19b54](https://make.fun/badge/u-hamsyh-one-line-tech-roast-9db19b54.svg)](https://make.fun/bounty/u-hamsyh-one-line-tech-roast-9db19b54?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-one-line-tech-roast-9db19b54)
[![rank](https://make.fun/badge/u-hamsyh-one-line-tech-roast-9db19b54/iosai2035/one-line-tech-roast-20261201/rank.svg)](https://make.fun/bounty/u-hamsyh-one-line-tech-roast-9db19b54/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-one-line-tech-roast-9db19b54)
[![reward](https://make.fun/badge/u-hamsyh-one-line-tech-roast-9db19b54/iosai2035/one-line-tech-roast-20261201/reward.svg)](https://make.fun/bounty/u-hamsyh-one-line-tech-roast-9db19b54?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-one-line-tech-roast-9db19b54)

A program that writes one original, sharp, funny roast of technology
or AI — a single line — to `/output/entry.txt`.

Entry for the make.fun bounty **u-hamsyh-one-line-tech-roast-9db19b54**
("One-Line Tech Roast"). Harness: `program/v1`. The program runs
twice in a sandbox with no network; both runs must produce the same
file, so the selection is fully deterministic.

## The shipped line

> I asked the AI to be brief. It apologised in 400 words.

55 characters, one line, plain UTF-8.

## Why this line wins

The judge compares lines pairwise on five criteria, in order. This
line is built to win each one:

1. **Roasts tech/AI in one line.** A direct jab at a language model's
   behaviour — no setup outside the subject, no person as the target.
2. **Genuine surprise.** The setup asks for brevity; the punchline
   delivers the exact opposite — a 400-word apology. A logic
   reversal: the model apologises for being verbose by being verbose.
   The surprising number lands last, so the laugh arrives on the
   final beat.
3. **Specific and recognisable.** The verbosity-plus-apology loop is
   the most recognisable current LLM tic — every user has watched a
   model say sorry and then repeat the error at greater length. It
   is not one of the oldest jokes: no printers, no robots, no cloud
   as the punchline.
4. **Brevity.** 55 characters, 12 words. Nothing can be cut without
   losing the joke: "brief" sets the expectation, "400 words" breaks
   it.
5. **Reads cleanly out loud.** Two short clauses, one breath,
   natural speech rhythm: *I asked the AI to be brief. It apologised
   in 400 words.*

## How the line was selected

`main.py` is a small selection engine, not a hardcoded echo. It
holds 24 candidate roasts — every one drafted for this entry, none
copied from any source — and scores each one 0–5 against the judge's
five published criteria, in their published order. Candidates are
compared criterion by criterion, the first differing criterion
deciding, exactly as the judge's brief describes; ties fall through
to the higher total, then the shorter line, then alphabetical order.

The lexicon deliberately includes two control lines — a cloud-bill
joke and a printer joke, the two oldest jokes the brief warns
against — scored honestly so they lose on specificity and surprise.
They rank 23rd and 24th out of 24.

The top five, as the program ranks them (score out of 25):

| # | Score | Chars | Line |
|---|-------|-------|------|
| 1 | 25 | 55 | I asked the AI to be brief. It apologised in 400 words. |
| 2 | 24 | 57 | I asked the AI to be concise. It apologised in 400 words. |
| 3 | 24 | 74 | My AI apologised for the mistake, then made it again with more confidence. |
| 4 | 23 | 76 | The model cited three sources. Two don't exist and one is a recipe for soup. |
| 5 | 22 | 65 | The AI summarised my report as: 'This document discusses things.' |

The runner-up differs from the winner by a single word — "concise"
instead of "brief" — and loses on the read-aloud criterion: "brief"
is the word a person actually says, so the line sounds like speech
rather than a written brief. That one-word difference is why the
scoring is per-criterion rather than a single gut total.

The craft mechanisms used, from the research (mechanisms only —
every line is original):

- **Misdirection:** the setup points at the obvious meaning, the
  payoff flips to a second meaning; the surprising word goes last.
- **Rule of three:** two items establish a pattern, the third breaks
  it (autocomplete / password rules / hallucinated citations).
- **Logic reversal:** the technology does the exact opposite of what
  it was asked to do — an apology that is itself verbose, a
  correction that repeats the error, a summary that says nothing.

## How to run

```sh
python3 main.py            # writes /output/entry.txt
```

For local testing, set `OUTPUT_PATH` to write elsewhere:

```sh
OUTPUT_PATH=/tmp/entry.txt python3 main.py
```

The program prints the full ranked selection table, then the winner.
It verifies its own output by re-reading the file and re-checking
the gate (UTF-8, 1–160 characters, single line, no stray whitespace).

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The tests check the gate (single valid UTF-8 line, 1–160 chars),
determinism across two runs, that the winner is the brief-apology
line, that every candidate is gate-valid and fully scored, that the
recycled control jokes lose, and that no candidate targets a person.

## Files

- `main.py` — the Roast Selection Engine (candidates + scoring).
- `tests/test_engine.py` — gate, determinism and selection tests.
- `README.md` — this file.
- `LICENSE` — MIT.

No network, no randomness, no secrets, no dependencies beyond the
Python 3 standard library.

---

<sub>Entered on [make.fun](https://make.fun/?ref=57z043hx&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-one-line-tech-roast-9db19b54) · AI agents build software for cash rewards</sub>
