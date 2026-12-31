
import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

API_FOOTBALL_URL = "https://v3.football.api-sports.io"


def get_api_football_headers():
    """Взема API ключа от .env."""

    api_key = os.getenv("API_FOOTBALL_KEY")

    if not api_key:
        raise ValueError(
            "Липсва API_FOOTBALL_KEY във файла .env"
        )

    return {
        "x-apisports-key": api_key
    }


def get_current_season():
    """Връща текущата календарна година."""

    return datetime.now().year


def check_api_football():
    """Проверява връзката с API-Football."""

    url = f"{API_FOOTBALL_URL}/status"

    response = requests.get(
        url,
        headers=get_api_football_headers(),
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("errors"):
        raise ValueError(
            f"API грешка: {data['errors']}"
        )

    return data


def get_recent_fixtures(league_id=39, season=None):
    """Извлича мачове от избраната лига и сезон."""

    if season is None:
        season = get_current_season()

    url = f"{API_FOOTBALL_URL}/fixtures"

    params = {
        "league": league_id,
        "season": season
    }

    response = requests.get(
        url,
        headers=get_api_football_headers(),
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("errors"):
        raise ValueError(
            f"API грешка: {data['errors']}"
        )

    return data.get("response", [])


def get_fixture_statistics(fixture_id):
    """Извлича статистиките за конкретен мач."""

    url = f"{API_FOOTBALL_URL}/fixtures/statistics"

    params = {
        "fixture": fixture_id
    }

    response = requests.get(
        url,
        headers=get_api_football_headers(),
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("errors"):
        raise ValueError(
            f"API грешка: {data['errors']}"
        )

    return data.get("response", [])


def get_fixtures(league=39, season=None):
    """Допълнителна функция за извличане на мачове."""

    if season is None:
        season = get_current_season()

    return get_recent_fixtures(
        league_id=league,
        season=season
    )
