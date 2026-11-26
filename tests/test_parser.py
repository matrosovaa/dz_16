import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import yaml
from parser import ConfigurationError, parse_and_convert


class ParserTests(unittest.TestCase):
    def convert(self, source):
        return yaml.safe_load(parse_and_convert(source))

    def test_decimal_number(self):
        self.assertEqual(self.convert("12.50"), 12.5)

    def test_empty_array(self):
        self.assertEqual(self.convert("(list)"), [])

    def test_array(self):
        self.assertEqual(self.convert("(list 1.0 2.5 3.0)"), [1.0, 2.5, 3.0])

    def test_empty_dictionary(self):
        self.assertEqual(self.convert("{}"), {})

    def test_dictionary(self):
        self.assertEqual(
            self.convert("{ CPU => 3.2, RAM => 16.0 }"),
            {"CPU": 3.2, "RAM": 16.0},
        )

    def test_nested_structures(self):
        source = """
        {
            SERVERS => (list
                { CPU => 2.4, RAM => 8.0 }
                { CPU => 3.1, RAM => 16.0 }
            ),
            LIMITS => { MIN => 1.0, MAX => 10.0 }
        }
        """
        result = self.convert(source)
        self.assertEqual(len(result["SERVERS"]), 2)
        self.assertEqual(result["SERVERS"][1]["RAM"], 16.0)
        self.assertEqual(result["LIMITS"]["MAX"], 10.0)

    def test_constant_and_prefix_addition(self):
        source = """
        var BASE := 10.0;
        { TOTAL => [+ BASE 5.0] }
        """
        self.assertEqual(self.convert(source), {"TOTAL": 15.0})

    def test_len_array(self):
        source = """
        var ITEMS := (list 1.0 2.0 3.0);
        { COUNT => [len ITEMS] }
        """
        self.assertEqual(self.convert(source), {"COUNT": 3})

    def test_len_dictionary(self):
        source = """
        var SETTINGS := { A => 1.0, B => 2.0 };
        { COUNT => [len SETTINGS] }
        """
        self.assertEqual(self.convert(source), {"COUNT": 2})

    def test_nested_prefix_expression(self):
        source = """
        var VALUE := 2.0;
        { RESULT => [+ [+ VALUE 3.0] 4.0] }
        """
        self.assertEqual(self.convert(source), {"RESULT": 9.0})

    def test_unknown_constant(self):
        with self.assertRaises(ConfigurationError):
            self.convert("{ RESULT => [+ MISSING 1.0] }")

    def test_duplicate_constant(self):
        source = "var A := 1.0; var A := 2.0; { RESULT => 3.0 }"
        with self.assertRaises(ConfigurationError):
            self.convert(source)

    def test_duplicate_dictionary_key(self):
        with self.assertRaises(ConfigurationError):
            self.convert("{ A => 1.0, A => 2.0 }")

    def test_invalid_len_argument(self):
        with self.assertRaises(ConfigurationError):
            self.convert("{ RESULT => [len 5.0] }")

    def test_invalid_syntax(self):
        with self.assertRaises(ConfigurationError):
            self.convert("{ A => 1.0 B => 2.0 }")

    def test_integer_is_not_a_valid_number(self):
        with self.assertRaises(ConfigurationError):
            self.convert("{ A => 10 }")


if __name__ == "__main__":
    unittest.main()
