"""Tests for Blizzard API rq parameter mapping."""
import _bootstrap  # noqa: F401

from unittest.mock import patch

from winrate_fetcher import WinrateFetcher


def test_blizzard_rq_quick_play():
    fetcher = WinrateFetcher(role_queue="0", competitive_number="2")
    assert fetcher._to_blizzard_rq() == "0"


def test_blizzard_rq_competitive_uses_competitive_number():
    fetcher = WinrateFetcher(role_queue="1", competitive_number="2")
    assert fetcher._to_blizzard_rq() == "2"


def test_fetch_hero_stats_blizzard_sends_rq_for_competitive():
    fetcher = WinrateFetcher(
        platform="PC",
        region="Europe",
        tier="Diamond",
        role_queue="1",
        competitive_number="2",
    )

    with patch("winrate_fetcher.requests.get") as mock_get:
        mock_get.return_value.json.return_value = {"rates": {}}
        mock_get.return_value.raise_for_status = lambda: None
        fetcher._fetch_hero_stats_blizzard("Busan")

    params = mock_get.call_args.kwargs["params"]
    assert params["rq"] == "2"


if __name__ == "__main__":
    test_blizzard_rq_quick_play()
    test_blizzard_rq_competitive_uses_competitive_number()
    test_fetch_hero_stats_blizzard_sends_rq_for_competitive()
    print("All blizzard rq tests passed")
