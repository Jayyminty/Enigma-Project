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
