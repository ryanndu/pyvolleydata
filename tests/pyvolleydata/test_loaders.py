import io
from datetime import UTC, datetime

import pandas as pd
import pytest

from pyvolleydata import loaders
from pyvolleydata.loaders import LEAGUES, _validate_league, _validate_seasons


class TestValidateLeague:
    def test_every_published_league_passes(self):
        for league in LEAGUES:
            assert _validate_league(league) == league

    def test_case_is_ignored(self):
        assert _validate_league("MLV") == "mlv"
        assert _validate_league("Lovb") == "lovb"

    def test_unknown_league_raises(self):
        with pytest.raises(ValueError):
            _validate_league("nba")

    def test_retired_league_name_raises(self):
        with pytest.raises(ValueError):
            _validate_league("pvf")

    def test_non_string_league_raises(self):
        with pytest.raises(TypeError):
            _validate_league(None)

        with pytest.raises(TypeError):
            _validate_league(2025)


class TestValidateSeasons:
    def test_none_means_every_published_season(self):
        for league in LEAGUES:
            assert _validate_seasons(league, None) is None

    def test_a_season_named_after_next_year_passes(self):
        # LOVB's 2027 season opens in December 2026
        next_year = datetime.now(UTC).year + 1
        assert _validate_seasons("lovb", next_year) == [next_year]

    def test_int_becomes_a_list(self):
        assert _validate_seasons("mlv", 2025) == [2025]

    def test_list_passes_through(self):
        assert _validate_seasons("lovb", [2025, 2026]) == [2025, 2026]

    def test_range_is_per_league(self):
        assert _validate_seasons("aupvb", 2022) == [2022]

        with pytest.raises(ValueError):
            _validate_seasons("mlv", 2022)

    def test_season_before_the_league_began_raises(self):
        with pytest.raises(ValueError):
            _validate_seasons("lovb", 2024)

    def test_non_int_season_raises(self):
        with pytest.raises(TypeError):
            _validate_seasons("mlv", "2025")

        with pytest.raises(TypeError):
            _validate_seasons("mlv", [2024, "2025"])

    def test_bool_is_not_a_season(self):
        with pytest.raises(TypeError):
            _validate_seasons("mlv", True)

        with pytest.raises(TypeError):
            _validate_seasons("mlv", [True])


class TestLoad:
    @pytest.fixture
    def published(self, monkeypatch):
        frame = pd.DataFrame({"season": [2026, 2027], "match_id": ["a", "b"]})
        buffer = io.BytesIO()
        frame.to_parquet(buffer, index=False)

        class Response:
            content = buffer.getvalue()

            def raise_for_status(self):
                pass

        monkeypatch.setattr(loaders.requests, "get", lambda url, timeout: Response())

    def test_no_seasons_returns_everything_published(self, published):
        assert loaders.load_schedule("lovb")["season"].tolist() == [2026, 2027]

    def test_a_season_after_the_current_year_is_returned(self, published):
        assert loaders.load_schedule("lovb", 2027)["match_id"].tolist() == ["b"]

    def test_a_season_with_no_data_warns_and_the_rest_are_returned(self, published):
        with pytest.warns(UserWarning, match="2025"):
            frame = loaders.load_schedule("lovb", [2025, 2026])
        assert frame["season"].tolist() == [2026]
