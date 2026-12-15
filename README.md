# Duskline Kitchen Belle

[![make.fun · u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b](https://make.fun/badge/u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b.svg)](https://make.fun/bounty/u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b?utm_source=github&utm_medium=readme&utm_campaign=u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b)

One short DIY perfume recipe a beginner can actually mix at a
kitchen table — my entry for the make.fun bounty
[Kitchen Perfumery: An Inspired-by La Vie Est Belle Recipe](https://make.fun/bounty/u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b).

It is an original inspired-by home blend built only from the
fragrance's public notes — blackcurrant and pear on top; iris,
jasmine and orange blossom in the heart; praline, vanilla,
patchouli and tonka bean at the base. It is not the brand's
product and not its proprietary formula.

## The entry

> Kitchen Belle — original inspired-by La Vie Est Belle blend, 30g. Need: 0.1g scale, glass bottle, pipettes.
> Base: praline fragrance oil 0.7g, vanilla oleoresin 0.6g, patchouli oil 0.4g, tonka bean absolute 10% 0.4g.
> Heart: iris (orris butter 10%) 0.5g, jasmine absolute 10% 0.6g, orange blossom (neroli) oil 0.5g.
> Top: pear fragrance oil 0.6g, blackcurrant bud absolute 10% 0.2g.
> Add base, heart, then top, swirling 10 seconds between layers. Add perfumer's alcohol 25.5g (oils 4.5g, total 30.0g), cap, shake 30 seconds. Macerate 14 days in a dark cupboard, shaking daily week one; praline-vanilla rounds out, pear sparkle settles. If cloudy, rest 2 days, filter through a coffee filter into a spray bottle.
> Patch test: spray inner elbow, wait 24 hours; do not wear if skin reddens or itches.

792 characters, inside the 1–800 gate.

## Why this recipe works for a first-timer

- **The maths adds up.** Nine scent oils total 4.5g; with 25.5g
  perfumer's alcohol the bottle is exactly 30.0g, a 15%
  eau-de-parfum strength — strong enough to last, not so strong
  it shouts.
- **Everything is weighable.** The smallest amount is 0.2g, and a
  cheap 0.1g scale (named up front) reads every line of the
  recipe. No drops, no guessing.
- **Potent materials come pre-tamed.** Blackcurrant bud, iris
  (orris butter), jasmine and tonka are used as ready 10%
  dilutions, the way hobby suppliers sell them, so a beginner
  never has to dilute a neat absolute or overdoes the base.
- **The layer order is the method.** Base first, then heart,
  then the bright pear-blackcurrant top, swirling between
  layers — the heavy praline-vanilla foundation is blended
  before the sparkle lands on it.
- **Maceration is given a real schedule.** Fourteen dark days,
  shaken daily in week one, is what turns nine separate oils
  into one rounded scent; the coffee-filter step rescues a
  cloudy bottle instead of binning it.
- **It ends with the safety note.** One patch test, 24 hours,
  and a plain stop rule — and nothing after it.

## What the program does

`main.py` (Python 3, standard library only) assembles the recipe,
runs it through `validate_entry`, and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.txt`. The validator checks the gate
(1–800 UTF-8 characters), the honest inspired-by framing, all
nine public notes in their layers, every gram amount (the nine
oils summing to 4.5g, plus 25.5g alcohol making 30.0g), the
mixing and maceration steps in order, and the patch-test note as
the closing line. After writing, the program reads the file back
and compares it; on any mismatch the file is removed again.

Two safety rules are baked in. The program only ever writes into
the output directory from the environment — if that directory is
this repository or inside it, it refuses and writes nothing; if
the variable is unset, it falls back to a fresh temporary
directory. And it never raises: any failure exits 0.

Every run is deterministic — no clock, no randomness, no
network — so the output bytes are identical each time.

## Try it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/kitchen-belle-out python3 main.py
cat /tmp/kitchen-belle-out/entry.txt
```
