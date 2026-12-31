
import os
import requests

from datetime import date, timedelta
from dotenv import load_dotenv

load_dotenv()
def check_api_token():
    token = os.getenv("FOOTBALL_DATA_TOKEN")
    return bool(token)
API_URL = "https://api.football-data.org/v4"


def get_headers():
    token = os.getenv("FOOTBALL_DATA_TOKEN")

    if not token:
        raise ValueError(
            "Липсва API ключ. Трябва да настроим ключа."
        )

    return {"X-Auth-Token": token}


def get_matches(competition="PL", days_back=30):
    """Зарежда мачове от избрано първенство."""

    today = date.today()
    date_from = today - timedelta(days=days_back)

    url = f"{API_URL}/competitions/{competition}/matches"

    params = {
        "dateFrom": date_from.isoformat(),
        "dateTo": today.isoformat()
    }

    response = requests.get(
        url,
        headers=get_headers(),
        params=params,
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    return data.get("matches", [])

def get_match_details(match_id):
    """Извлича подробности за конкретен мач."""

    url = f"{API_URL}/matches/{match_id}"

    response = requests.get(
        url,
        headers=get_headers(),
        timeout=20
    )

    response.raise_for_status()

    return response.json()

def get_available_match_data(match_id):
    """Проверява какви данни съдържа даден мач."""

    data = get_match_details(match_id)

    print("\n--- ПРОВЕРКА НА ФУТБОЛНИ ДАННИ ---")

    print("Домакин:",
          data.get("homeTeam", {}).get("name"))

    print("Гост:",
          data.get("awayTeam", {}).get("name"))

    print("Резултат:",
          data.get("score", {}).get("fullTime"))

    print("Налични основни полета:")

    for key in data.keys():
        print("-", key)

    print("---------------------------------")

    return data

from datetime import datetime, timedelta


def get_upcoming_matches(competition="PL", days_ahead=30):
    """Извлича предстоящи мачове за следващите дни."""

    today = datetime.now().date()
    end_date = today + timedelta(days=days_ahead)

    url = f"{API_URL}/competitions/{competition}/matches"

    params = {
        "dateFrom": today.isoformat(),
        "dateTo": end_date.isoformat(),
        "status": "SCHEDULED"
    }

    response = requests.get(
        url,
        headers=get_headers(),
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    return data.get("matches", [])
