
from api_football import get_fixtures, get_fixture_statistics

try:
    print("ТЪРСЯ МАЧОВЕ ОТ СЕЗОН 2024...")

    matches = get_fixtures()

    if not matches:
        print("Няма намерени мачове.")
    else:
        match = matches[-1]

        fixture_id = match["fixture"]["id"]
        home = match["teams"]["home"]["name"]
        away = match["teams"]["away"]["name"]

        print(f"\nМач: {home} - {away}")
        print(f"Fixture ID: {fixture_id}")

        print("\nИЗТЕГЛЯМ СТАТИСТИКИТЕ...")

        statistics = get_fixture_statistics(fixture_id)

        if not statistics:
            print("За този мач няма налични статистики.")
        else:
            for team in statistics:
                print(f"\nОтбор: {team['team']['name']}")

                for stat in team["statistics"]:
                    print(
                        f"{stat['type']}: {stat['value']}"
                    )

except Exception as error:
    print("Възникна грешка:", error)
