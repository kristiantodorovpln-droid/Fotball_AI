
def analyze_matches(matches):
    """Извлича основна статистика от списък с футболни мачове."""

    results = []

    for match in matches:
        home_team = match.get("homeTeam", {}).get("name", "Неизвестен")
        away_team = match.get("awayTeam", {}).get("name", "Неизвестен")

        score = match.get("score", {}).get("fullTime", {})

        home_goals = score.get("home")
        away_goals = score.get("away")

        results.append({
            "Домакин": home_team,
            "Гост": away_team,
            "Голове домакин": home_goals,
            "Голове гост": away_goals,
            "Статус": match.get("status", "Неизвестен")
        })

    return results
