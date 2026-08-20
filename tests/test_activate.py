#!/usr/bin/env python3
"""Unit tests for activation compatibility across LibreOffice schemas."""

from __future__ import annotations

import unittest

from tools.activate import enabled_theme_value, theme_is_enabled


class FakeUno:
    @staticmethod
    def Any(type_name: str, value: object):
        return type_name, value


class ActivationCompatibilityTest(unittest.TestCase):
    def test_libreoffice_25_boolean_theme_setting(self):
        self.assertIs(enabled_theme_value(False, FakeUno), True)
        self.assertTrue(theme_is_enabled(True))
        self.assertFalse(theme_is_enabled(False))

    def test_libreoffice_26_theme_state_enum(self):
        self.assertEqual(enabled_theme_value(0, FakeUno), ("short", 1))
        self.assertTrue(theme_is_enabled(1))
        self.assertFalse(theme_is_enabled(0))


if __name__ == "__main__":
    unittest.main()
