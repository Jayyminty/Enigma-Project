"""Phase 2 STUDENT STARTER: simplified, Bombe-inspired Enigma cryptanalysis.

Uses the historical Enigma I rotor wirings and Phase 1's *simplified* model:
all rings fixed at A, three rotors I/II/III, Reflector B, correct double-stepping.

Important historical distinction: this is a SOFTWARE TEACHING MODEL, not an
accurate electrical/emulation model of a Turing-Welchman Bombe. In particular
its full-stepping rotor core and partial plugboard propagation are pedagogical
choices. A returned stop is a HYPOTHESIS, not a proven complete Enigma key.

Complete TODOs 1-7. This depends on your COMPLETED Phase 1 starter module.

Run public tests:
    python -m unittest -v test_bombe_public_simplified.py

Examples in docstrings describe expected results and may fail until TODOs
have been completed. Python 3.10+; standard library only.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations, product

from enigma_starter_simplified import (
    ALPHABET, ROTOR_SPECS, REFLECTOR_B,
    Rotor, Reflector, make_machine,
)


def normalize(text: str) -> str:
    """Uppercase and keep ASCII A-Z only.

    >>> normalize('Weather report: 06:30!')
    'WEATHERREPORT'
    """
    if not isinstance(text, str):
        raise ValueError('Expected text')
    return ''.join(c for c in text.upper() if c in ALPHABET)


def crib_alignments(ciphertext: str, crib: str) -> list[int]:
    """Return zero-based crib offsets without a same-letter collision.

    >>> crib_alignments('QAXD', 'AB')
    [0, 2]
    >>> crib_alignments('AXYZ', 'A')
    [1, 2, 3]
    """
    # TODO 1: Slide the crib over the ciphertext. Discard every offset
    # with any plaintext/ciphertext letter collision (Enigma never
    # enciphers a letter to itself). Return sorted zero-based offsets.
    cipher = normalize(ciphertext)
    plain = normalize(crib)
    if not plain:
        raise ValueError('Crib must contain letters')
    return [offset for offset in range(len(cipher) - len(plain) + 1)
            if all(p != c for p, c in zip(plain, cipher[offset:offset + len(plain)]))]


class CribMenu:
    """A crib aligned against intercepted ciphertext, stored as letter edges.

    Each edge is (absolute_message_index, plaintext_letter, ciphertext_letter).
    The graph links plaintext and ciphertext letters, but edge labels preserve
    message position because each position has a DIFFERENT rotor permutation.

    >>> m = CribMenu('QAZB', 'HI', 1)
    >>> m.edges
    ((1, 'H', 'A'), (2, 'I', 'Z'))
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain letters')
        if not isinstance(offset, int) or offset not in crib_alignments(self._ciphertext, self._crib):
            raise ValueError('Offset out of bounds or self-encryption collision')
        self._offset = offset
        self._edges = tuple((offset+j, p, c)
                            for j, (p, c) in enumerate(zip(self._crib, self._ciphertext[offset:offset+len(self._crib)])))

    @property
    def offset(self) -> int:
        return self._offset

    @property
    def edges(self) -> tuple[tuple[int, str, str], ...]:
        return self._edges

    @property
    def crib(self) -> str:
        return self._crib

    def degrees(self) -> dict[str, int]:
        """Count incident edges; a repeated letter may make a useful test letter."""
        # TODO 2: Return the incident edge count for each letter.
        counts = Counter()
        for _position, plain, cipher in self._edges:
            counts[plain] += 1
            counts[cipher] += 1
        return dict(sorted(counts.items()))

    def suggested_test_letter(self) -> str:
        """Choose a frequently occurring letter in the menu (ties alphabetical)."""
        # TODO 2: Prefer the highest-degree letter; alphabetically on ties.
        degrees = self.degrees()
        return min(degrees, key=lambda letter: (-degrees[letter], letter))


def _core_tables(order: tuple[str, str, str], positions: str, last_index: int) -> list[tuple[int, ...]]:
    """Compute electrical core permutation for *every* absolute message index.

    No plugboard. Rotor stepping occurs once BEFORE each table is sampled.
    It reuses Phase 1's public Rotor interface, not private machine fields.
    """
    # TODO 4: Construct three Phase 1 Rotor objects and a Reflector.
    # For i in range(last_index + 1):
    #   * check notch states BEFORE movement
    #   * advance the necessary rotors
    #   * for every contact x=0..25, calculate rotor-only transformation
    #     R_i(x) using forward rotor trip, reflector, backward rotor trip
    # Return a list of length last_index+1, each a tuple of 26 indices.
    if len(order) != 3 or len(set(order)) != 3 or any(name not in ROTOR_SPECS for name in order):
        raise ValueError('Order must be three different rotors from I, II, III')
    if not isinstance(positions, str) or len(positions) != 3:
        raise ValueError('Positions must be three letters')
    if not isinstance(last_index, int) or last_index < 0:
        raise ValueError('last_index must be a non-negative integer')
    left, middle, right = (Rotor(name, *ROTOR_SPECS[name], position=letter)
                           for name, letter in zip(order, positions.upper()))
    reflector = Reflector(REFLECTOR_B)
    tables = []
    for _ in range(last_index + 1):
        middle_at_notch = middle.at_notch      # read notch flags BEFORE moving
        right_at_notch = right.at_notch
        if middle_at_notch:
            left.advance()
        if middle_at_notch or right_at_notch:
            middle.advance()
        right.advance()
        table = []
        for x in range(26):
            y = right.forward(x)
            y = middle.forward(y)
            y = left.forward(y)
            y = reflector.reflect(y)
            y = left.backward(y)
            y = middle.backward(y)
            y = right.backward(y)
            table.append(y)
        tables.append(tuple(table))
    return tables


def _assign(mapping: dict[str, str], a: str, b: str) -> bool:
    """Try to extend an involution with a <-> b; raise on contradiction."""
    if mapping.get(a, b) != b or mapping.get(b, a) != a:
        raise ValueError('Contradictory plugboard assignment')
    changed = (a not in mapping or b not in mapping)
    mapping[a] = b
    mapping[b] = a
    return changed


def _pair_count(mapping: dict[str, str]) -> int:
    return sum(a < b for a, b in mapping.items())


class BombeSimulator:
    """Search rotor settings and propagate crib-derived plugboard constraints.

    Core search is exhaustive only when the plugboard is disabled. The
    Bombe-inspired method tests ONE guessed plugboard partner for a letter in
    the menu and propagates deductions; it does NOT search every still-unknown
    plugboard connection. Therefore 'stops' are *partial* hypotheses.
    """
    def __init__(self, ciphertext: str, crib: str):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must contain at least one letter')

    @property
    def ciphertext(self) -> str:
        return self._ciphertext

    @property
    def crib(self) -> str:
        return self._crib

    def alignments(self) -> list[int]:
        return crib_alignments(self._ciphertext, self._crib)

    def menu(self, offset: int) -> CribMenu:
        return CribMenu(self._ciphertext, self._crib, offset)

    def search_no_plugboard(self, orders=None, offsets=None, positions=None) -> list[tuple[tuple[str, str, str], str, int]]:
        """Exhaustive exact search for a DISABLED plugboard.

        Returns ALL matches as (order, initial windows, crib offset), sorted
        in order of exploration. Candidates can be nonunique for short cribs.

        >>> c = make_machine(positions='ABC').process_text('HELLOWORLD')
        >>> ('I', 'II', 'III'), 'ABC', 0  # doctest: +SKIP
        """
        # TODO 3: Exhaustively try each allowed rotor order, three-letter
        # starting windows, and valid crib offset using make_machine(...).
        # Decrypt from index 0, since stepping before the crib still matters.
        # Return ALL matches as (order_tuple, windows, offset), in exploration
        # order, not just the first match.
        if orders is None:
            orders = list(permutations(ROTOR_SPECS))
        if positions is None:
            positions = [''.join(w) for w in product(ALPHABET, repeat=3)]
        allowed = set(self.alignments())
        if offsets is None:
            offsets = sorted(allowed)
        offsets = [o for o in offsets if o in allowed]   # collisions can never match
        matches = []
        if not offsets:
            return matches
        crib_length = len(self._crib)
        prefix = self._ciphertext[:max(offsets) + crib_length]   # enough text for every offset
        for order in orders:
            order = tuple(order)
            for windows in positions:
                windows = windows.upper()
                plaintext = make_machine(positions=windows, order=order, pairs=()).process_text(prefix)
                for offset in offsets:
                    if plaintext[offset:offset + crib_length] == self._crib:
                        matches.append((order, windows, offset))
        return matches

    def propagate(self, menu: CribMenu, order: tuple[str, str, str], positions: str,
                  test_letter: str, guessed_partner: str, max_pairs: int = 10) -> dict:
        """Propagate one hypothesis S(test_letter)=guessed_partner across menu edges.

        At index i, S(C_i) = R_i(S(P_i)). A deduced S(x)=y *also* requires
        S(y)=x (reciprocal plugboard). Return partial mapping and checked-edge
        counts; raise ValueError for contradiction or too many pairs.

        An unvisited edge remains UNCHECKED; a success is a *possible* stop,
        not proof that a complete plugboard consistent with the crib exists.
        """
        # TODO 5: Build rotor-only permutation tables with _core_tables.
        # Let S be the unknown reciprocal plugboard, R_i the rotor+reflector
        # core at absolute index i: S(C_i) = R_i(S(P_i)).
        # Begin with S(test_letter)=guessed_partner and its reciprocal.
        # Propagate until nothing new is learned. Contradictions must raise
        # ValueError. Reject > max_pairs nontrivial swaps.
        # Return partial mapping, pair list, fixed letters, and counts of
        # checked / unresolved menu edges (see instructor specification).
        for name, letter in (('test_letter', test_letter), ('guessed_partner', guessed_partner)):
            if not isinstance(letter, str) or len(letter) != 1 or letter.upper() not in ALPHABET:
                raise ValueError(f'{name} must be one letter A-Z')
        if not isinstance(max_pairs, int) or max_pairs < 0:
            raise ValueError('max_pairs must be a non-negative integer')
        test_letter = test_letter.upper()
        guessed_partner = guessed_partner.upper()
        tables = _core_tables(order, positions, menu.edges[-1][0])

        mapping: dict[str, str] = {}

        def assign(a: str, b: str) -> bool:
            changed = _assign(mapping, a, b)           # raises ValueError on contradiction
            if _pair_count(mapping) > max_pairs:
                raise ValueError('Too many plugboard pairs')
            return changed

        assign(test_letter, guessed_partner)
        changed = True
        while changed:
            changed = False
            for index, plain, cipher in menu.edges:
                core = tables[index]
                if plain in mapping:                   # S(C) = R_i(S(P))
                    changed |= assign(cipher, ALPHABET[core[ALPHABET.index(mapping[plain])]])
                if cipher in mapping:                  # S(P) = R_i(S(C))  (R_i is an involution)
                    changed |= assign(plain, ALPHABET[core[ALPHABET.index(mapping[cipher])]])

        checked = sum(1 for _index, plain, cipher in menu.edges if plain in mapping or cipher in mapping)
        return {
            'order': tuple(order),
            'positions': positions.upper(),
            'test_letter': test_letter,
            'guessed_partner': guessed_partner,
            'mapping': dict(sorted(mapping.items())),
            'pairs': tuple(sorted(a + b for a, b in mapping.items() if a < b)),
            'fixed_letters': tuple(sorted(a for a, b in mapping.items() if a == b)),
            'checked_edges': checked,
            'unresolved_edges': len(menu.edges) - checked,
        }

    def run_menu(self, menu: CribMenu, order: tuple[str, str, str],
                 positions_to_try, test_letter: str | None = None,
                 partners: str = ALPHABET, max_pairs: int = 10) -> list[dict]:
        """Generate partial Bombe-inspired stops for the supplied rotor candidates.

        Recommended initial exercise: supply 2-5 possible initial windows, NOT
        all 17,576. The optional partner list enables a classroom hypothesis.
        """
        # TODO 6: For each candidate starting window and each hypothesized
        # partner, call propagate(). Discard contradictions and report all
        # surviving partial hypotheses. Never claim they are complete keys.
        if isinstance(positions_to_try, str):
            raise ValueError('positions_to_try must be a list of three-letter windows')
        windows_list = []
        for windows in positions_to_try:
            if not isinstance(windows, str) or len(windows) != 3 or any(ch not in ALPHABET for ch in windows.upper()):
                raise ValueError('Each window must be three letters A-Z')
            windows_list.append(windows.upper())
        partner_list = []
        for partner in partners:
            if not isinstance(partner, str) or len(partner) != 1 or partner.upper() not in ALPHABET:
                raise ValueError('Each partner must be one letter A-Z')
            partner_list.append(partner.upper())
        if test_letter is None:
            test_letter = menu.suggested_test_letter()
        stops = []
        for windows in windows_list:
            for partner in partner_list:
                try:
                    stops.append(self.propagate(menu, order, windows, test_letter, partner, max_pairs))
                except ValueError:
                    continue                           # contradiction or too many pairs: discard
        return stops


class CandidateChecker:
    """Verify FULL candidate configurations using the completed Phase 1 Enigma.

    A Bombe stop usually has only PARTIAL plugboard wiring; this checker
    requires a full hypothesized set of pairs before a conclusive crib test.
    """
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self.menu = CribMenu(ciphertext, crib, offset)
        self._ciphertext = normalize(ciphertext)

    def check(self, order: tuple[str, str, str], positions: str, pairs=()) -> dict:
        # TODO 7: Build a fresh completed Phase 1 machine with ALL proposed
        # plugboard pairs, decrypt the ciphertext, and check its crib slice.
        # Return a dict matching the documented instructor interface.
        pairs = tuple(pairs)
        machine = make_machine(positions=positions, pairs=pairs, order=tuple(order))
        plaintext = machine.process_text(self._ciphertext)
        start = self.menu.offset
        window = plaintext[start:start + len(self.menu.crib)]
        return {
            'order': tuple(order),
            'positions': positions.upper(),
            'pairs': pairs,
            'plaintext': plaintext,
            'crib_window': window,
            'matches_crib': window == self.menu.crib,
        }


def main():
    """Run the classroom exercise after completing the TODO methods."""
    ciphertext = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
    attack = BombeSimulator(ciphertext, 'WETTERVORHERSAGE')
    print('Phase 2 classroom intercept (synthetic data)')
    print('Ciphertext:', ciphertext)
    print('Plausible alignments:', attack.alignments())
    print('Use search_no_plugboard to recover all matching rotor positions.')


if __name__ == '__main__':
    main()
