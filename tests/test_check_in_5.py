"""Test that the check-in 5 demo runs on the real data."""

import pytest

from src.check_in_5 import main


def test_main_runs(capsys: pytest.CaptureFixture[str]) -> None:
    """The demo prints every section."""
    main()
    out = capsys.readouterr().out
    assert "max(players): Joel Embiid" in out
    assert "BOS: 17 players" in out
    assert "Ranking() refused" in out
    assert "PlayerSeason.main_position('C-PF') = 'C'" in out
