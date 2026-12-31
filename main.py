
import streamlit as st
import pandas as pd
import time

from datetime import datetime
from zoneinfo import ZoneInfo

from data import get_matches, get_upcoming_matches
from analyzer import analyze_matches
from stats_analysis import calculate_team_stats
from api_football import (
    get_recent_fixtures,
    get_fixture_statistics
)
from match_analyzer import calculate_match_averages


# ==================================================
# НАСТРОЙКИ
# ==================================================

st.set_page_config(
    page_title="Fotball AI",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Fotball AI")
st.write(
    "Футболна статистика, исторически резултати "
    "и анализ на представянето на отборите."
)


# ==================================================
# ИЗБОР НА ПЪРВЕНСТВО И ПЕРИОД
# ==================================================

st.header("📊 Основни футболни данни")

league_options = {
    "Висша лига - Англия": "PL",
    "Ла Лига - Испания": "PD",
    "Бундеслига - Германия": "BL1",
    "Серия А - Италия": "SA",
    "Лига 1 - Франция": "FL1"
}

league_label = st.selectbox(
    "Избери първенство:",
    list(league_options.keys())
)

league = league_options[league_label]

days_back = st.selectbox(
    "Исторически период:",
    [7, 14, 30, 60, 90],
    index=2
)


# ==================================================
# ЗАРЕЖДАНЕ НА МАЧОВЕ
# ==================================================

if st.button("Зареди мачовете"):

    try:
        with st.spinner("Зареждам мачовете..."):

            matches = get_matches(
                competition=league,
                days_back=days_back
            )

            st.session_state["matches"] = matches
            st.session_state["team_stats"] = (
                calculate_team_stats(matches)
            )

        st.success("Мачовете са заредени успешно!")

    except Exception as e:
        st.error(f"Грешка при зареждане: {e}")


matches = st.session_state.get("matches", [])

team_stats = st.session_state.get("team_stats", {})


# ==================================================
# РЕЗУЛТАТИ ОТ МАЧОВЕТЕ
# ==================================================

if matches:

    st.divider()
    st.header("⚽ Резултати от мачовете")

    analyzed_matches = analyze_matches(matches)

    if analyzed_matches:

        matches_df = pd.DataFrame(analyzed_matches)

        st.dataframe(
            matches_df,
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# СТАТИСТИКА НА ОТБОРИТЕ
# ==================================================

if team_stats:

    st.divider()
    st.header("📈 Статистика на отборите")

    stats_df = pd.DataFrame.from_dict(
        team_stats,
        orient="index"
    )

    stats_df.index.name = "Отбор"

    st.dataframe(
        stats_df,
        use_container_width=True
    )

    if "Точки" in stats_df.columns:

        st.subheader("Точки")

        st.bar_chart(
            stats_df["Точки"].sort_values(
                ascending=False
            )
        )

    if "Вкарани голове" in stats_df.columns:

        st.subheader("Вкарани голове")

        st.bar_chart(
            stats_df["Вкарани голове"].sort_values(
                ascending=False
            )
        )


# ==================================================
# ТОП 5 ОТБОРА
# ==================================================

if team_stats:

    st.divider()
    st.subheader("🏆 Топ 5 по вкарани голове")

    top_teams = sorted(
        team_stats.items(),
        key=lambda item: item[1]["Вкарани голове"],
        reverse=True
    )[:5]

    top_df = pd.DataFrame([
        {
            "Отбор": name,
            "Вкарани голове": stats["Вкарани голове"]
        }
        for name, stats in top_teams
    ])

    st.bar_chart(
        top_df.set_index("Отбор")
    )


# ==================================================
# СРАВНЕНИЕ НА ОТБОРИ
# ==================================================

if team_stats:

    st.divider()
    st.header("🔍 Сравнение на отбори")

    team_names = sorted(team_stats.keys())

    if len(team_names) >= 2:

        col1, col2 = st.columns(2)

        with col1:

            team1 = st.selectbox(
                "Първи отбор:",
                team_names,
                key="comparison_team1"
            )

        with col2:

            team2_options = [
                team for team in team_names
                if team != team1
            ]

            team2 = st.selectbox(
                "Втори отбор:",
                team2_options,
                key="comparison_team2"
            )

        comparison_df = pd.DataFrame({
            team1: team_stats[team1],
            team2: team_stats[team2]
        })

        st.dataframe(
            comparison_df,
            use_container_width=True
        )


# ==================================================
# ПОДРОБЕН СТАТИСТИЧЕСКИ АНАЛИЗ
# ==================================================

st.divider()
st.header("📊 Подробен статистически анализ")

if st.button("Зареди подробния статистически анализ"):

    try:

        with st.spinner("Изтеглям статистиките..."):

            fixtures = get_recent_fixtures(
                league_id=39,
                season=2024
            )

            finished = [
                match for match in fixtures
                if match.get("fixture", {}).get(
                    "status", {}
                ).get("short") in ["FT", "AET", "PEN"]
            ]

            finished.sort(
                key=lambda match: match.get(
                    "fixture", {}
                ).get("date", ""),
                reverse=True
            )

            selected_matches = finished[:3]

            analyzed_data = []

            for index, match in enumerate(selected_matches):

                fixture_id = match.get(
                    "fixture", {}
                ).get("id")

                statistics = get_fixture_statistics(
                    fixture_id
                )

                analyzed_data.append({
                    "goals": match.get("goals", {}),
                    "statistics": statistics
                })

                if index < len(selected_matches) - 1:
                    time.sleep(7)

            averages = calculate_match_averages(
                analyzed_data
            )

            st.session_state["detailed_averages"] = averages

    except Exception as e:
        st.error(f"Грешка: {e}")


averages = st.session_state.get("detailed_averages")

if averages:

    for section, values in averages.items():

        st.subheader(section)

        if values:

            df = pd.DataFrame(
                list(values.items()),
                columns=[
                    "Показател",
                    "Средна стойност"
                ]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            numeric_values = {
                key: value
                for key, value in values.items()
                if isinstance(value, (int, float))
            }

            if numeric_values:

                st.bar_chart(
                    pd.Series(numeric_values)
                )


# ==================================================
# ПРЕДСТОЯЩИ МАЧОВЕ
# ==================================================

st.divider()
st.header("📅 Предстоящи футболни мачове")

calendar_label = st.selectbox(
    "Избери първенство за календара:",
    list(league_options.keys()),
    key="calendar_league"
)

calendar_league = league_options[calendar_label]

days_ahead = st.selectbox(
    "Колко дни напред?",
    [7, 14, 30],
    index=2
)

if st.button("Зареди предстоящите мачове"):

    try:

        with st.spinner("Зареждам календара..."):

            upcoming_matches = get_upcoming_matches(
                competition=calendar_league,
                days_ahead=days_ahead
            )

            st.session_state["upcoming_matches"] = (
                upcoming_matches
            )

            st.session_state["calendar_loaded_at"] = (
                datetime.now(
                    ZoneInfo("Europe/Sofia")
                ).strftime("%d.%m.%Y %H:%M")
            )

    except Exception as e:
        st.error(f"Грешка при зареждане: {e}")


upcoming_matches = st.session_state.get(
    "upcoming_matches", []
)

if upcoming_matches:

    calendar_data = []

    for match in upcoming_matches:

        home = match.get(
            "homeTeam", {}
        ).get("name", "Неизвестен отбор")

        away = match.get(
            "awayTeam", {}
        ).get("name", "Неизвестен отбор")

        utc_date = match.get("utcDate")

        if utc_date:

            match_datetime = datetime.fromisoformat(
                utc_date.replace("Z", "+00:00")
            )

            bulgarian_datetime = match_datetime.astimezone(
                ZoneInfo("Europe/Sofia")
            )

            match_date = bulgarian_datetime.strftime(
                "%d.%m.%Y"
            )

            match_time = bulgarian_datetime.strftime(
                "%H:%M"
            )

        else:

            match_date = "Неизвестна дата"
            match_time = "Неизвестен час"

        venue = match.get("venue") or "Няма информация"

        calendar_data.append({
            "Дата": match_date,
            "Час (България)": match_time,
            "Домакин": home,
            "Гост": away,
            "Стадион": venue,
            "Статус": match.get("status", "")
        })

    calendar_df = pd.DataFrame(calendar_data)

    st.success(
        f"Намерени мачове: {len(calendar_df)}"
    )

    st.caption(
        "Последно обновяване: "
        + st.session_state.get(
            "calendar_loaded_at", "Неизвестно"
        )
    )

    st.dataframe(
        calendar_df,
        use_container_width=True,
        hide_index=True
    )

elif "upcoming_matches" in st.session_state:

    st.info(
        "Няма намерени предстоящи мачове."
    )


# ==================================================
# ПРОФИЛ НА ОТБОР
# ==================================================

st.divider()
st.header("🏟️ Подробен профил на отбор")

if team_stats:

    profile_team = st.selectbox(
        "Избери отбор:",
        sorted(team_stats.keys()),
        key="profile_team"
    )

    stats = team_stats[profile_team]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Мачове", stats.get("Мачове", 0))

    with col2:
        st.metric("Победи", stats.get("Победи", 0))

    with col3:
        st.metric("Равенства", stats.get("Равенства", 0))

    with col4:
        st.metric("Загуби", stats.get("Загуби", 0))

    st.subheader("Голове и точки")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Вкарани голове",
            stats.get("Вкарани голове", 0)
        )

    with col2:
        st.metric(
            "Допуснати голове",
            stats.get("Допуснати голове", 0)
        )

    with col3:
        st.metric(
            "Точки",
            stats.get("Точки", 0)
        )

    st.subheader("Последна форма")

    st.write(
        stats.get("Форма", "Няма данни")
    )


# ==================================================
# ИСТОРИЯ НА ПРЕДСТАВЯНЕТО
# ==================================================

st.divider()
st.header("📉 История на представянето")

if matches and team_stats:

    history_team = st.selectbox(
        "Избери отбор:",
        sorted(team_stats.keys()),
        key="history_team"
    )

    history = []

    for match in matches:

        if match.get("status") != "FINISHED":
            continue

        home = match.get(
            "homeTeam", {}
        ).get("name")

        away = match.get(
            "awayTeam", {}
        ).get("name")

        if history_team not in [home, away]:
            continue

        score = match.get("score", {}).get(
            "fullTime", {}
        )

        home_goals = score.get("home")
        away_goals = score.get("away")

        if home_goals is None or away_goals is None:
            continue

        if history_team == home:

            goals_for = home_goals
            goals_against = away_goals
            opponent = away

        else:

            goals_for = away_goals
            goals_against = home_goals
            opponent = home

        if goals_for > goals_against:
            result = "Победа"

        elif goals_for == goals_against:
            result = "Равенство"

        else:
            result = "Загуба"

        history.append({
            "Дата": match.get("utcDate", "")[:10],
            "Съперник": opponent,
            "Вкарани голове": goals_for,
            "Допуснати голове": goals_against,
            "Резултат": result
        })

    if history:

        history_df = pd.DataFrame(history)

        history_df["Дата"] = pd.to_datetime(
            history_df["Дата"],
            errors="coerce"
        )

        history_df = history_df.sort_values("Дата")

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Голове по мачове")

        st.line_chart(
            history_df.set_index("Дата")[
                ["Вкарани голове", "Допуснати голове"]
            ]
        )

        st.subheader("Резултати")

        result_counts = (
            history_df["Резултат"]
            .value_counts()
            .reindex(
                ["Победа", "Равенство", "Загуба"],
                fill_value=0
            )
        )

        st.bar_chart(result_counts)

    else:

        st.info("Няма намерени завършени мачове.")


# ==================================================
# АНАЛИЗ НА МАЧ МЕЖДУ ДВА ОТБОРА
# ==================================================

st.divider()
st.header("🧠 Анализ на мач")

st.write(
    "Избери два отбора, за да сравниш "
    "историческото им представяне."
)

if team_stats and len(team_stats) >= 2:

    all_team_names = sorted(team_stats.keys())

    col1, col2 = st.columns(2)

    with col1:

        home_team = st.selectbox(
            "🏠 Домакин",
            all_team_names,
            key="match_home_team"
        )

    with col2:

        away_options = [
            team for team in all_team_names
            if team != home_team
        ]

        away_team = st.selectbox(
            "✈️ Гост",
            away_options,
            key="match_away_team"
        )

    if st.button(
        "🔍 Анализирай мача",
        key="analyze_selected_match"
    ):

        home_stats = team_stats[home_team]
        away_stats = team_stats[away_team]

        def get_stat(stats, possible_names):
            for name in possible_names:
                if name in stats:
                    return stats[name]
            return 0

        home_played = get_stat(
            home_stats,
            ["Мачове", "Изиграни мачове", "played"]
        )

        away_played = get_stat(
            away_stats,
            ["Мачове", "Изиграни мачове", "played"]
        )

        home_wins = get_stat(
            home_stats,
            ["Победи", "wins"]
        )

        away_wins = get_stat(
            away_stats,
            ["Победи", "wins"]
        )

        home_draws = get_stat(
            home_stats,
            ["Равенства", "draws"]
        )

        away_draws = get_stat(
            away_stats,
            ["Равенства", "draws"]
        )

        home_losses = get_stat(
            home_stats,
            ["Загуби", "losses"]
        )

        away_losses = get_stat(
            away_stats,
            ["Загуби", "losses"]
        )

        home_goals = get_stat(
            home_stats,
            ["Вкарани голове", "goals_for"]
        )

        away_goals = get_stat(
            away_stats,
            ["Вкарани голове", "goals_for"]
        )

        home_conceded = get_stat(
            home_stats,
            ["Допуснати голове", "goals_against"]
        )

        away_conceded = get_stat(
            away_stats,
            ["Допуснати голове", "goals_against"]
        )

        home_points = get_stat(
            home_stats,
            ["Точки", "points"]
        )

        away_points = get_stat(
            away_stats,
            ["Точки", "points"]
        )

        st.subheader(
            f"{home_team} срещу {away_team}"
        )

        comparison = pd.DataFrame({
            home_team: [
                home_played,
                home_wins,
                home_draws,
                home_losses,
                home_goals,
                home_conceded,
                home_points
            ],
            away_team: [
                away_played,
                away_wins,
                away_draws,
                away_losses,
                away_goals,
                away_conceded,
                away_points
            ]
        }, index=[
            "Мачове",
            "Победи",
            "Равенства",
            "Загуби",
            "Вкарани голове",
            "Допуснати голове",
            "Точки"
        ])

        st.subheader("📊 Историческо сравнение")

        st.dataframe(
            comparison,
            use_container_width=True
        )

        st.subheader("⚽ Средни голове на мач")

        if home_played > 0 and away_played > 0:

            home_avg = home_goals / home_played
            away_avg = away_goals / away_played

            home_conceded_avg = (
                home_conceded / home_played
            )

            away_conceded_avg = (
                away_conceded / away_played
            )

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    f"{home_team} - вкарани",
                    f"{home_avg:.2f}"
                )

                st.metric(
                    f"{home_team} - допуснати",
                    f"{home_conceded_avg:.2f}"
                )

            with col2:

                st.metric(
                    f"{away_team} - вкарани",
                    f"{away_avg:.2f}"
                )

                st.metric(
                    f"{away_team} - допуснати",
                    f"{away_conceded_avg:.2f}"
                )

            st.subheader("📈 Сравнение на головете")

            goals_comparison = pd.DataFrame({
                "Отбор": [home_team, away_team],
                "Вкарани голове": [
                    home_avg,
                    away_avg
                ],
                "Допуснати голове": [
                    home_conceded_avg,
                    away_conceded_avg
                ]
            })

            st.bar_chart(
                goals_comparison.set_index("Отбор")
            )

            st.subheader("🧠 Статистически анализ")

            if home_avg > away_avg:

                st.info(
                    f"{home_team} има по-висока "
                    "средна резултатност в наличните данни."
                )

            elif away_avg > home_avg:

                st.info(
                    f"{away_team} има по-висока "
                    "средна резултатност в наличните данни."
                )

            else:

                st.info(
                    "Двата отбора имат еднаква "
                    "средна резултатност."
                )

            if home_conceded_avg < away_conceded_avg:

                st.info(
                    f"{home_team} има по-нисък "
                    "среден брой допуснати голове."
                )

            elif away_conceded_avg < home_conceded_avg:

                st.info(
                    f"{away_team} има по-нисък "
                    "среден брой допуснати голове."
                )

            else:

                st.info(
                    "Двата отбора допускат еднакъв "
                    "среден брой голове."
                )

            st.caption(
                "Анализът използва исторически резултати "
                "и не представлява прогноза за бъдещ мач."
            )

        else:

            st.warning(
                "Няма достатъчно исторически мачове "
                "за пълно сравнение."
            )

else:

    st.info(
        "Първо зареди историческите мачове, "
        "за да използваш анализатора."
    )


# ==================================================
# КРАЙ
# ==================================================

st.divider()

st.caption(
    "Fotball AI | Футболна статистика и образователен анализ"
)
