"""How evaluators.py reads the refusals of the reference. It needs no evaluator: python3 -B test_evaluators.py"""

import subprocess
import unittest
from unittest import mock

import evaluators

FAULTS = "the reserved roots have more than 100000 faults, each counted as often as it is reached"
WALK = "the walk of the admitted roots reached its bound of 100000 entries"
GROUNDS = "pre-entry faults; the pages fix no order among them, so no report is defined"
PHRASES = ("walk", "the walk of the admitted roots", "the reserved roots have more than", WALK + " at /pool/v",
           FAULTS + " at /pool/v", "program: " + FAULTS + " at /pool/v", "occurrence walk bound at ", "2 " + GROUNDS,
           "program: the start has 2 " + GROUNDS, "analysis as a live primitive operand at ", "program: start document: ")


def answer(message):
    run = subprocess.CompletedProcess([], 2, b"", ("program: " + message + "\n").encode())
    with mock.patch.object(evaluators, "execute", return_value=run):
        return evaluators.reference(b"{}")[0]


class Refusals(unittest.TestCase):
    def test_a_walk(self):
        for message in (WALK, FAULTS):
            self.assertEqual(answer(message + " at /pool/v"), {"end": "refused", "why": "walk"})

    def test_the_walk_over_the_sites_of_an_older_profile(self):
        self.assertEqual(answer("occurrence walk bound at /program/definitions/d/sites/n")["why"], "walk")

    def test_another_bound_is_another_message(self):
        for message in (WALK, FAULTS):
            self.assertEqual(answer(message.replace("100000", "1000001") + " at /pool/v")["why"], "document")

    def test_grounds(self):
        self.assertEqual(answer("the start has 3 " + GROUNDS), {"end": "refused", "why": "grounds", "count": 3})

    def test_operand(self):
        self.assertEqual(answer("analysis as a live primitive operand at /program")["why"], "operand")

    def test_reader(self):
        self.assertEqual(answer("start document: expected a value at byte 7 (<document>)"),
                         {"end": "refused", "why": "reader", "byte": 7, "pointer": ""})

    def test_a_name_that_is_called_like_a_message(self):
        for phrase in PHRASES:
            for message in (f"unknown site d.{phrase} at /program/definitions/d/sites/{phrase}",
                            f'unknown site d.x at /program/definitions/d/sites/x; the profile "{phrase}" is unknown, check its spelling'):
                with self.subTest(message=message):
                    self.assertEqual(answer(message), {"end": "refused", "why": "document"})


if __name__ == "__main__":
    unittest.main()
