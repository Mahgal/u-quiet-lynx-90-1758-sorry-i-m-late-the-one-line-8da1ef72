"""Sorry I'm late: the one-line excuse contest.

Gate: /output/entry.txt, UTF-8, 1..160 characters, one line.
The judge ranks the line that lands the biggest laugh
while still reading like an excuse a person would really
send. No links, no handles, no personal details.

The winner is the excuse everyone has secretly lived:
the reply was read, the perfect answer was composed in
the shower -- where all perfect answers live -- and then
it was sent telepathically, with the sender genuinely
waiting for a confirmation that could never come. The
shower detail makes it believable; the telepathy makes
it funny; waiting for confirmation is the confession
that it was not a one-off.

Candidates are scored on those beats and the winner is
written deterministically. --selftest audits the gate,
the beat order, and that the winner beats the pool.
"""

import os
import sys

LIMIT = 160

CANDIDATES = [
    (
        "Sorry for the late reply: I read it, composed "
        "a perfect three-sentence answer in the shower, "
        "then sent it "
        "telepathically and waited for your confirmation."
    ),
    (
        "Sorry, I typed 'haha yes' in my head so "
        "convincingly that my phone assumed we were "
        "done here."
    ),
    (
        "I saw your message, panicked about the perfect "
        "reply, and took three days to produce this "
        "masterpiece."
    ),
    (
        "Apologies: my brain marked this as answered "
        "during a dream and refused to reopen the case."
    ),
    (
        "Sorry for the delay, I was waiting for a "
        "better version of me to reply, and she never "
        "showed up."
    ),
]

# (needle, weight, why it earns its place)
BEATS = [
    ("Sorry for the late reply", 4, "reads like a real excuse sent"),
    ("perfect three-sentence answer in the shower", 6,
     "the believable detail everyone recognises"),
    ("sent it telepathically", 6, "the laugh: delivery by mind"),
    ("waited for your confirmation", 5,
     "the confession that sells the bit"),
]


def score(line):
    points = 0
    for needle, weight, _why in BEATS:
        if needle in line:
            points += weight
    if len(line) > LIMIT or "\n" in line or "  " in line:
        points -= 100
    if line.endswith("your confirmation."):
        points += 3
    return points


def choose():
    ranked = sorted(
        enumerate(CANDIDATES),
        key=lambda pair: (-score(pair[1]), pair[0]),
    )
    return CANDIDATES[ranked[0][0]]


TEXT = choose()


def audit(text):
    problems = []
    if not 1 <= len(text) <= LIMIT:
        problems.append(f"length {len(text)} outside 1..{LIMIT}")
    if text != text.strip() or "\n" in text or "  " in text:
        problems.append("not one clean line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not valid UTF-8")
    for needle, _weight, _why in BEATS:
        if needle not in text:
            problems.append(f"missing beat: {needle}")
    if score(text) < max(score(c) for c in CANDIDATES):
        problems.append("chosen line is not the pool winner")
    positions = [text.find(needle) for needle, _w, _y in BEATS]
    if positions != sorted(positions):
        problems.append(f"beats out of order: {positions}")
    if len(text.encode("utf-8")) > LIMIT:
        problems.append("UTF-8 byte length over the cap")
    return problems


def output_path():
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def main(argv):
    if "--selftest" in argv:
        problems = audit(TEXT)
        assert not problems, problems
        print(f"selftest ok ({len(TEXT)}/{LIMIT} chars, "
              f"score {score(TEXT)})")
        return 0
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
