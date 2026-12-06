"""Which rows update-seed.py treats as the same match.

match_key decides whether a fixture from one source and a fixture from another
(or from the previous seed) are one match. Getting it wrong publishes the match
twice: on 2026-12-06 the NCAA regional semifinal appeared as both
"University of Pittsburgh" and "Pittsburgh" in the seed, the dashboard and the
calendar, because kuathletics renamed the opponent between two runs.
"""
import os
import re
import unittest

_SRC = os.path.join(os.path.dirname(__file__), "update-seed.py")


def _load():
    # update-seed.py runs the whole pipeline when imported, so the pieces under
    # test are read out of the file and run on their own, as test_sets.py does.
    src = open(_SRC).read()

    def cut(start, end="\n\n\n"):
        i = src.index(start)
        return src[i:src.index(end, i + len(start))]

    ns = {"re": re}
    for piece in (cut("def strip_rank("), cut("TEAM_ALIASES = {"),
                  cut("def norm_team("), cut("def match_key(")):
        exec(piece, ns)
    return ns


H = _load()
match_key = H["match_key"]
norm_team = H["norm_team"]


class MatchKeyTest(unittest.TestCase):
    def test_a_university_of_prefix_names_the_same_match(self):
        self.assertEqual(match_key("2026-12-10", "University of Pittsburgh"),
                         match_key("2026-12-10", "Pittsburgh"))
        self.assertEqual(match_key("2026-09-01", "The University of Texas"),
                         match_key("2026-09-01", "Texas"))

    def test_the_spellings_it_already_folded_still_fold(self):
        self.assertEqual(match_key("2026-09-04", "Florida State"),
                         match_key("2026-09-04", "Florida St."))
        self.assertEqual(match_key("2026-09-04", "#7 Florida State"),
                         match_key("2026-09-04", "Florida St."))
        self.assertEqual(match_key("2026-09-04", "USC"),
                         match_key("2026-09-04", "Southern California"))

    def test_different_dates_and_schools_stay_apart(self):
        self.assertNotEqual(match_key("2026-12-10", "Pittsburgh"),
                            match_key("2026-12-11", "Pittsburgh"))
        self.assertNotEqual(match_key("2026-12-10", "University of Pittsburgh"),
                            match_key("2026-12-10", "Pittsburgh St."))
        # Only a leading prefix goes: a school whose name merely contains the
        # words keeps them.
        self.assertEqual(match_key("2026-09-01", "Loyola University of Chicago")[1],
                         "loyola university of chicago")

    def test_norm_team_itself_is_unchanged(self):
        # The app's normTeam and ask_pack.py mirror norm_team, so the prefix is
        # dropped only in the match key.
        self.assertEqual(norm_team("University of Pittsburgh"), "university of pittsburgh")


if __name__ == "__main__":
    unittest.main()
