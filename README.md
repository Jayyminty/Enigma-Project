# Enigma Project

A simplified Enigma I simulator in Python (Phase 1), with a Bombe-inspired
analysis tool to be added in Phase 2.

## Phase 1: Enigma simulator

Simplifications: rotors I/II/III, reflector B, plugboard of up to 10 pairs,
double-stepping, and all ring settings fixed at A. Only the letters A-Z are
encrypted; spaces, digits and punctuation are ignored.

Signal path for each letter: rotors step first, then
plugboard -> right -> middle -> left -> reflector -> left -> middle -> right -> plugboard.

### Files

- `enigma_starter_simplified.py` - the simulator (Plugboard, Rotor, Reflector, EnigmaMachine)
- `enigma.py` - command-line entry point
- `test_enigma_public_simplified.py` - public tests from the instructor
- `test_enigma_student.py` - my own tests (10 tests, including invalid input)

### Run

    python3 enigma.py

Example: starting windows `AAA`, no plugboard, message `HELLOWORLD`
gives `ILBDAAMTAZ` with final windows `AAK`. Decrypting is the same procedure
on a fresh machine with identical settings.

### Test

    python3 -m unittest -v test_enigma_public_simplified
    python3 -m unittest -v test_enigma_student
    python3 -m doctest enigma_starter_simplified.py

## Phase 2: Bombe-inspired cryptanalysis

`bombe_starter_simplified.py` imports the completed Phase 1 module
`enigma_starter_simplified.py`. It finds crib alignments, builds a crib menu,
searches rotor settings with the plugboard disabled, propagates plugboard
constraints for a guessed partner, and verifies full candidates.
It is a teaching model, not an accurate Bombe emulation; a stop is a
hypothesis, not a proven key.

- `phase2_intercepts_simplified.txt` - the two classroom intercepts
- `test_bombe_public_simplified.py` - public tests
- `test_bombe_student.py` - my own tests (9 tests)
- `REPORT_PHASE2.md` - short report of the results

    python3 -m unittest -v test_bombe_public_simplified
    python3 -m unittest -v test_bombe_student
    python3 -m doctest bombe_starter_simplified.py
    python3 bombe_starter_simplified.py
