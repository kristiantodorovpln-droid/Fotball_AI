
import time

from api_football import (
    get_recent_fixtures,
    get_fixture_statistics
)

from match_analyzer import calculate_match_averages


print("ЗАРЕЖДАМ МАЧОВЕТЕ...")

try:
    # Изтегляме мачовете от Висшата лига за сезон 2024
    fixtures = get_recent_fixtures(
        league_id=39,
        season=2024
    )

    # Оставяме само приключилите мачове
    finished = [
        match for match in fixtures
        if match.get("fixture", {}).get("status", {}).get("short")
        in ["FT", "AET", "PEN"]
    ]

    # Подреждаме от най-новите към най-старите
    finished.sort(
        key=lambda match: match.get("fixture", {}).get("date", ""),
        reverse=True
    )

    # Използваме само 3 мача, за да пестим API заявките
    selected_matches = finished[:3]

    if not selected_matches:
        print("Няма намерени приключили мачове.")
        raise SystemExit

    matches_for_analysis = []

    for match in selected_matches:
        fixture_id = match.get("fixture", {}).get("id")

        home_team = match.get("teams", {}).get("home", {}).get("name", "Домакин")
        away_team = match.get("teams", {}).get("away", {}).get("name", "Гост")

        print(f"\nИзтеглям: {home_team} - {away_team}")

        statistics = get_fixture_statistics(fixture_id)

        matches_for_analysis.append({
            "goals": match.get("goals", {}),
            "statistics": statistics
        })

        # Пауза между API заявките
        time.sleep(7)

    # Изчисляваме средните показатели
    averages = calculate_match_averages(matches_for_analysis)

    print("\n--- ПОДРОБЕН СТАТИСТИЧЕСКИ АНАЛИЗ ---")

    for category, stats in averages.items():
        print(f"\n{category.upper()}")

        for name, values in stats.items():
            average = values["средно"]
            count = values["брой"]

            print(
                f"{name}: {average} "
                f"(брой мачове с данни: {count})"
            )

    print("\nАНАЛИЗЪТ Е ЗАВЪРШЕН УСПЕШНО!")

except Exception as error:
    print(f"\nВъзникна грешка: {error}")
