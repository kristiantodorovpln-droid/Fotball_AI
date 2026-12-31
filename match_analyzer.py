
def get_stat_value(team_statistics, stat_name):
    """
    Намира конкретна статистика за един отбор.
    """
    for item in team_statistics:
        if item.get("type") == stat_name:
            value = item.get("value")

            if value is None:
                return None

            try:
                return float(str(value).replace("%", ""))
            except (ValueError, TypeError):
                return None

    return None


def calculate_match_averages(matches):
    """
    Изчислява средни показатели:
    - за домакините;
    - за гостите;
    - общо за мача.
    """

    stat_names = {
        "Корнери": "Corner Kicks",
        "Жълти картони": "Yellow Cards",
        "Удари": "Total Shots",
        "Точни удари": "Shots on Goal",
        "xG": "expected_goals"
    }

    results = {
        "Домакини": {},
        "Гости": {},
        "Общо за мач": {}
    }

    for category in ["Домакини", "Гости", "Общо за мач"]:
        for name in stat_names:
            results[category][name] = {
                "total": 0,
                "count": 0
            }

    goals_total = 0
    goals_count = 0

    for match in matches:
        statistics = match.get("statistics", [])

        if len(statistics) < 2:
            continue

        home_stats = statistics[0].get("statistics", [])
        away_stats = statistics[1].get("statistics", [])

        for display_name, api_name in stat_names.items():
            home_value = get_stat_value(home_stats, api_name)
            away_value = get_stat_value(away_stats, api_name)

            if home_value is not None:
                results["Домакини"][display_name]["total"] += home_value
                results["Домакини"][display_name]["count"] += 1

            if away_value is not None:
                results["Гости"][display_name]["total"] += away_value
                results["Гости"][display_name]["count"] += 1

            if home_value is not None and away_value is not None:
                total = home_value + away_value
                results["Общо за мач"][display_name]["total"] += total
                results["Общо за мач"][display_name]["count"] += 1

        goals = match.get("goals", {})
        home_goals = goals.get("home")
        away_goals = goals.get("away")

        if home_goals is not None and away_goals is not None:
            goals_total += home_goals + away_goals
            goals_count += 1

    averages = {}

    for category, stats in results.items():
        averages[category] = {}

        for name, values in stats.items():
            count = values["count"]

            averages[category][name] = {
                "средно": round(values["total"] / count, 2)
                if count else None,
                "брой": count
            }

    averages["Общо за мач"]["Голове"] = {
        "средно": round(goals_total / goals_count, 2)
        if goals_count else None,
        "брой": goals_count
    }

    return averages
