# Phase 2 Report: Breaking the simplified Enigma

All results come from the Phase 1 simulator (rings fixed at A) and the
Bombe-inspired code in `bombe_starter_simplified.py`. This is a classroom
teaching model, not an accurate model of the Turing-Welchman Bombe.

## Case A (no plugboard)

- Ciphertext `CLLRHUOGSYSDBJNMEBPBEVSGHYBSB`, crib `WETTERVORHERSAGE`, order I-II-III.
- The ciphertext has 29 letters and the crib 16, so there are 14 possible offsets.
  The no-self-encryption rule leaves 8: `[0, 2, 3, 4, 7, 8, 11, 13]`.
- Searching all 26^3 = 17,576 windows at offset 0 (about 1 second) gives exactly one match: **MCK**.
- Searching every allowed offset gives the same single match (MCK, offset 0).
  Searching all 6 rotor orders also gives only this match.
- Decrypting the full message with MCK gives `WETTERVORHERSAGEFOLGTAMMORGEN`,
  so the crib is confirmed and the rest of the text is readable German.

## Case B (unknown plugboard)

- Ciphertext `PBFOFEPATRCLANWUMDYLLECSCMBTU`, same crib, offset 0, windows AAA / PRA / ZZZ.
- Menu: 16 edges. Highest-degree letter is **E** (degree 5), used as the test letter.
- For each window all 26 partners for E were tried (78 hypotheses). AAA: 0 survive,
  ZZZ: 0 survive, **PRA: 1 survives** (E<->N).
- Surviving partial stop: pairs `AT`, `EN`, `RS`; fixed letters B, C, F, H, L, O, U;
  13 of 16 menu edges checked, 3 unchecked (indices 0, 6, 14: W-P, V-P, G-W).
- Trying `AT EN RS` as the complete plugboard with CandidateChecker gives
  `WETTERVORHERSAGEFOLGTAMMORGEN`, so here the partial stop happened to be a full key.

## Why a stop is only a hypothesis

- The propagation only follows edges connected to the test letter; unchecked edges
  (3 in Case B) are never tested, so a stop is a necessary local consistency check,
  not proof of a full plugboard.
- A short crib can match many wrong keys (see `test_05` and `test_06`: a 2-letter
  crib matches many windows, and a wrong window can still match the crib).
  That is why a candidate is verified by decrypting the whole message with full pairs.
- Letters that do not appear in the menu stay unknown; CandidateChecker assumes
  they are unplugged, which must be checked on the decrypted text.

## Tests

`test_bombe_public_simplified.py`: 8 public tests. `test_bombe_student.py`: 9 of my
own tests (invalid crib, contradiction, too many pairs, nonunique candidates,
false positive, both intercepts, input validation).
