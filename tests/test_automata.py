import unittest
from core.parser import DNAParser
from core.dfa import PatternDFA
from core.nfa import PatternNFA
from core.mutation import MutationDetector

class TestDNAAutomata(unittest.TestCase):

    def test_parser_valid(self):
        raw = ">Header\nATG CGA TCG\n123"
        parsed = DNAParser.parse(raw)
        self.assertTrue(parsed['valid'])
        self.assertEqual(parsed['sequence'], 'ATGCGATCG')
        self.assertEqual(parsed['counts']['A'], 2)
        self.assertEqual(parsed['counts']['T'], 2)
        self.assertEqual(parsed['counts']['G'], 3)
        self.assertEqual(parsed['counts']['C'], 2)

    def test_dfa_and_nfa_equivalence(self):
        sequence = "ATGCGATCGATCGATCGATGATGCATG"
        pattern = "ATG"

        dfa = PatternDFA(pattern)
        nfa = PatternNFA(pattern)

        dfa_res = dfa.search(sequence)
        nfa_res = nfa.search(sequence)

        # Both must find exact same matches and start positions
        self.assertEqual(dfa_res['match_count'], nfa_res['match_count'])
        dfa_starts = [m['start'] for m in dfa_res['matches']]
        nfa_starts = [m['start'] for m in nfa_res['matches']]
        self.assertEqual(dfa_starts, nfa_starts)

    def test_mutation_detection(self):
        ref = "ATGCGATC"
        obs = "ATCCGATC"  # Substitution at position 3: G -> C

        res = MutationDetector.align_and_detect(ref, obs)
        self.assertTrue(res['valid'])
        self.assertGreater(len(res['mutations']), 0)
        self.assertEqual(res['mutations'][0]['type'], 'Substitution')
        self.assertEqual(res['mutations'][0]['position'], 3)

if __name__ == '__main__':
    unittest.main()
