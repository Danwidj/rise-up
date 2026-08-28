"""Tests for the dark/light theme-resolution contract in src.frontend.theme."""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.frontend.theme import THEME_TOKENS, resolve_theme  # noqa: E402


def test_system_dark_resolves_dark():
    assert resolve_theme("dark", None) == "dark"


def test_system_light_resolves_light():
    assert resolve_theme("light", None) == "light"


def test_system_unset_defaults_to_light():
    assert resolve_theme(None, None) == "light"


def test_system_unrecognised_defaults_to_light():
    assert resolve_theme("sepia", None) == "light"


def test_explicit_choice_overrides_system_preference():
    assert resolve_theme("light", "dark") == "dark"
    assert resolve_theme("dark", "light") == "light"


def test_explicit_choice_used_when_system_unknown():
    assert resolve_theme(None, "dark") == "dark"


def test_invalid_explicit_choice_falls_back_to_system_then_light():
    assert resolve_theme("dark", "neon") == "dark"
    assert resolve_theme(None, "neon") == "light"


def test_both_palettes_define_the_same_tokens():
    assert set(THEME_TOKENS["light"]) == set(THEME_TOKENS["dark"])


def test_accent_is_nvidia_green_in_both_modes():
    assert THEME_TOKENS["light"]["accent"] == "#76B900"
    assert THEME_TOKENS["dark"]["accent"] == "#76B900"
