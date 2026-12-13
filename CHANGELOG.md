# Changelog

## v2.0.0 (2026-12-12)

A rebuild against the new volleydata release, which republished every dataset
with new columns, explicit nullable dtypes, and parquet in place of CSV. Code
written against v1 will need updating, the notes below cover what changed.

### Changes

- League codes are `mlv`, `lovb` and `aupvb`.
- Import the loaders from the package itself, as
  `from pyvolleydata import load_schedule`. The `pyvolleydata.get_data` module
  has been removed.
- Most columns keep their v1 names. [Upgrading from v1](#upgrading-from-v1)
  below lists every column that moved, was renamed or was dropped, and the
  [data dictionary](https://ryanndu.github.io/pyvolleydata/data-dictionary/)
  lists every column in every dataset.
- `load_player_info` has `player_photo_url` and `team_logo_url`, links to each
  player's headshot and team's logo.
- `load_sets`, for the ninth dataset: one row per team per set, with the six
  starting court positions, points scored, who served first, and the set's
  start and end times.
- Data is read as parquet, so `pyarrow` is now a dependency.
- `seasons=None` returns every published season, and a season isn't capped at
  the current year, since LOVB's 2027 season opens in December 2026. Asking
  for a season with no data gives a warning instead of an error.

### Upgrading from v1

Most columns keep their CSV names, so code written against the CSV data mostly
runs unchanged. The differences are listed below.

In every dataset:

- A new `league` column holds `mlv`, `lovb` or `aupvb`.
- `match_id` is text instead of a number.
- `match_datetime` is gone. Join `load_schedule()` on `match_id` and use
  `start_time_utc`.
- Times are UTC date-times instead of text.
- `team_involved` (`home` or `away`) is in every dataset that has a team.

Columns that moved, were renamed or were dropped:

| Dataset | CSV column | Now |
| --- | --- | --- |
| schedule | `date` | `start_time_utc`, a UTC date-time |
| schedule | `phase` | `game_type`: `regular season`, `quarter-final`, `semi-final`, `final`, `all-star`, `golden set`, `preseason` or `exhibition`. The week labels are gone. |
| schedule | `result` | Dropped. Use `home_team_set_wins` and `away_team_set_wins`. |
| pbp | `set` | `set_number` |
| pbp | `home_team_name`, `away_team_name` | Dropped. Join `load_schedule()`. |
| player_info | `set_1_is_starter` to `set_5_starting_position` | `set_starting_position` in `load_player_boxscore()`, or `zone_1` to `zone_6` in `load_sets()` |
| player_info | `is_confederation` | Dropped |
| player_boxscore | `player_number` | `jersey_number` |
| player_boxscore | `id` | Dropped. The new `player_id` identifies the player. |
| team_boxscore | `id` | Dropped |
| events_log | `set` | `set_number` |
| events_log | `opening_set_*` and `deciding_set_*` (coin toss winner, serving team, left side team) | `won_coin_toss`, `served_first` and `started_left` in `load_sets()` |
| events_log | `set_start_time`, `set_end_time`, `set_duration`, `set_final_home_score`, `set_final_away_score` | `set_start_time`, `set_end_time`, `duration_minutes` and `points_scored` in `load_sets()` |
| events_log | `home_team_starter_position_1` to `away_team_starter_position_6` | `zone_1` to `zone_6` in `load_sets()`, as player IDs instead of jersey numbers |
| events_log | `rally_start_time`, `rally_end_time`, `rally_point_winner` | `event_time`, `event_end_time`, `point_winner` |
| events_log | `libero_enters`, `libero_jersey_number`, `libero_substitute_jersey_number`, `substitute_in_jersey_number`, `substitute_out_jersey_number` | `player_in_jersey_number` and `player_out_jersey_number`, plus `player_in_id` and `player_out_id` |
| events_log | `challenge_at_home_score`, `challenge_at_away_score`, `current_home_score`, `current_away_score` | `home_score`, `away_score` |
| events_log | `challenge_approved` | `is_approved` (the field was a technical timeout's approval) |
| events_log | `requested` | `challenge_requested_time` |
| events_log | `is_exceptional` | `is_exceptional_substitution` |
| events_log | `verified_time`, `verified_method` | `is_verified` |
| events_log | `players`, `liberos_home`, `liberos_away` | One `newLibero` row per libero, with `player_id` and `jersey_number` |
| events_log | `home_team_p1` to `away_team_p6`, `serving_team`, `left_side` | Dropped. They were only filled on `manualChange` events, a scorer's correction. Those rows remain, with the corrected `home_score` and `away_score`. |
| events_log | `balance_*` | Dropped |
| events_log | `sanction_remark`, `sanction_staff_role`, `staff_first_name`, `staff_last_name`, `super_point_time`, `_id` | Dropped. `staff_type` and `is_super_point` remain. |

New columns:

- schedule: `venue_name`, `home_team_id`, `away_team_id`, `is_neutral_site`,
  `status`, and `parent_match_id` for LOVB and AU.
- pbp: `play_number`, `player_id`, `action_name` (the skill spelled out) and
  `serve_speed_ms`.
- player_info: `player_photo_url` and `team_logo_url`.
- player_boxscore: `player_id`.
- events_log: `event_number`, `player_id`, `jersey_number`, `player_in_id`,
  `player_out_id`, `is_libero`, `is_super_point` and `is_verified`.
- team_staff: `team_code`.

Values that changed:

- The schedule now includes upcoming matches, with `status` `scheduled`.
  Filter on `status == "completed"` for played matches only.
- `primary_position` is a word instead of a number: 1 is `libero`, 2
  `outside hitter`, 3 `opposite`, 4 `middle blocker` and 5 `setter`.
- The AU schedule has one row per match. The CSV repeated some matches,
  giving 251 rows for 139 matches.
- AU team names are cleaned up, such as `Team Valentin-Anderson` for
  `Team Valentin- Anderson`.
- MLV match 2145783, a neutral-site 2024 semi-final, lists home and away the
  other way round from the CSV.

## v1.0.1 (2026-02-01)

- Fixed a bug in `load_team_boxscore`.

## v1.0.0 (2026-01-31)

- Every loader now covers all supported leagues, selected with a `league`
  argument.

## v0.1.3 (2025-10-22)

- `load_player_boxscore` now shows substitutions correctly in the
  `set_starting_position` column.

## v0.1.2 (2025-10-20)

- Renamed the old `player_boxscore` dataset to `player_info`.
- Added new `load_player_boxscore` and `load_team_boxscore` functions.

## v0.1.1 (2025-08-12)

- Fixed typos across the documentation.
- Expanded the documentation.

## v0.1.0 (2025-07-15)

- Initial release.