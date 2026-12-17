"""Read the match and team roster subset used by VolleyStation .vsm files."""
from __future__ import annotations

import json
from pathlib import Path

from dvw_format import _stats, _apply_imported_stat


_POSITION = {0: "L", 1: "OH", 2: "OP", 3: "MB", 4: "S", 5: "OH"}
_SKILLS = {"A": "A", "B": "B", "S": "S", "R": "R", "E": "P"}


def _rotation(starting_lineup, players):
    positions = starting_lineup.get("positions", {}) if isinstance(starting_lineup, dict) else {}
    rotation = [str(positions.get(str(i), "")) for i in range(1, 7)]
    if all(number in players for number in rotation) and len(set(rotation)) == 6:
        return rotation
    return sorted(players, key=lambda number: (int(number), number))[:6]


def _team(source, default_name, lineup):
    if not isinstance(source, dict):
        raise ValueError("В файле VolleyStation отсутствуют данные команды.")
    name = str(source.get("name") or default_name).strip()
    players = {}
    raw_players = source.get("players", [])
    if not isinstance(raw_players, list):
        raise ValueError(f"Некорректный состав команды {name}.")
    libero_numbers = {str(value) for value in (source.get("libero") or [])}
    for raw in raw_players:
        if not isinstance(raw, dict):
            continue
        try:
            number = str(int(raw.get("shirtNumber")))
        except (TypeError, ValueError):
            continue
        first = str(raw.get("firstName") or "").strip()
        last = str(raw.get("lastName") or "").strip()
        player_name = " ".join(part for part in (first, last) if part) or f"Player {number}"
        try:
            position = int(raw.get("position", -1))
        except (TypeError, ValueError):
            position = -1
        pos = "L" if number in libero_numbers else _POSITION.get(position, "OH")
        if number in players:
            raise ValueError(f"В составе {name} повторяется номер игрока {number}.")
        players[number] = {"name": player_name, "pos": pos, "stats": _stats()}
    if len(players) < 6:
        raise ValueError(f"В составе {name} найдено меньше шести игроков.")
    return name, {
        "score": 0,
        "sets": 0,
        "color": "#e11d48" if default_name == "Home" else "#2563eb",
        "rotation": _rotation(lineup, players),
        "players": players,
    }


def read_vsm(path: str | Path) -> dict:
    """Convert a VolleyStation live-media match into a VolleyStats match project."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Не удалось прочитать файл VolleyStation .vsm: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("team"), dict):
        raise ValueError("Файл не содержит структуру матча VolleyStation (.vsm).")
    if data.get("gameType", "indoor") != "indoor":
        raise ValueError("VolleyStats пока импортирует только матчи в зале.")

    scout = data.get("scout") if isinstance(data.get("scout"), dict) else {}
    sets = scout.get("sets", [])
    if not isinstance(sets, list):
        raise ValueError("Некорректный список сетов в файле VolleyStation.")
    first_lineup = sets[0].get("startingLineup", {}) if sets and isinstance(sets[0], dict) else {}
    home_name, home = _team(data["team"].get("home"), "Home", first_lineup.get("home", {}))
    away_name, away = _team(data["team"].get("away"), "Guest", first_lineup.get("away", {}))
    if home_name.casefold() == away_name.casefold():
        away_name += " (Guest)"
    teams = {home_name: home, away_name: away}
    team_names = {"*": home_name, "a": away_name}
    set_history = []
    log = []

    for set_index, set_data in enumerate(sets, start=1):
        if not isinstance(set_data, dict):
            continue
        score = None
        events = set_data.get("events", [])
        if isinstance(events, list):
            for event in events:
                if not isinstance(event, dict):
                    continue
                event_score = event.get("score")
                if isinstance(event_score, dict):
                    score = event_score
                exchange = event.get("exchange", {})
                plays = exchange.get("plays", []) if isinstance(exchange, dict) else []
                if not isinstance(plays, list):
                    continue
                for play in plays:
                    if not isinstance(play, dict):
                        continue
                    side = team_names.get(str(play.get("team", "")))
                    skill = _SKILLS.get(str(play.get("skill", "")).upper())
                    if side is None or skill is None:
                        continue
                    number = str(play.get("player", "")).strip().lstrip("0") or "0"
                    player = teams[side]["players"].get(number)
                    if player is None:
                        continue
                    effect = str(play.get("effect", "")).strip()
                    _apply_imported_stat(player["stats"], skill, effect)
                    log.append(f"[SET{set_index}] {('H' if side == home_name else 'G')}{number}{skill}{effect}  {player['name']}")
        if isinstance(score, dict):
            try:
                home_score, away_score = int(score.get("home", 0)), int(score.get("away", 0))
            except (TypeError, ValueError):
                continue
            if home_score or away_score:
                set_history.append((set_index, home_score, away_score))
                if home_score > away_score:
                    home["sets"] += 1
                elif away_score > home_score:
                    away["sets"] += 1
                home["score"], away["score"] = home_score, away_score

    return {
        "format": "volley-stats-match-v2",
        "teams": teams,
        "set_history": set_history,
        "match_log": log,
        "current_set_num": max(1, min(5, len(sets) or 1)),
        "serving_team": home_name,
    }


def read_vsm_rosters(path: str | Path) -> dict[str, list[tuple[int, str, str]]]:
    """Read both rosters from VSM, retaining jersey, display name, and role."""
    data = read_vsm(path)
    result = {}
    for name, team in data["teams"].items():
        result[name] = [
            (int(number), player["name"], player["pos"])
            for number, player in sorted(team["players"].items(), key=lambda item: int(item[0]))
        ]
    return result
