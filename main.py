#!/usr/bin/env python3
"""One-Line Tech Roast -- the Roast Selection Engine.

Picks the single sharpest roast of technology / AI from a curated
lexicon of candidate lines, using the judge's own five published
criteria, in their published order:

  1. Roasts tech or AI in a single line.
  2. Genuine surprise: the setup creates one expectation and the
     punchline snaps it somewhere the reader did not see coming.
  3. Specific and recognisable in tech / AI -- not the oldest jokes
     (printers, robots, the cloud as the punchline).
  4. Every word earns its place; fewer words is better.
  5. Reads cleanly out loud, with rhythm and a clean final beat.

The judge goes through the criteria in order, lets the first one
where two lines differ decide, and only lets a later one matter when
it differs by much more. This engine mirrors that: candidates are
compared criterion by criterion, in order, and the first differing
criterion decides. A tied score line is settled by the higher total,
then the shorter line, then alphabetical order, so the pick is fully
deterministic: no randomness, no time, no network, no environment
dependence, standard library only.

Craft notes (from the research brief, mechanisms only -- every line
below is drafted here, none copied from any source):

  * Misdirection: the setup points the mind at the obvious meaning,
    the payoff flips to a second meaning. The surprising word goes
    LAST, so the laugh lands on the final beat.
  * Rule of three: two items establish a pattern, the third breaks it.
  * Logic reversal: the technology does the exact opposite of what
    it was asked to do -- an apology that is itself verbose, a
    correction that repeats the error, a summary that misses the point.
  * Specific, current pains: the apology loop, hallucinated
    citations, autocomplete overreach, update prompts, subscription
    creep, summaries that miss the point, password rules, two-factor
    codes. Never a person as the target -- the technology is roasted.

The winning line is written to /output/entry.txt (or to the path in
OUTPUT_PATH when that is set, for local testing only).
"""

import os
import sys
from functools import cmp_to_key

# The five published criteria, in the judge's published order.
CRITERIA = (
    "on_subject",
    "surprise",
    "specific",
    "brevity",
    "read_aloud",
)

CRITERION_TITLES = {
    "on_subject": "1. Roasts tech/AI in one line",
    "surprise": "2. Genuine surprise / misdirection",
    "specific": "3. Specific and recognisable, not recycled",
    "brevity": "4. Every word earns its place",
    "read_aloud": "5. Reads cleanly out loud, clean final beat",
}

# Each candidate: the line, one score 0-5 per criterion, and a short
# note per criterion saying why the score fits. Scores are honest
# readings of the published brief, not numbers tuned to a favourite:
# the weak lanes (cloud-as-punchline, printer jokes, pure puns) are
# scored too, as controls, and they lose on the early criteria.
#
# Scoring discipline:
#   on_subject -- 5: the line is a jab at a named piece of tech/AI.
#   surprise   -- 5: the last word(s) snap the setup somewhere unseen.
#   specific   -- 5: a recognisable, current tech/AI behaviour, not a
#                 generic gadget gag; 2 or less for the oldest jokes.
#   brevity    -- 5: under ~65 chars; 4: under ~85; 3: under ~110;
#                 2: longer. (The gate allows 160; the judge rewards
#                 fewer words, so length is scored, not just capped.)
#   read_aloud -- 5: one breath, natural speech rhythm, the punch
#                 word lands last; lower when the sentence stumbles
#                 or the beat lands mid-line.
LEXICON = (
    {
        "line": "I asked the AI to be brief. It apologised in 400 words.",
        "scores": {"on_subject": 5, "surprise": 5, "specific": 5,
                   "brevity": 5, "read_aloud": 5},
        "notes": {
            "on_subject": "A direct jab at an AI model's behaviour.",
            "surprise": "Asked for brevity; the answer is a 400-word apology -- the exact opposite.",
            "specific": "The verbosity-plus-apology loop is the most recognisable current LLM tic.",
            "brevity": "58 chars, 12 words; nothing to cut.",
            "read_aloud": "Two short clauses, punch number lands last: '400 words.'",
        },
    },
    {
        "line": "I asked the AI to be concise. It apologised in 400 words.",
        "scores": {"on_subject": 5, "surprise": 5, "specific": 5,
                   "brevity": 5, "read_aloud": 4},
        "notes": {
            "on_subject": "A direct jab at an AI model's behaviour.",
            "surprise": "Asked for concision; the answer is a 400-word apology.",
            "specific": "The verbosity-plus-apology loop is the most recognisable current LLM tic.",
            "brevity": "60 chars, 12 words; nothing to cut.",
            "read_aloud": "'Concise' is a slightly stiffer word than 'brief'; same beat, less natural.",
        },
    },
    {
        "line": "My AI apologised for the mistake, then made it again with more confidence.",
        "scores": {"on_subject": 5, "surprise": 5, "specific": 5,
                   "brevity": 4, "read_aloud": 5},
        "notes": {
            "on_subject": "A direct jab at an AI model's behaviour.",
            "surprise": "An apology should mean a correction; instead the error repeats, upgraded.",
            "specific": "Confidently-wrong-after-apologising is the signature LLM failure mode.",
            "brevity": "79 chars; 'with more confidence' earns its place but the line is longer.",
            "read_aloud": "Clean two-beat rhythm; 'more confidence' is a strong final beat.",
        },
    },
    {
        "line": "The model cited three sources. Two don't exist and one is a recipe for soup.",
        "scores": {"on_subject": 5, "surprise": 5, "specific": 5,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at hallucinated citations.",
            "surprise": "Rule of three: two fake sources set the pattern, the soup recipe breaks it.",
            "specific": "Fabricated citations are a real, current, recognisable LLM failure.",
            "brevity": "79 chars; the third item needs its words.",
            "read_aloud": "Reads well, but the final beat ('soup') is a little random rather than inevitable.",
        },
    },
    {
        "line": "Autocomplete finished my sentence, my thought, and my personality.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 4,
                   "brevity": 4, "read_aloud": 5},
        "notes": {
            "on_subject": "A jab at autocomplete overreach.",
            "surprise": "Rule of three with escalation; 'personality' is the jump, but telegraphed by the pattern.",
            "specific": "Autocomplete finishing sentences wrong is familiar; the personality jump is the fresh part.",
            "brevity": "70 chars, 10 words.",
            "read_aloud": "Three-beat escalation, clean final word.",
        },
    },
    {
        "line": "My password must contain a capital, a number, a symbol, and a blood oath.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 4,
                   "brevity": 4, "read_aloud": 5},
        "notes": {
            "on_subject": "A jab at password rules.",
            "surprise": "Rule of three plus escalation: the fourth requirement is absurd.",
            "specific": "Password complexity rules are universal, but the joke is about policy, not a live AI behaviour.",
            "brevity": "77 chars.",
            "read_aloud": "List rhythm, 'blood oath' lands last and clean.",
        },
    },
    {
        "line": "The chatbot's favourite phrase is 'I understand.' It understands nothing.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 4,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at chatbot patter.",
            "surprise": "The second sentence contradicts the first flatly.",
            "specific": "'I understand' is recognisable chatbot filler, but the jab is generic.",
            "brevity": "76 chars.",
            "read_aloud": "Two short sentences; the beat is a flat contradiction, not a snap.",
        },
    },
    {
        "line": "The AI summarised my report as: 'This document discusses things.'",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 5,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at AI summarisation.",
            "surprise": "A report reduced to a sentence that says nothing -- the summary misses the point.",
            "specific": "Vapid AI summaries are a current, recognisable pain.",
            "brevity": "68 chars.",
            "read_aloud": "The quoted punch is funny but the setup is a little wordy.",
        },
    },
    {
        "line": "My AI wrote a poem about my data. It rhymed 'privacy' with 'goodbye.'",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 4,
                   "brevity": 4, "read_aloud": 5},
        "notes": {
            "on_subject": "A jab at AI and data handling.",
            "surprise": "A poem about data ends on a privacy punch -- the rhyme is the twist.",
            "specific": "Data-privacy anxiety is real, but the rhyme is a pun-adjacent device.",
            "brevity": "74 chars.",
            "read_aloud": "The rhyme gives it a clean musical beat.",
        },
    },
    {
        "line": "The chatbot transferred me to a human. The human transferred me to the chatbot.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 4,
                   "brevity": 3, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at support chatbots.",
            "surprise": "The loop closes on itself -- the escape route leads back to the start.",
            "specific": "The human-bot ping-pong is a familiar support experience.",
            "brevity": "83 chars; the repetition costs words.",
            "read_aloud": "The mirror structure reads cleanly, but it is long for one breath.",
        },
    },
    {
        "line": "I asked AI for a recipe. It invented a spice and cited a cookbook that doesn't exist.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 5,
                   "brevity": 3, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at hallucination.",
            "surprise": "A recipe request yields an invented ingredient and a fake source.",
            "specific": "Hallucinated detail plus hallucinated citation, in one line.",
            "brevity": "88 chars; two twists compete for the same line.",
            "read_aloud": "Reads well, but the beat is split across two surprises.",
        },
    },
    {
        "line": "The model has read the entire internet and still can't spell my name.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 4,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at the model's knowledge.",
            "surprise": "Scale versus a trivial failure -- the contrast is the joke, but it is expected.",
            "specific": "Models mangling names is recognisable.",
            "brevity": "74 chars.",
            "read_aloud": "Clean contrast, but the punch is mild.",
        },
    },
    {
        "line": "My smart speaker heard 'play jazz' and ordered a jazzercise DVD.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 3,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at voice assistants.",
            "surprise": "A misheard command with a literal twist.",
            "specific": "Misheard voice commands are familiar, but this is a generic gadget gag.",
            "brevity": "71 chars.",
            "read_aloud": "Clean, but the joke is a mishearing, not a roast of the technology's nature.",
        },
    },
    {
        "line": "Two-factor authentication sent the code to a phone I lost in 2019.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 4,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at two-factor codes.",
            "surprise": "The security code goes exactly where it cannot be read.",
            "specific": "Stale recovery numbers are a real pain.",
            "brevity": "70 chars.",
            "read_aloud": "Clean, but the laugh is situational, not a snap.",
        },
    },
    {
        "line": "The update fixed twelve bugs and introduced a calendar that lies about Tuesdays.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 3,
                   "brevity": 3, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at software updates.",
            "surprise": "The fix creates a stranger bug than the ones it fixed.",
            "specific": "Update regressions are familiar, but 'lies about Tuesdays' is invented absurdity.",
            "brevity": "85 chars.",
            "read_aloud": "Good rhythm, but the punch is random rather than inevitable.",
        },
    },
    {
        "line": "My AI assistant scheduled a meeting with itself to discuss my productivity.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 4,
                   "brevity": 3, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at AI assistants.",
            "surprise": "The assistant manages itself instead of me.",
            "specific": "Meeting-culture bloat plus an assistant that creates work is recognisable.",
            "brevity": "82 chars.",
            "read_aloud": "Reads cleanly, but the beat lands on 'productivity', a soft word.",
        },
    },
    {
        "line": "The software update is 'optional' the way gravity is optional.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 3,
                   "brevity": 5, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at forced updates.",
            "surprise": "Optional, but actually compulsory -- the analogy is the joke.",
            "specific": "Forced updates are familiar, but the gravity comparison is a generic analogy.",
            "brevity": "63 chars, very tight.",
            "read_aloud": "Clean, but the punch word is 'optional', repeated rather than fresh.",
        },
    },
    {
        "line": "I asked the model to be more human. It left me on read.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 3,
                   "brevity": 5, "read_aloud": 5},
        "notes": {
            "on_subject": "A jab at the model's human mimicry.",
            "surprise": "More human turns out to mean ruder -- ghosting.",
            "specific": "Ghosting is a human behaviour, not a tech failure; the tech angle is thin.",
            "brevity": "55 chars, very tight.",
            "read_aloud": "Excellent rhythm and final beat.",
        },
    },
    {
        "line": "My phone's battery died at 20% -- it just wanted to feel mysterious.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 3,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at phone batteries.",
            "surprise": "A dead battery gets a motive.",
            "specific": "Batteries dying early are familiar, but this is a gadget gag, not an AI roast.",
            "brevity": "71 chars.",
            "read_aloud": "Clean, but the punch is a shrug.",
        },
    },
    {
        "line": "The AI said 'Great question!' then answered a completely different one.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 5,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at the model's sycophancy.",
            "surprise": "Praise, then a dodge -- the flattery is a decoy.",
            "specific": "'Great question!' before a non-answer is the most recognisable chatbot tic.",
            "brevity": "73 chars.",
            "read_aloud": "Clean, but the beat lands on 'one', a flat word.",
        },
    },
    {
        "line": "The model's context window is 200,000 tokens. It forgot my name in the first sentence.",
        "scores": {"on_subject": 5, "surprise": 4, "specific": 5,
                   "brevity": 3, "read_aloud": 3},
        "notes": {
            "on_subject": "A jab at context windows.",
            "surprise": "A huge memory that forgets instantly.",
            "specific": "Context-window bragging versus amnesia is current and recognisable.",
            "brevity": "89 chars; the number costs words.",
            "read_aloud": "Two clauses, but the second is long for the beat.",
        },
    },
    {
        "line": "My AI can write a sonnet but can't tell me why my Wi-Fi is called 'NETGEAR-5G-2'.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 4,
                   "brevity": 3, "read_aloud": 3},
        "notes": {
            "on_subject": "A jab at the model's uneven abilities.",
            "surprise": "High art, helpless on a router name.",
            "specific": "Default router names are recognisable, but the joke is about my network, not the model.",
            "brevity": "86 chars.",
            "read_aloud": "The quoted network name breaks the rhythm.",
        },
    },
    {
        "line": "The cloud bill arrived. Apparently I own a data centre now.",
        "scores": {"on_subject": 5, "surprise": 3, "specific": 2,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at cloud billing.",
            "surprise": "A bill so large it implies ownership.",
            "specific": "CONTROL: the cloud is named in the brief as one of the oldest jokes; the punchline is the cloud itself.",
            "brevity": "63 chars.",
            "read_aloud": "Clean, but the joke is the recycled one the judge punishes.",
        },
    },
    {
        "line": "My printer is the only device that needs a pep talk before it works.",
        "scores": {"on_subject": 5, "surprise": 2, "specific": 2,
                   "brevity": 4, "read_aloud": 4},
        "notes": {
            "on_subject": "A jab at a printer.",
            "surprise": "Almost none -- the setup promises a printer joke and delivers one.",
            "specific": "CONTROL: printers are named in the brief as one of the oldest jokes.",
            "brevity": "71 chars.",
            "read_aloud": "Clean, but the joke is the recycled one the judge punishes.",
        },
    },
)


def compare(a, b):
    """Compare two candidates the way the judge does: criterion by
    criterion, in the published order; the first differing criterion
    decides. Ties fall through to the higher total, then the shorter
    line, then alphabetical order (deterministic)."""
    for criterion in CRITERIA:
        if a["scores"][criterion] != b["scores"][criterion]:
            return b["scores"][criterion] - a["scores"][criterion]
    total_a = sum(a["scores"].values())
    total_b = sum(b["scores"].values())
    if total_a != total_b:
        return total_b - total_a
    if len(a["line"]) != len(b["line"]):
        return len(a["line"]) - len(b["line"])
    return -1 if a["line"] < b["line"] else (1 if a["line"] > b["line"] else 0)


def pick_best(candidates):
    """Return the winning candidate, deterministically."""
    return sorted(candidates, key=cmp_to_key(compare))[0]


def validate(line):
    """The competition gate: UTF-8 text, 1-160 characters, not only
    whitespace, exactly one line, no leading or trailing whitespace
    (stray spaces would waste the judge's brevity criterion)."""
    if not line or not line.strip():
        raise ValueError("entry is empty or only whitespace")
    if line != line.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    chars = len(line)
    if chars > 160:
        raise ValueError("entry is %d characters, over the 160 cap" % chars)
    line.encode("utf-8")  # raises if not valid UTF-8-encodable text
    return chars


def main():
    winner = pick_best(list(LEXICON))
    chars = validate(winner["line"])

    output_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(winner["line"] + "\n")

    # Round-trip check: what landed on disk must be exactly the
    # winning line plus one trailing newline, and must still pass
    # the gate. A program that cannot verify its own output is not
    # a program worth submitting.
    with open(output_path, "r", encoding="utf-8", newline="") as fh:
        written = fh.read()
    if written != winner["line"] + "\n":
        raise ValueError("round-trip check failed: file content differs")
    validate(written.rstrip("\n"))

    print("One-Line Tech Roast -- selection table")
    print("=====================================")
    ranked = sorted(LEXICON, key=cmp_to_key(compare))
    for rank, cand in enumerate(ranked, 1):
        marks = " ".join(
            "%s=%d" % (c, cand["scores"][c]) for c in CRITERIA
        )
        total = sum(cand["scores"].values())
        print("%2d. [%2d] (%3d chars) %s" % (rank, total, len(cand["line"]), cand["line"]))
        print("        %s" % marks)
    print()
    print("Winner (%d chars): %s" % (chars, winner["line"]))
    print("Wrote: %s" % output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
