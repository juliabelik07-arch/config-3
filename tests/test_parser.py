
"""Автоматические тесты учебного конфигурационного языка."""

import unittest

from src.lark_parser import ConfigSyntaxError, parse_config

#проверяет правильность работы программы

class ParserTests(unittest.TestCase):

    def test_numbers(self):
        result = parse_config(
            "count := 12\n"
            "ratio := -2.5\n"
            "small := .25\n"
            "large := 1.2e+3\n"
        )
        self.assertEqual(result["count"], 12)
        self.assertEqual(result["ratio"], -2.5)
        self.assertEqual(result["small"], 0.25)
        self.assertEqual(result["large"], 1200.0)

    def test_strings(self):
        result = parse_config('message := @"Привет!"\n')
        self.assertEqual(result["message"], "Привет!")

    def test_arrays(self):
        result = parse_config(
            "items := array(1, 2, 3)\n"
        )
        self.assertEqual(result["items"], [1, 2, 3])

    def test_nested_arrays(self):
        result = parse_config(
            "items := array(1, array(2, 3))\n"
        )
        self.assertEqual(result["items"], [1, [2, 3]])

    def test_empty_array(self):
        self.assertEqual(
            parse_config("items := array()\n"),
            {"items": []}
        )

    def test_constants(self):
        result = parse_config(
            "var limit := 10\n"
            "max := ${limit}\n"
        )
        self.assertEqual(result, {"max": 10})

    def test_constants_in_arrays(self):
        result = parse_config(
            "var first := 7\n"
            "values := array(${first}, 8)\n"
        )
        self.assertEqual(result["values"], [7, 8])

    def test_unknown_constant(self):
        with self.assertRaisesRegex(
            ConfigSyntaxError, "неизвестная константа"
        ):
            parse_config("value := ${missing}\n")

    def test_invalid_name(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_config("Value := 1\n")

    def test_missing_value(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_config("value :=\n")

    def test_missing_comma(self):
        with self.assertRaises(ConfigSyntaxError):
            parse_config("values := array(1 2)\n")

    def test_unclosed_string(self):
        with self.assertRaisesRegex(
            ConfigSyntaxError, "незакрытая строка"
        ):
            parse_config('message := @"hello\n')

    def test_duplicate_parameter(self):
        with self.assertRaisesRegex(
            ConfigSyntaxError, "уже задан"
        ):
            parse_config("value := 1\nvalue := 2\n")

    def test_duplicate_constant(self):
        with self.assertRaisesRegex(
            ConfigSyntaxError, "уже объявлена"
        ):
            parse_config(
                "var limit := 1\n"
                "var limit := 2\n"
            )


if __name__ == "__main__":
    unittest.main()

#python -m unittest discover -s tests -v