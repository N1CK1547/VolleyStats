"""Read and write the supported DataVolley scout-file subset (.dvw)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re


def _clean(value: str) -> str:
    return str(value or "").replace(";", ",").replace("\r", " ").replace("\n", " ").strip()


def _read_text(path: str | Path) -> str:
    raw = Path(path).read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass

    # Legacy DVW files are often Windows-1251 in Russian environments. CP1252
    # can decode those bytes too, but silently turns Cyrillic names into mojibake.
    cyrillic = raw.decode("cp1251")
    cyrillic_letters = sum("\u0400" <= char <= "\u052f" for char in cyrillic)
    letter_count = sum(char.isalpha() for char in cyrillic)
    if cyrillic_letters >= 3 and cyrillic_letters / max(1, letter_count) >= 0.08:
        return cyrillic
    try:
        return raw.decode("cp1252")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _sections(text: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        line = line.strip("\ufeff\r\n")
        match = re.fullmatch(r"\[([^]]+)\]", line.strip())
        if match:
            current = match.group(1).upper()
            result.setdefault(current, [])
        elif current:
            result[current].append(line)
    return result


def _fields(line: str) -> list[str]:
    return line.split(";")


def _int(value, default=0):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def _stats():
    return {
        "att_tot": 0, "att_pts": 0, "att_err": 0,
        "blk_tot": 0, "blk_pts": 0, "blk_err": 0,
        "srv_tot": 0, "srv_pts": 0, "srv_err": 0,
        "rec_tot": 0, "rec_sharp": 0, "rec_prf": 0, "rec_err": 0,
        "pass_tot": 0, "pass_prf": 0, "pass_err": 0,
    }


def _parse_player_line(line: str):
    fields = _fields(line)
    if len(fields) < 11:
        return None
    number = _int(fields[2], -1)
    if number < 0:
        return None
    first, last = _clean(fields[10]), _clean(fields[9])
    name = " ".join(part for part in (first, last) if part) or f"Player {number}"
    special = fields[12].strip().upper() if len(fields) > 12 else ""
    pos = "L" if "L" in special else "OH"
    starting = _int(fields[3], 0) if len(fields) > 3 else 0
    return str(number), {"name": name, "pos": pos, "stats": _stats()}, starting


def _apply_imported_stat(stats, skill, evaluation):
    ev = evaluation
    if skill == "A":
        stats["att_tot"] += 1
        if ev == "#": stats["att_pts"] += 1
        elif ev == "=": stats["att_err"] += 1
    elif skill == "B":
        stats["blk_tot"] += 1
        if ev == "#": stats["blk_pts"] += 1
        elif ev == "=": stats["blk_err"] += 1
    elif skill == "S":
        stats["srv_tot"] += 1
        if ev == "#": stats["srv_pts"] += 1
        elif ev == "=": stats["srv_err"] += 1
    elif skill == "R":
        stats["rec_tot"] += 1
        if ev == "#": stats["rec_sharp"] += 1
        elif ev in ("+", "!"): stats["rec_prf"] += 1
        elif ev == "=": stats["rec_err"] += 1
    elif skill in ("P", "E"):
        stats["pass_tot"] += 1
        if ev in ("#", "+", "!"): stats["pass_prf"] += 1
        elif ev == "=": stats["pass_err"] += 1


def read_dvw(path: str | Path) -> dict:
    """Read teams, roster, set results and the common volleyball scout actions."""
    sections = _sections(_read_text(path))
    if "3DATAVOLLEYSCOUT" not in sections or "3TEAMS" not in sections:
        raise ValueError("The file does not contain DataVolley sections [3DATAVOLLEYSCOUT] and [3TEAMS].")

    raw_teams = []
    for line in sections.get("3TEAMS", []):
        if not line.strip():
            continue
        fields = _fields(line)
        if len(fields) >= 2 and fields[1].strip():
            raw_teams.append(fields)
    if len(raw_teams) < 2:
        raise ValueError("DataVolley file must contain two team rows in [3TEAMS].")

    team_names = [_clean(row[1]) or ("Home" if i == 0 else "Guest") for i, row in enumerate(raw_teams[:2])]
    if team_names[0].casefold() == team_names[1].casefold():
        team_names[1] += " (Guest)"
    teams = {}
    rotations = {"H": [None] * 6, "G": [None] * 6}
    roster_sections = (("H", "3PLAYERS-H", 0), ("G", "3PLAYERS-V", 1))
    for side, section, index in roster_sections:
        team_name = team_names[index]
        players = {}
        for line in sections.get(section, []):
            parsed = _parse_player_line(line)
            if not parsed:
                continue
            number, player, starting_position = parsed
            players[number] = player
            if 1 <= starting_position <= 6:
                rotations[side][starting_position - 1] = number
        if len(players) < 6:
            raise ValueError(f"Team {team_name} has fewer than six readable players in [{section}].")
        fallback = iter(sorted(players, key=lambda n: (int(n), n)))
        rotation = [num if num in players else next(fallback) for num in rotations[side]]
        if len(set(rotation)) != 6:
            rotation = list(dict.fromkeys(rotation))
            rotation.extend(n for n in sorted(players, key=lambda v: int(v)) if n not in rotation)
            rotation = rotation[:6]
        try:
            color_value = max(0, _int(raw_teams[index][5], 0xE11D48))
            color = f"#{color_value & 0xFFFFFF:06x}"
        except IndexError:
            color = "#e11d48" if side == "H" else "#2563eb"
        teams[team_name] = {"score": 0, "sets": 0, "color": color, "rotation": rotation, "players": players}

    # Official .dvw result rows record completed set scores as home-away.
    set_history = []
    for line in sections.get("3SET", []):
        fields = _fields(line)
        if not fields or fields[0].strip().lower() != "true":
            continue
        candidates = fields[1:]
        score = next((re.fullmatch(r"\s*(\d+)\s*[-–]\s*(\d+)\s*", val) for val in reversed(candidates)
                      if re.fullmatch(r"\s*(\d+)\s*[-–]\s*(\d+)\s*", val)), None)
        if score:
            a, b = int(score.group(1)), int(score.group(2))
            set_history.append((len(set_history) + 1, a, b))
            if a > b: teams[team_names[0]]["sets"] += 1
            elif b > a: teams[team_names[1]]["sets"] += 1

    log = []
    code_re = re.compile(r"^([*a])(\d{1,3})([ASRBEDPF])([A-Z])?([#\+\-=!/])")
    for line in sections.get("3SCOUT", []):
        raw_code = _fields(line)[0].strip()
        match = code_re.match(raw_code)
        if not match:
            continue
        sign, raw_num, raw_skill, _subtype, evaluation = match.groups()
        side = "H" if sign == "*" else "G"
        set_number = _int(_fields(line)[8], 0) if len(_fields(line)) > 8 else 0
        number = str(int(raw_num))
        name = team_names[0] if side == "H" else team_names[1]
        player = teams[name]["players"].get(number)
        if not player:
            continue
        skill = "P" if raw_skill == "E" else raw_skill
        if skill in ("A", "B", "S", "R", "P"):
            _apply_imported_stat(player["stats"], skill, evaluation)
            set_tag = f"[SET{set_number}] " if set_number > 0 else ""
            log.append(f"{set_tag}{side}{number}{skill}{evaluation}  {player['name']}")

    current_set = min(5, max(1, len(set_history) + 1))
    serving_team = team_names[0]
    for comment in sections.get("3COMMENTS", []):
        state = re.fullmatch(r"VOLLEYSTATS_STATE;(\d+);(\d+);(\d+);([HG])", comment.strip(), re.I)
        if state:
            current_set = min(5, max(1, int(state.group(1))))
            teams[team_names[0]]["score"] = int(state.group(2))
            teams[team_names[1]]["score"] = int(state.group(3))
            serving_team = team_names[0] if state.group(4).upper() == "H" else team_names[1]
            break
    return {
        "format": "volley-stats-match-v2", "teams": teams,
        "set_history": set_history, "match_log": log,
        "current_set_num": current_set, "serving_team": serving_team,
    }


def _team_side(value: str, team_names: list[str]):
    if value == "H" or value == "1": return 0
    if value == "G" or value == "2": return 1
    return None


def _iter_logged_actions(match_log, team_names):
    """Yield DataVolley action tuples from VolleyStats timeline entries."""
    action = re.compile(r"(?P<side>H|G|[12]:)?(?P<num>\d+)(?P<skill>[ABSRP])(?P<eval>[+#=]?)", re.I)
    linked = re.compile(r"^(H|G|[12]:)?\d+[ABSRP][+#=]?\((H|G|[12]:)?\d+[ABSRP][+#=]?\)$", re.I)
    current_set = 1
    for entry in reversed(match_log or []):
        value = re.sub(r"^\[\d{1,2}:\d{2}(?::\d{2})?\]\s*", "", str(entry)).strip().upper()
        set_tag = re.match(r"^\[SET(\d+)\]\s*", value)
        if set_tag:
            current_set = max(1, min(5, int(set_tag.group(1))))
            value = value[set_tag.end():]
        finished = re.search(r"(?:SET|СЕТ)\s*(\d+)\s*(?:FINISHED|ЗАВЕРШЁН|ЗАВЕРШЕН)", value)
        if finished:
            current_set = max(current_set, min(5, int(finished.group(1)) + 1))
            continue
        mlink = linked.match(value)
        if mlink:
            tokens = list(action.finditer(value))
            for m in tokens[:2]:
                token = m.groupdict(); token["set_number"] = current_set; yield token
            continue
        m = action.match(value)
        if m:
            token = m.groupdict(); token["set_number"] = current_set; yield token


def _to_dvw_code(token, team_names):
    side_tag = (token.get("side") or "").upper()
    if side_tag.endswith(":"):
        side_tag = side_tag[0]
    side_index = _team_side(side_tag, team_names)
    if side_index is None:
        return None
    skill = token["skill"].upper()
    if skill == "P": skill = "E"
    # DataVolley expects a skill type between the skill and the evaluation.
    subtype = {"A": "H", "B": "M", "S": "M", "R": "M", "E": "H"}.get(skill, "H")
    return f"{'*' if side_index == 0 else 'a'}{int(token['num']):02d}{skill}{subtype}{token.get('eval') or '/'}"


def _player_row(side_index, seq, number, player, rotation):
    name = _clean(player.get("name", f"Player {number}"))
    parts = name.split()
    first, last = (" ".join(parts[:-1]), parts[-1]) if len(parts) > 1 else (name, "")
    jersey = int(number)
    start = str(rotation.index(str(number)) + 1) if str(number) in rotation else "*"
    fields = ["0", str(seq), str(jersey), start, "*", "*", "*", "", f"{'H' if side_index == 0 else 'G'}{jersey}",
              last, first, "", "L" if player.get("pos") == "L" else "", "1" if player.get("pos") == "L" else "", "False", "", "", ""]
    return ";".join(fields)


def write_dvw(project: dict, path: str | Path) -> None:
    """Write a DataVolley text scout with VolleyStats roster, result and logged actions."""
    teams = project.get("teams")
    if not isinstance(teams, dict) or len(teams) != 2:
        raise ValueError("A match with exactly two teams is required for DataVolley export.")
    team_names = list(teams)
    now = datetime.now()
    date = now.strftime("%m/%d/%Y")
    lines = [
        "[3DATAVOLLEYSCOUT]", "FILEFORMAT: 2.0", f"GENERATOR-DAY: {now.strftime('%m/%d/%Y %H.%M.%S')}",
        "GENERATOR-IDP: DVW", "GENERATOR-PRG: VolleyStats", "GENERATOR-REL: 1.0", "GENERATOR-VER: Free",
        "GENERATOR-NAM: VolleyStats", f"LASTCHANGE-DAY: {now.strftime('%m/%d/%Y %H.%M.%S')}",
        "LASTCHANGE-IDP: DVW", "LASTCHANGE-PRG: VolleyStats", "LASTCHANGE-REL: 1.0", "LASTCHANGE-VER: Free", "LASTCHANGE-NAM: VolleyStats",
        "[3MATCH]", f"{date};;{now.year}/{now.year + 1};VolleyStats;Friendly;;;;1;1;Z;0;",
        ";;12345;;;;;;", "[3TEAMS]",
    ]
    team_codes = ["HST", "GST"]
    for i, team_name in enumerate(team_names):
        team = teams[team_name]
        color = int(str(team.get("color", "#e11d48")).lstrip("#"), 16)
        lines.append(f"{team_codes[i]};{_clean(team_name)};{int(team.get('sets', 0))};;;{color};")
    side_serving = "H" if project.get("serving_team") == team_names[0] else "G"
    state_comment = f"VOLLEYSTATS_STATE;{max(1, min(5, int(project.get('current_set_num', 1))))};{int(teams[team_names[0]].get('score', 0))};{int(teams[team_names[1]].get('score', 0))};{side_serving}"
    lines += ["[3MORE]", ";;;;;;", ";0;0;", "[3COMMENTS]", "Exported by VolleyStats", state_comment, "[3SET]"]
    history = list(project.get("set_history") or [])
    for i in range(5):
        if i < len(history):
            _set_no, a, b = history[i]
            lines.append(f"True;;;;{int(a)}-{int(b)};0;")
        else:
            lines.append("True;;;;;;")
    for index, section in enumerate(("3PLAYERS-H", "3PLAYERS-V")):
        side_index = index
        team = teams[team_names[index]]
        lines.append(f"[{section}]")
        players = team.get("players", {})
        for seq, number in enumerate(sorted(players, key=lambda x: (int(x), x)), start=1):
            lines.append(_player_row(side_index, seq, number, players[number], team.get("rotation", [])))
    lines += ["[3ATTACKCOMBINATION]", "[3SETTERCALL]", "[3WINNINGSYMBOLS]", "[3RESERVE]", "[3SCOUT]"]
    for token in _iter_logged_actions(project.get("match_log", []), team_names):
        side_tag = (token.get("side") or "").upper()
        if not side_tag:
            number = str(int(token["num"]))
            matching_sides = [i for i, name in enumerate(team_names)
                              if number in teams[name].get("players", {})]
            if len(matching_sides) != 1:
                continue
            token["side"] = "H" if matching_sides[0] == 0 else "G"
        code = _to_dvw_code(token, team_names)
        if not code:
            continue
        # DVW scout columns: code, phase fields, coordinates, time, set, setter positions,
        # video references, and the two six-player court rotations.
        fields = [""] * 27
        fields[0] = code
        fields[8] = str(token.get("set_number", 1))
        lines.append(";".join(fields))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
