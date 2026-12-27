"""Tests for the final confirmation at the command-line entry point."""

import runpy
import sys
from unittest.mock import MagicMock

import pytest


@pytest.mark.parametrize("answer", ["n", "N", "", "maybe", "y", " YES "])
def test_proceed_prompt(monkeypatch, tmp_path, answer):
    """Only an explicit confirmation may start the CSV pipeline."""
    monkeypatch.chdir(tmp_path)
    # Exercise the interactive entry point without touching a real data directory.
    for name in (
        "logging_config",
        "gen_csv",
        "merge_csv",
        "calculate_accuracy",
        "phone_data_expander",
        "create_pivot_table",
    ):
        monkeypatch.setitem(sys.modules, f"phon_query_to_csv.{name}", MagicMock())

    generate = sys.modules["phon_query_to_csv.gen_csv"].gen_csv
    responses = iter(["y", answer])
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))
    if answer in ("y", " YES "):
        runpy.run_module("phon_query_to_csv.main", run_name="__main__")
        generate.assert_called_once()
    else:
        with pytest.raises(SystemExit) as cancelled:
            runpy.run_module("phon_query_to_csv.main", run_name="__main__")
        assert cancelled.value.code == 0
        generate.assert_not_called()
