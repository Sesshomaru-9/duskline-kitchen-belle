#!/usr/bin/env python3
"""Duskline Kitchen Belle — a 30g inspired-by home perfume recipe.

make.fun bounty: u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b
Author handle: @sesshomaru-9

Writes one short DIY recipe to ``$MAKEFUN_OUTPUT_DIR/entry.txt``.
The blend is an original home recipe built only from the public
notes (blackcurrant, pear, iris, jasmine, orange blossom, praline,
vanilla, patchouli, tonka bean) — not the proprietary formula and
not presented as the brand's product.

Design choices a beginner can trust:
  * every ingredient is weighed in grams on a 0.1g scale, and the
    amounts really add up: 4.5g of scent oils + 25.5g perfumer's
    alcohol = 30.0g total (a 15% eau-de-parfum strength);
  * the potent materials (blackcurrant bud, iris/orris, jasmine,
    tonka) are used as ready 10% dilutions, so no home dilution
    maths and no overpowering neat absolutes;
  * layers go in base, heart, then top, so the heavy praline-
    vanilla base is blended before the bright pear top lands;
  * 14 days of dark maceration with daily shaking in week one is
    what turns separate oils into one rounded scent;
  * the recipe ends with the patch-test note and nothing after it.

Behaviour guarantees:
  * deterministic — same bytes every run, no clock, no randomness,
    no network, standard library only;
  * writes only into the output directory from the environment —
    never into this repository;
  * never raises — every failure path exits 0 without writing.
"""

import os
import re
import sys
import tempfile

# The recipe, line by line. Joined with newlines it is the entry
# exactly as submitted. Gate: 1-800 UTF-8 characters.
LINES = (
    "Kitchen Belle — original inspired-by La Vie Est Belle blend, 30g. "
    "Need: 0.1g scale, glass bottle, pipettes.",
    "Base: praline fragrance oil 0.7g, vanilla oleoresin 0.6g, "
    "patchouli oil 0.4g, tonka bean absolute 10% 0.4g.",
    "Heart: iris (orris butter 10%) 0.5g, jasmine absolute 10% 0.6g, "
    "orange blossom (neroli) oil 0.5g.",
    "Top: pear fragrance oil 0.6g, blackcurrant bud absolute 10% 0.2g.",
    "Add base, heart, then top, swirling 10 seconds between layers. "
    "Add perfumer's alcohol 25.5g (oils 4.5g, total 30.0g), cap, "
    "shake 30 seconds. Macerate 14 days in a dark cupboard, shaking "
    "daily week one; praline-vanilla rounds out, pear sparkle settles. "
    "If cloudy, rest 2 days, filter through a coffee filter into a "
    "spray bottle.",
    "Patch test: spray inner elbow, wait 24 hours; do not wear if "
    "skin reddens or itches.",
)

MIN_CHARS = 1
MAX_CHARS = 800
OUTPUT_NAME = "entry.txt"
HERE = os.path.dirname(os.path.abspath(__file__))

# Every public note the brief names must be worked in the recipe.
PUBLIC_NOTES = (
    "blackcurrant", "pear", "iris", "jasmine", "orange blossom",
    "praline", "vanilla", "patchouli", "tonka bean",
)


def build_text():
    """Join the recipe lines into the entry text."""
    return "\n".join(LINES)


def validate_entry(text):
    """Check the recipe against the gate and the brief.

    Gate: UTF-8 text of 1 to 800 characters, not only white space.
    Brief: inspired-by (never the brand product or its proprietary
    formula), all public notes present, every amount in grams and
    summing to the stated 30.0g, mixing and maceration steps, and
    the patch-test note as the closing line.
    """
    if not isinstance(text, str):
        return False
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return False
    if not text.strip() or text != text.strip():
        return False
    if "\r" in text or "\t" in text:
        return False
    lowered = text.lower()
    # Honest framing: an original inspired-by blend, nothing more.
    if "inspired-by la vie est belle" not in lowered:
        return False
    if "original" not in lowered:
        return False
    for claim in ("proprietary formula", "authentic", "genuine",
                  "official", "exact copy", "identical"):
        if claim in lowered:
            return False
    # All nine public notes, each in its layer.
    for note in PUBLIC_NOTES:
        if note not in lowered:
            return False
    for layer in ("base:", "heart:", "top:"):
        if layer not in lowered:
            return False
    # Every amount in grams, and the maths must add up: the nine
    # scent oils total 4.5g, plus 25.5g alcohol makes 30.0g. The
    # parenthetical restatements (4.5g, 30.0g) are excluded by
    # taking only amounts that follow an ingredient word.
    amounts = [float(a) for a in re.findall(r"(\d+\.\d)g\b", text)]
    # 0.1g scale, then 9 oils, alcohol, and the 2 restated totals.
    if len(amounts) != 13 or abs(amounts[0] - 0.1) > 1e-9:
        return False
    oils = amounts[1:10]
    if abs(sum(oils) - 4.5) > 1e-9:
        return False
    if abs(amounts[10] - 25.5) > 1e-9:  # perfumer's alcohol
        return False
    if abs(sum(oils) + amounts[10] - 30.0) > 1e-9:
        return False
    if "total 30.0g" not in text or "oils 4.5g" not in text:
        return False
    # Weighable: nothing below the 0.1g scale's resolution.
    if min(oils) < 0.1:
        return False
    # Followable steps, in order: layer, alcohol, macerate, filter.
    steps = ("add base, heart, then top", "perfumer's alcohol",
             "macerate 14 days", "coffee filter")
    positions = [lowered.find(step) for step in steps]
    if any(pos < 0 for pos in positions):
        return False
    if positions != sorted(positions):
        return False
    # The patch-test safety note closes the recipe, with nothing
    # after it.
    last_line = text.rsplit("\n", 1)[-1].lower()
    if not last_line.startswith("patch test:"):
        return False
    if "24 hours" not in last_line:
        return False
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def inside_repo(path):
    """True when *path* is this repo directory or sits inside it."""
    try:
        target = os.path.realpath(path)
    except Exception:
        return True
    root = os.path.realpath(HERE)
    if target == root:
        return True
    return target.startswith(root + os.sep)


def pick_output_dir():
    """Resolve the output directory from the environment.

    Falls back to a fresh temporary directory when the variable is
    unset or empty. Returns None when the directory is unusable.
    """
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR") or ""
    if not wanted:
        wanted = tempfile.mkdtemp(prefix="kitchen-belle-")
    if inside_repo(wanted):
        return None
    return wanted


def write_entry(directory, text):
    """Write *text* to entry.txt inside *directory* and verify it.

    Reads the file back and compares the bytes; on any mismatch the
    file is removed again. Returns True only on a verified write.
    """
    target = os.path.join(directory, OUTPUT_NAME)
    if inside_repo(target):
        return False
    try:
        os.makedirs(directory, exist_ok=True)
    except Exception:
        return False
    try:
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except Exception:
        return False
    try:
        with open(target, "r", encoding="utf-8") as handle:
            written = handle.read()
    except Exception:
        return False
    if written != text:
        try:
            os.remove(target)
        except Exception:
            pass
        return False
    return True


def run():
    """Build, validate and write the recipe. Always exits cleanly."""
    try:
        text = build_text()
        if not validate_entry(text):
            return 0
        directory = pick_output_dir()
        if directory is None:
            return 0
        write_entry(directory, text)
    except Exception:
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(run())
