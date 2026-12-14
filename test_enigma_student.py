"""My own tests for the simplified Enigma simulator (all rings fixed at A).

Run:  python3 -m unittest -v test_enigma_student
"""
import unittest

from enigma_starter_simplified import (
    ALPHABET,
    REFLECTOR_B,
    ROTOR_SPECS,
    Plugboard,
    Reflector,
    Rotor,
    make_machine,
)


class TestEnigmaStudent(unittest.TestCase):

    def test_01_plugboard_rejects_bad_pairs(self):
        """Invalid plugboard input: overlap, self-pair, bad length, too many pairs."""
        with self.assertRaises(ValueError):
            Plugboard(("AB", "BC"))          # B used twice
        with self.assertRaises(ValueError):
            Plugboard(("AA",))               # a letter paired with itself
        with self.assertRaises(ValueError):
            Plugboard(("ABC",))              # not two letters
        with self.assertRaises(ValueError):
            Plugboard(("A1",))               # not a letter
        too_many = ("AB", "CD", "EF", "GH", "IJ", "KL", "MN", "OP", "QR", "ST", "UV")
        with self.assertRaises(ValueError):
            Plugboard(too_many)              # 11 pairs

    def test_02_plugboard_pairs_are_normalized_and_immutable(self):
        """Pairs are uppercase, sorted, and returned as a tuple (cannot be edited)."""
        board = Plugboard(("ba", "dc"))
        self.assertEqual(board.pairs, ("AB", "CD"))
        self.assertIsInstance(board.pairs, tuple)
        self.assertEqual([board.swap(i) for i in range(5)], [1, 0, 3, 2, 4])

    def test_03_rotor_position_validation(self):
        """Rotor window accepts A-Z (any case) and rejects everything else."""
        rotor = Rotor("I", *ROTOR_SPECS["I"])
        rotor.position = "q"
        self.assertEqual(rotor.position, "Q")
        for bad in ("", "AB", "?", "1", 5, None):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    rotor.position = bad
        self.assertEqual(rotor.position, "Q")   # failed assignments change nothing

    def test_04_rotor_notch_and_wraparound(self):
        """Notch is detected only at its window letter; Z wraps to A."""
        rotor = Rotor("III", *ROTOR_SPECS["III"], position="U")
        self.assertFalse(rotor.at_notch)
        rotor.advance()
        self.assertEqual(rotor.position, "V")
        self.assertTrue(rotor.at_notch)
        rotor.position = "Z"
        rotor.advance()
        self.assertEqual(rotor.position, "A")

    def test_05_reflector_rejects_non_reciprocal_wiring(self):
        """A reflector may not map a contact to itself or be non-reciprocal."""
        with self.assertRaises(ValueError):
            Reflector(ALPHABET)                          # every letter maps to itself
        shifted = ALPHABET[1:] + ALPHABET[0]             # valid permutation, not reciprocal
        with self.assertRaises(ValueError):
            Reflector(shifted)
        with self.assertRaises(ValueError):
            Reflector("A" * 26)                          # not a permutation
        Reflector(REFLECTOR_B)                           # the real wiring is accepted

    def test_06_double_step_sequence_and_left_rotor(self):
        """Middle rotor double-steps, and the left rotor moves when middle is at its notch."""
        machine = make_machine(positions="ADU")
        seen = []
        for _ in range(4):
            machine.encipher_letter("A")
            seen.append(machine.positions)
        self.assertEqual(seen, ["ADV", "AEW", "BFX", "BFY"])

    def test_07_nonletters_are_ignored_without_stepping(self):
        """Spaces, digits and punctuation are dropped and do not advance rotors."""
        machine = make_machine()
        self.assertEqual(machine.process_text("  123 !?-"), "")
        self.assertEqual(machine.positions, "AAA")
        self.assertEqual(make_machine().process_text("hello, world!"),
                         make_machine().process_text("HELLOWORLD"))

    def test_08_no_letter_encrypts_to_itself(self):
        """Enigma never maps a letter to itself, even with a plugboard."""
        machine = make_machine(positions="MCK", pairs=("AB", "CD", "EF"))
        for letter in ALPHABET * 3:
            with self.subTest(letter=letter):
                self.assertNotEqual(machine.encipher_letter(letter), letter)

    def test_09_round_trip_with_plugboard_and_other_order(self):
        """A fresh machine with identical settings decrypts; a reused one does not."""
        settings = dict(positions="MCK", pairs=("AB", "CD", "EF"), order=("III", "I", "II"))
        ciphertext = make_machine(**settings).process_text("ATTACKATDAWN")
        self.assertEqual(make_machine(**settings).process_text(ciphertext), "ATTACKATDAWN")
        used = make_machine(**settings)
        used.process_text("ATTACKATDAWN")
        self.assertNotEqual(used.process_text(ciphertext), "ATTACKATDAWN")

    def test_10_set_positions_is_atomic_and_machine_rejects_duplicates(self):
        """Bad window input changes nothing; the same rotor type cannot be used twice."""
        machine = make_machine(positions="ADU")
        with self.assertRaises(ValueError):
            machine.set_positions("A?A")
        self.assertEqual(machine.positions, "ADU")
        machine.set_positions("zzz")
        self.assertEqual(machine.positions, "ZZZ")
        with self.assertRaises(ValueError):
            make_machine(order=("I", "I", "II"))


if __name__ == "__main__":
    unittest.main()
