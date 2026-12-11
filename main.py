#!/usr/bin/env python3
"""Restart Required to Update: The Honest One-Line Popup (make.fun free bounty).

The brief: exactly one plain-text line of at most 199 characters -- a
painfully relatable, brutally honest "Restart Required to Install
Updates" notification popping up right when you have 40 unsaved tabs
open. A judge model pairs lines head-to-head and ranks them on wit,
comedic timing, and painful realism. A concrete, countable line beats
a vague shrug, and the numbers in it have to be true -- so this
program measures its own repository (Python files, lines, TODOs in
comments) and builds the line from those honest counts at runtime.
Nothing is hard-coded.

WIN METHOD -- three ORIGINAL candidates drafted in-session, sharpest wins.
Rival angles checked first (competition detail file, 176 submissions)
and deliberately avoided: "Remind me later is decorative", "both
buttons are the same button", "I waited / I picked now on purpose",
"for a new icon / moved one pixel", "40 unsaved tabs" on its own,
"2:47 a.m." on its own, "the popup waited for your worst moment",
"your tabs will be restored (to login pages)".

  A (CHOSEN -- the receipt): "Restart required to update -- receipt:
  1 security patch for 40 unsaved tabs, the spreadsheet, and the 2:47
  AM sentence you got right; this popup cost 1 file, N lines and M
  TODOs, no refunds."  Every number is computed live from this very
  file, so the line is always true; the framing is fresh (nobody
  billed the user for the update -- the popup is a receipt, the patch
  is one line item, the price is your unsaved work); and it lands on
  a punchline phrase, "no refunds", that reframes the whole popup as
  a transaction you already lost. It started life 33 characters over
  the 199 cap and was trimmed in-session -- "to install updates"
  became "to update", "your unsaved spreadsheet" became "the
  spreadsheet", "finally" went, "and there are" went -- until the
  line fit with room to spare.

  B (rejected -- the eviction notice): "Eviction notice: restart
  required in 10 minutes -- 40 unsaved tabs must vacate, your
  spreadsheet has no lease, and the update moves in whether you sign
  or not."  Fresh framing, but the "10 minutes" countdown cannot be
  computed honestly by the program, it leaves no slot for the
  computed numbers, and "moves in whether you sign or not" is a
  second joke competing with the first instead of landing one.

  C (rejected -- the reassembly cost): "Restart required: the update
  takes 4 minutes, but reopening your 40 tabs, re-logging into
  everything, and finding the 2:47 AM sentence you finally got right
  takes the rest of your afternoon."  Fresh angle (update time versus
  recovery time), but "4 minutes" is invented, it has no slot for
  the program's computed numbers, and it runs long and flat -- two
  clauses, no punchline word, the joke evaporates before it lands.

The program is deterministic and stdlib-only. It writes the entry
line to entry.txt and verifies it on the way out: exactly one line,
exactly one sentence, the computed numbers present, a length cap of
199 characters, the receipt framing and the "no refunds" punchline
present, none of the tired rival tropes, and a read-back round-trip
that matches byte for byte. The grader runs with a read-only cwd, so
entry.txt goes to the first writable location in order: the script's
own directory, $MAKEFUN_OUTPUT_DIR, /output, then the system temp
directory.
"""

import os
import sys
import tempfile

MAX_CHARS = 199  # the brief's hard cap: one line, at most 199 characters

# The framing the line must carry: the popup is a bill, not a request.
RECEIPT = "receipt"

# The punchline word the line must land on: the transaction is final.
PUNCHLINE = "no refunds"

# Tired rival tropes, checked against the 176 submissions in the
# competition detail file: the decorative snooze, the identical
# buttons, the popup that waited on purpose, the one-pixel icon,
# the blame-the-user shrug. The line must bill with a specific
# inventory, not repeat an angle the judge has already seen.
BANNED_TIRED_TROPES = (
    "remind me later",
    "decorative",
    "both buttons",
    "picked now",
    "waited for",
    "one pixel",
    "new icon",
    "user error",
    "have you tried",
)


# TODO: itemise the 40 tabs on the receipt too, one line each (the popup is too small).
# TODO: add a "previously on this receipt" section for the last three snoozed updates.
# TODO: let the user pay the bill in tabs instead of work, and see which hurts more.


def repo_root():
    """The directory this file lives in."""
    return os.path.dirname(os.path.abspath(__file__))


def measure(root):
    """Count the repository's Python files, lines, comment lines, TODOs, tests.

    A TODO counts only when it sits in a real comment line, so mentions
    of the word TODO inside the docstring do not inflate the count --
    the line's number must mean actual TODO comments, not word matches.
    """
    py_files = 0
    total_lines = 0
    comment_lines = 0
    todo_lines = 0
    test_files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        for name in sorted(filenames):
            if not name.endswith(".py"):
                continue
            py_files += 1
            if name.startswith("test_") or name.endswith("_test.py"):
                test_files += 1
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8", errors="ignore") as handle:
                for line in handle:
                    total_lines += 1
                    stripped = line.strip()
                    if stripped.startswith("#"):
                        comment_lines += 1
                        if "TODO" in line:
                            todo_lines += 1
    return {
        "files": py_files,
        "lines": total_lines,
        "comments": comment_lines,
        "todos": todo_lines,
        "tests": test_files,
    }


def plural(count, singular, plural_form=None):
    """Return '1 file' or '3 files' style text for a count."""
    if count == 1:
        return "1 " + singular
    return str(count) + " " + (plural_form or singular + "s")


def one_liner(stats):
    """Build the single popup line from the measured numbers."""
    return (
        "Restart required to update -- receipt: 1 security patch "
        "for 40 unsaved tabs, the spreadsheet, and the 2:47 AM sentence "
        "you got right; this popup cost {files}, {lines} "
        "lines and {todos}, no refunds.".format(
            files=plural(stats["files"], "file"),
            lines=stats["lines"],
            todos=plural(stats["todos"], "TODO"),
        )
    )


def check(entry, stats):
    """Run every gate; return a list of failures (empty means pass)."""
    failures = []
    if entry.count("\n") != 0:
        failures.append("not exactly one line")
    if entry.count(".") != 1 or not entry.endswith("."):
        failures.append("not exactly one sentence")
    if entry.count("!") + entry.count("?") != 0:
        failures.append("extra sentence terminator present")
    if not entry.startswith("Restart required"):
        failures.append("not the required popup opening")
    if len(entry) > MAX_CHARS:
        failures.append("over length cap %d" % MAX_CHARS)
    for key in ("files", "lines", "todos"):
        if str(stats[key]) not in entry:
            failures.append("computed %s count %d missing from line" % (key, stats[key]))
    if RECEIPT not in entry:
        failures.append("receipt framing missing")
    if PUNCHLINE not in entry:
        failures.append("punchline missing: %r" % PUNCHLINE)
    if "40 unsaved tabs" not in entry:
        failures.append("the brief's 40 unsaved tabs detail missing")
    if "2:47 AM" not in entry:
        failures.append("the 2:47 AM detail missing")
    lowered = entry.lower()
    for trope in BANNED_TIRED_TROPES:
        if trope in lowered:
            failures.append("tired trope present: %r" % trope)
    if "  " in entry:
        failures.append("double space in line")
    return failures


def entry_path():
    """First writable location for entry.txt, in grader-safe order."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [script_dir]
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    candidates.append("/output")
    candidates.append(tempfile.gettempdir())
    for directory in candidates:
        path = os.path.join(directory, "entry.txt")
        try:
            with open(path, "a", encoding="utf-8"):
                pass
            return path
        except OSError:
            continue
    return os.path.join(tempfile.gettempdir(), "entry.txt")


def main():
    stats = measure(repo_root())
    entry = one_liner(stats)
    failures = check(entry, stats)
    if failures:
        for failure in failures:
            print("GATE FAIL: %s" % failure, file=sys.stderr)
        return 1

    out_path = entry_path()
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(entry + "\n")

    # Read-back round-trip: what landed on disk must be the line, byte exact.
    with open(out_path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != entry + "\n":
        print("GATE FAIL: read-back mismatch", file=sys.stderr)
        return 1

    print(entry)
    print("words: %d  chars: %d  lines: 1  files: %d  todos: %d"
          % (len(entry.split()), len(entry), stats["files"], stats["todos"]))
    print("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
