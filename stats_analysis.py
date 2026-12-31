
def calculate_team_stats(matches):
    """Изчислява статистика и форма на отборите."""

    teams = {}

    sorted_matches = sorted(
        matches,
        key=lambda m: m.get("utcDate", "")
    )

    for match in sorted_matches:

        if match.get("status") != "FINISHED":
            continue

        home = match.get("homeTeam", {}).get("name")
        away = match.get("awayTeam", {}).get("name")

        score = match.get("score", {}).get("fullTime", {})

        home_goals = score.get("home")
        away_goals = score.get("away")

        if not home or not away:
            continue

        if home_goals is None or away_goals is None:
            continue

        for team in (home, away):

            if team not in teams:
                teams[team] = {
                    "Мачове": 0,
                    "Победи": 0,
                    "Равенства": 0,
                    "Загуби": 0,
                    "Вкарани голове": 0,
                    "Допуснати голове": 0,
                    "Точки": 0,
                    "Форма": []
                }

        teams[home]["Мачове"] += 1
        teams[away]["Мачове"] += 1

        teams[home]["Вкарани голове"] += home_goals
        teams[home]["Допуснати голове"] += away_goals

        teams[away]["Вкарани голове"] += away_goals
        teams[away]["Допуснати голове"] += home_goals

        if home_goals > away_goals:

            teams[home]["Победи"] += 1
            teams[home]["Точки"] += 3
            teams[away]["Загуби"] += 1

            teams[home]["Форма"].append("П")
            teams[away]["Форма"].append("З")

        elif home_goals < away_goals:

            teams[away]["Победи"] += 1
            teams[away]["Точки"] += 3
            teams[home]["Загуби"] += 1

            teams[away]["Форма"].append("П")
            teams[home]["Форма"].append("З")

        else:

            teams[home]["Равенства"] += 1
            teams[away]["Равенства"] += 1

            teams[home]["Точки"] += 1
            teams[away]["Точки"] += 1

            teams[home]["Форма"].append("Р")
            teams[away]["Форма"].append("Р")

    for team in teams:

        teams[team]["Форма"] = " - ".join(
            teams[team]["Форма"][-5:]
        )

    return teams
