from django.test import TestCase

from .evaluator import CalculationError, evaluate


class EvaluatorTests(TestCase):
    def test_valid(self):
        cases = {"2+3*4": "14", "(2+3)*4": "20", "0.1+0.2": "0.3",
                 "-(3-5)": "2", "10/4": "2.5", "007+1": "8", "1/3*3": "1"}
        for expression, expected in cases.items():
            self.assertEqual(evaluate(expression), expected, expression)

    def test_invalid(self):
        for bad in ["1/0", "2+", "(1", "1)", "2**3", "1..2", "abs(1)", "", "1" * 201]:
            with self.assertRaises(CalculationError, msg=bad):
                evaluate(bad)


class ViewTests(TestCase):
    def post(self, expression):
        return self.client.post(
            "/api/calculate/", {"expression": expression}, "application/json"
        )

    def test_calculate_and_history(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.post("6*7").json()["result"], "42")
        self.assertEqual(self.post("1/0").status_code, 400)
        self.assertEqual(len(self.client.get("/api/history/").json()["history"]), 1)
        self.client.delete("/api/history/")
        self.assertEqual(self.client.get("/api/history/").json()["history"], [])
