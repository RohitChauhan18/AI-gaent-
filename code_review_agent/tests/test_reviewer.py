import unittest
from code_review_agent.reviewer import ReviewEngine

class ReviewEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = ReviewEngine()

    def test_python_todo_and_bare_except(self):
        source = """
# TODO: fix this later

def foo(x):
    try:
        return x + 1
    except:
        return None
"""
        result = self.engine.review_text(source, "example.py")
        messages = [finding.message for finding in result.findings]
        self.assertTrue(any("TODO" in msg for msg in messages))
        self.assertTrue(any("Bare except" in msg for msg in messages))

    def test_long_function_detected(self):
        source = "def long_fn():\n    \"\"\"A long function\"\"\"\n"
        source += "\n".join(["    x = 1" for _ in range(60)]) + "\n"
        result = self.engine.review_text(source, "long.py")
        self.assertTrue(any("Function 'long_fn' is long" in finding.message for finding in result.findings))

if __name__ == "__main__":
    unittest.main()
