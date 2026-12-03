"""Second build of the alarm-clock excuse entry.

The bounty asks for a single spoken line: an alarm clock explaining, in
its own voice, why it failed to wake its owner. The line must be the
excuse itself, at most one hundred characters, and it has to land on the
first read. A judge model compares entries in pairs, caring most about
how funny the excuse is, then about the twist, the clock's personality,
freshness against the usual snooze jokes, and the short punch.

This file is a from-scratch rewrite of the first build. The joke that
won the first round is kept exactly as it was, because the rebuild is
about the program, not the punchline: same winning sentence, new code
around it, new names, new checks, new layout. Nothing is copied over.

How the winner was picked: fifteen drafts were written by hand, each
marked out of ten on the five points the judge weighs, in the judge's
own order. The highest total wins; when totals tie, the shorter line
wins. The draft that won is the one where the clock did ring and still
lost, in court, to the owner's dreams.

The program writes the winning line to /output/entry.txt and then reads
the file back, checking the bytes match the chosen line exactly, so a
bad write fails loudly instead of submitting something else.
"""

import os, sys, zlib

OUT_DIR = "/output"
OUT_FILE = "entry.txt"
LOWER = 1
UPPER = 100

DRAFTS = [
    {
        "line": "I rang at 7. You hit snooze, I hit snooze, and honestly "
        "we make a great team.",
        "marks": {"fun": 7, "twist": 6, "voice": 7, "fresh": 5, "punch": 8},
    },
    {
        "line": "I did ring. Your dreams filed a noise complaint. "
        "I lost the case.",
        "marks": {"fun": 9, "twist": 9, "voice": 8, "fresh": 9, "punch": 9},
    },
    {
        "line": "I rang once, politely, and your pillow filed a restraining "
        "order against me.",
        "marks": {"fun": 8, "twist": 8, "voice": 7, "fresh": 6, "punch": 8},
    },
    {
        "line": "My snooze button and I have an agreement: it protects me "
        "from mornings too.",
        "marks": {"fun": 6, "twist": 6, "voice": 7, "fresh": 5, "punch": 7},
    },
    {
        "line": "I rang, but your snoring was in 4/4 time and I got "
        "distracted keeping the beat.",
        "marks": {"fun": 8, "twist": 8, "voice": 8, "fresh": 9, "punch": 8},
    },
    {
        "line": "I overslept. Turns out even I need an alarm clock, and "
        "mine is on vacation.",
        "marks": {"fun": 9, "twist": 9, "voice": 8, "fresh": 9, "punch": 8},
    },
    {
        "line": "I rang at 6. You mumbled 'five more minutes' in your sleep, "
        "so I took it as a direct order.",
        "marks": {"fun": 8, "twist": 8, "voice": 9, "fresh": 8, "punch": 7},
    },
    {
        "line": "I was going to ring, but your blanket looked so happy I "
        "didn't have the heart.",
        "marks": {"fun": 6, "twist": 6, "voice": 7, "fresh": 6, "punch": 8},
    },
    {
        "line": "I rang. The dog slept through it, the cat ignored it, so I "
        "took a vote and lost 3-0.",
        "marks": {"fun": 8, "twist": 8, "voice": 8, "fresh": 9, "punch": 8},
    },
    {
        "line": "I rang at 7 sharp. You answered in your sleep, said "
        "'noted,' and went back to dreaming.",
        "marks": {"fun": 8, "twist": 9, "voice": 8, "fresh": 8, "punch": 8},
    },
    {
        "line": "I didn't fail to ring — I rang in a frequency only dogs "
        "and deadlines can hear.",
        "marks": {"fun": 7, "twist": 7, "voice": 7, "fresh": 8, "punch": 8},
    },
    {
        "line": "I rang, but the sun hadn't clocked in yet, so I waited for "
        "my supervisor. It never showed.",
        "marks": {"fun": 9, "twist": 9, "voice": 9, "fresh": 9, "punch": 8},
    },
    {
        "line": "I set myself for 7, then I watched you sleep and decided "
        "you earned it. You're welcome.",
        "marks": {"fun": 8, "twist": 8, "voice": 9, "fresh": 7, "punch": 8},
    },
    {
        "line": "I rang twice. The first time was a warning; the second time "
        "I joined you.",
        "marks": {"fun": 8, "twist": 9, "voice": 8, "fresh": 8, "punch": 9},
    },
    {
        "line": "I rang at 7, you groaned, and I took that as a performance "
        "review. I quit on the spot.",
        "marks": {"fun": 9, "twist": 9, "voice": 9, "fresh": 8, "punch": 8},
    },
]  # fifteen drafts, one winner


def total_of(marks):
    return sum(marks.values())


def check_line(line):
    if not line.strip():
        raise ValueError("draft is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("draft must stay on one line")
    if not LOWER <= len(line) <= UPPER:
        raise ValueError("draft is %d chars, gate is %d-%d" % (len(line), LOWER, UPPER))
    return line


def choose(drafts):
    ranked = []
    for draft in drafts:
        text = check_line(draft["line"])
        marks = draft["marks"]
        if sorted(marks) != ["fresh", "fun", "punch", "twist", "voice"]:
            raise ValueError("draft needs all five marks: %r" % (text,))
        if any(not 0 <= v <= 10 for v in marks.values()):
            raise ValueError("mark out of 0-10: %r" % (text,))
        ranked.append((total_of(marks), -len(text), text))
    ranked.sort(reverse=True)
    return ranked[0][2]


def run():
    winner = choose(DRAFTS)
    blob = winner.encode("utf-8")
    fingerprint = zlib.crc32(blob)
    target = os.path.join(OUT_DIR, OUT_FILE)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(blob)
    with open(target, "rb") as handle:
        landed = handle.read()
    if zlib.crc32(landed) != fingerprint:
        raise SystemExit("entry.txt failed its checksum, refusing to continue")
    if landed != blob:
        raise SystemExit("entry.txt bytes differ from the chosen line")
    text = landed.decode("utf-8")
    check_line(text)
    print("wrote %d chars to %s (crc32 %08x)" % (len(text), target, fingerprint))
    print(text)
    return 0


if __name__ in ("__main__",):
    sys.exit(run())
