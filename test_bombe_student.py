"""My own tests for Phase 2 (Bombe-inspired cryptanalysis).

Run:  python3 -m unittest -v test_bombe_student
"""
import unittest

from bombe_starter_simplified import (
    BombeSimulator, CandidateChecker, CribMenu, _core_tables, crib_alignments,
)
from enigma_starter_simplified import make_machine

ORDER = ('I', 'II', 'III')
CRIB = 'WETTERVORHERSAGE'
CASE_A = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
CASE_B = 'PBFOFEPATRCLANWUMDYLLECSCMBTU'
PUBLIC_CIPHERTEXT = 'ICXMSKDITVZQCTWTMBOYI'
PUBLIC_CRIB = 'CRYPTOGRAPHYANDCODING'


class TestBombeStudent(unittest.TestCase):

    # ---- invalid crib -------------------------------------------------------
    def test_01_invalid_crib_inputs(self):
        """Empty crib, collision offset and out-of-range offset are all rejected."""
        with self.assertRaises(ValueError):
            BombeSimulator(CASE_A, '123 !?')            # nothing left after normalize
        with self.assertRaises(ValueError):
            crib_alignments(CASE_A, '')
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 1)                   # A meets A at offset 1
        with self.assertRaises(ValueError):
            CribMenu('QAXD', 'AB', 5)                   # beyond the ciphertext
        self.assertEqual(crib_alignments('AB', 'ABC'), [])   # crib longer than message

    def test_02_no_self_encryption_alignments_for_case_a(self):
        """Only 8 of the 14 possible offsets survive the no-self-encryption rule."""
        self.assertEqual(BombeSimulator(CASE_A, CRIB).alignments(),
                         [0, 2, 3, 4, 7, 8, 11, 13])

    # ---- contradiction ------------------------------------------------------
    def test_03_contradiction_is_rejected_and_discarded(self):
        """A wrong partner raises ValueError, and run_menu drops it silently."""
        attack = BombeSimulator(PUBLIC_CIPHERTEXT, PUBLIC_CRIB)
        menu = attack.menu(0)
        with self.assertRaises(ValueError):
            attack.propagate(menu, ORDER, 'ABC', 'C', 'A')
        self.assertEqual(attack.run_menu(menu, ORDER, ['ABC'], 'C', 'A'), [])

    def test_04_too_many_pairs_is_rejected(self):
        """The true hypothesis needs 3 pairs, so max_pairs=2 must fail."""
        attack = BombeSimulator(PUBLIC_CIPHERTEXT, PUBLIC_CRIB)
        menu = attack.menu(0)
        self.assertEqual(attack.propagate(menu, ORDER, 'ABC', 'C', 'M', 3)['pairs'],
                         ('AZ', 'BY', 'CM'))
        with self.assertRaises(ValueError):
            attack.propagate(menu, ORDER, 'ABC', 'C', 'M', 2)

    # ---- false positives / nonunique candidates ------------------------------
    def test_05_short_crib_gives_nonunique_candidates(self):
        """A 2-letter crib matches many windows; only one is the real key."""
        ciphertext = make_machine(positions='ABC').process_text('HELLOWORLD')
        attack = BombeSimulator(ciphertext, 'HE')
        matches = attack.search_no_plugboard(orders=[ORDER], offsets=[0])
        windows = [m[1] for m in matches]
        self.assertGreater(len(matches), 1)
        self.assertIn('ABC', windows)

    def test_06_false_positive_matches_crib_but_not_message(self):
        """A wrong key can match the short crib; checking the full text exposes it."""
        ciphertext = make_machine(positions='ABC').process_text('HELLOWORLD')
        attack = BombeSimulator(ciphertext, 'HE')
        wrong = next(m[1] for m in attack.search_no_plugboard(orders=[ORDER], offsets=[0])
                     if m[1] != 'ABC')
        result = CandidateChecker(ciphertext, 'HE', 0).check(ORDER, wrong)
        self.assertTrue(result['matches_crib'])             # false positive
        self.assertNotEqual(result['plaintext'], 'HELLOWORLD')

    # ---- the two classroom intercepts ----------------------------------------
    def test_07_case_a_is_unique_and_decrypts(self):
        """Case A: one match for every alignment, and it decrypts the whole message."""
        attack = BombeSimulator(CASE_A, CRIB)
        self.assertEqual(attack.search_no_plugboard(orders=[ORDER]), [(ORDER, 'MCK', 0)])
        self.assertEqual(make_machine(positions='MCK').process_text(CASE_A),
                         'WETTERVORHERSAGEFOLGTAMMORGEN')

    def test_08_case_b_partial_stop_is_not_a_full_key(self):
        """Case B: one partial stop with unchecked edges; only the full pairs decrypt."""
        attack = BombeSimulator(CASE_B, CRIB)
        menu = attack.menu(0)
        self.assertEqual(menu.suggested_test_letter(), 'E')
        stops = attack.run_menu(menu, ORDER, ['AAA', 'PRA', 'ZZZ'])
        self.assertEqual(len(stops), 1)
        stop = stops[0]
        self.assertEqual((stop['positions'], stop['guessed_partner'], stop['pairs']),
                         ('PRA', 'N', ('AT', 'EN', 'RS')))
        self.assertGreater(stop['unresolved_edges'], 0)     # partial: some edges unchecked
        checker = CandidateChecker(CASE_B, CRIB, 0)
        self.assertFalse(checker.check(ORDER, 'PRA', ())['matches_crib'])
        full = checker.check(ORDER, 'PRA', stop['pairs'])
        self.assertTrue(full['matches_crib'])
        self.assertEqual(full['plaintext'], 'WETTERVORHERSAGEFOLGTAMMORGEN')

    def test_09_core_table_input_validation(self):
        """_core_tables and the checker reject malformed settings."""
        with self.assertRaises(ValueError):
            _core_tables(('I', 'I', 'II'), 'AAA', 2)
        with self.assertRaises(ValueError):
            _core_tables(ORDER, 'AA', 2)
        with self.assertRaises(ValueError):
            CandidateChecker(CASE_B, CRIB, 0).check(ORDER, 'PRA', ('AB', 'BC'))


if __name__ == '__main__':
    unittest.main()
