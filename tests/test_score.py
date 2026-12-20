import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from pw_strength import entropy_bits, evaluate
from pw_strength.cli import main


class TestEntropy(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(entropy_bits(""), 0.0)

    def test_longer_is_more(self):
        self.assertGreater(entropy_bits("abcdefgh"), entropy_bits("abcd"))

    def test_arabic_counts(self):
        self.assertGreater(entropy_bits("كلمةسرقوية"), 0)


class TestEvaluate(unittest.TestCase):
    def test_common_password_is_weak(self):
        self.assertLessEqual(evaluate("password").score, 1)

    def test_repeated_char_is_weak(self):
        self.assertLessEqual(evaluate("aaaaaaaaaa").score, 1)

    def test_sequence_penalised(self):
        self.assertLess(evaluate("abcd1234").score, evaluate("k9#Lm2$Qp").score)

    def test_digits_only_penalised(self):
        self.assertLessEqual(evaluate("8473625190").score, 2)

    def test_strong_password(self):
        self.assertGreaterEqual(evaluate("Tr0ub4dor&3xKpz").score, 3)

    def test_empty_password(self):
        result = evaluate("")
        self.assertEqual(result.score, 0)
        self.assertTrue(result.warnings)

    def test_type_error(self):
        with self.assertRaises(TypeError):
            evaluate(None)  # type: ignore[arg-type]

    def test_result_shape(self):
        payload = evaluate("Hello-World-2026!").as_dict()
        for key in ("score", "label", "entropy_bits", "guesses", "warnings", "suggestions"):
            self.assertIn(key, payload)


class TestCli(unittest.TestCase):
    def test_single_password_json(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.assertEqual(main(["--password", "Tr0ub4dor&3xKpz"]), 0)
        self.assertIn("entropy_bits", json.loads(buffer.getvalue()))

    def test_file_mode_does_not_echo_password(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "list.txt"
            path.write_text("password\nTr0ub4dor&3xKpz\n", encoding="utf-8")
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                self.assertEqual(main(["--file", str(path)]), 0)
            output = buffer.getvalue()
        self.assertNotIn("Tr0ub4dor", output)
        self.assertEqual(len(output.strip().splitlines()), 2)

    def test_missing_file(self):
        self.assertEqual(main(["--file", "/tmp/no-such-list.txt"]), 2)


if __name__ == "__main__":
    unittest.main()
