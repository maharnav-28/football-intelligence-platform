import streamlit as st
import pickle
import pandas as pd
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
st.set_page_config(
    page_title="Football Intelligence Platform",
    page_icon="⚽",
    layout="wide"
)
with open("clubdata/football_model.pkl", "rb") as f:
    model = pickle.load(f)
page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Match Prediction",
        "Match Analytics",
        "Elo Analytics",
        "Player Analytics",
        "Messi vs Ronaldo",
        "Live Football Data"
    ]
)
@st.cache_data(ttl=300)
def get_standings(url, headers):
    response = requests.get(
        url,
        headers=headers,
        timeout=10,
        verify=False
    )

    return response.json()
if page == "Home":

    st.title("⚽ Football Intelligence Platform")
    st.markdown("""
    <style>
    .stApp {
        background:
            linear-gradient(
                rgba(0,0,0,0.55),
                rgba(0,0,0,0.55)
            ),
            url("https://wallpapercave.com/wp/wp7643221.jpg");

        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    </style>
    """, unsafe_allow_html=True)
    st.caption(
        "A football analytics and machine learning dashboard built using Python, Streamlit, Pandas, Matplotlib and Scikit-Learn."
    )

  

    st.subheader("🚀 Features")

    st.markdown("""
    - 📊 Match Analytics
    - 📈 Elo Analytics
    - 👤 Player Analytics
    - 🐐 Messi vs Ronaldo Analytics
    - 🤖 Match Prediction
    - 🌍 Live Football Data
    """) 

    st.divider()

    st.success(
        "Explore football data, player performance, club strength and machine learning based match predictions."
    )
elif page == "Match Analytics":

    st.title("📊 Match Analytics")
    df = pd.read_csv("clubdata/Matches.csv")

    st.subheader("Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Matches",
        f"{len(df):,}"
    )

    col2.metric(
        "Total Teams",
        df["HomeTeam"].nunique()
    )

    col3.metric(
        "Total Leagues",
        df["Division"].nunique()
    )

    st.write(
    f"📅 Date Range: {df['MatchDate'].min()} → {df['MatchDate'].max()}"
    )
    st.divider()
    st.subheader("Match Outcome Distribution")

    result_pct = (
        df["FTResult"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Home Wins",
        f"{result_pct['H']}%"
    )

    col2.metric(
        "Away Wins",
        f"{result_pct['A']}%"
    )

    col3.metric(
        "Draws",
        f"{result_pct['D']}%"
    )
    import matplotlib.pyplot as plt

    st.subheader("Match Outcomes (2000-2025)")

    fig, ax = plt.subplots(figsize=(4,2.5))

    result_pct.plot(
        kind="bar",
        ax=ax
    )

    ax.set_title("Match Outcomes (2000-2025)")
    ax.set_ylabel("Percentage")

    st.pyplot(fig, use_container_width=False)
    home_adv = (
    df.groupby("Division")["FTResult"]
      .apply(lambda x: (x == "H").mean() * 100)
      .sort_values(ascending=False)
    )
    st.subheader("🏟️ Top 10 Leagues by Home Win Percentage")
    fig, ax = plt.subplots(figsize=(4,2.5))

    home_adv.head(10).plot(
        kind="bar",
        ax=ax
    )

    ax.set_title("Top 10 Leagues by Home Win %")
    ax.set_ylabel("Home Win Percentage")

    st.pyplot(fig, use_container_width=False)
    club_stats = pd.DataFrame()

    club_stats["Matches"] = df["HomeTeam"].value_counts()

    club_stats["HomeWins"] = (
        df[df["FTResult"] == "H"]["HomeTeam"]
        .value_counts()
    )

    club_stats["HomeWinPct"] = (
        club_stats["HomeWins"]
        / club_stats["Matches"] * 100
    )

    club_stats_filtered = club_stats[
        club_stats["Matches"] >= 200
    ]

    attack_stats = (
        df.groupby("HomeTeam")["FTHome"]
        .agg(["count", "mean"])
    )

    attack_stats.columns = [
        "Matches",
        "GoalsScored"
    ]

    attack_stats = attack_stats[
        attack_stats["Matches"] >= 200
    ]

    defense_stats = (
        df.groupby("HomeTeam")["FTAway"]
        .agg(["count", "mean"])
    )

    defense_stats.columns = [
        "Matches",
        "GoalsConceded"
    ]

    defense_stats = defense_stats[
        defense_stats["Matches"] >= 200
    ]

    club_power = club_stats_filtered.copy()

    club_power["GoalsScored"] = (
        attack_stats["GoalsScored"]
    )

    club_power["GoalsConceded"] = (
        defense_stats["GoalsConceded"]
    )

    club_power["StrengthScore"] = (
        club_power["HomeWinPct"]
        + club_power["GoalsScored"] * 10
        - club_power["GoalsConceded"] * 10
    )
    st.subheader("🏆 Top 10 Strongest Clubs")

    top_clubs = (
        club_power
        .sort_values(
            "StrengthScore",
            ascending=False
        )
        .head(10)
    )

    display_clubs = top_clubs.copy()

    display_clubs["StrengthScore"] = display_clubs["StrengthScore"].round(2)
    display_clubs["HomeWinPct"] = display_clubs["HomeWinPct"].round(2)
    display_clubs["GoalsScored"] = display_clubs["GoalsScored"].round(2)
    display_clubs["GoalsConceded"] = display_clubs["GoalsConceded"].round(2)

    st.dataframe(
        display_clubs[
            [
                "StrengthScore",
                "HomeWinPct",
                "GoalsScored",
                "GoalsConceded"
            ]
        ]
    )
    st.subheader("⚔️ Best Attacking Clubs")
    top_attack = (
        attack_stats
        .sort_values(
            "GoalsScored",
            ascending=False
        )
        .head(10)
    )

    display_attack = top_attack.copy()

    display_attack["GoalsScored"] = (
        display_attack["GoalsScored"]
        .round(2)
    )

    st.dataframe(
        display_attack[
            ["GoalsScored"]
        ]
    )
    st.subheader("🛡️ Best Defensive Clubs")
    top_defense = (
        defense_stats
        .sort_values(
            "GoalsConceded",
            ascending=True
        )
        .head(10)
    )

    display_defense = top_defense.copy()

    display_defense["GoalsConceded"] = (
        display_defense["GoalsConceded"]
        .round(2)
    )

    st.dataframe(
        display_defense[
            ["GoalsConceded"]
        ]
    )
    st.subheader("🏠 Top Clubs by Home Win %")

    top_home_win = (
        club_stats_filtered
        .sort_values(
            "HomeWinPct",
            ascending=False
        )
        .head(10)
    )

    display_home_win = top_home_win.copy()

    display_home_win["HomeWinPct"] = (
        display_home_win["HomeWinPct"]
        .round(2)
    )

    st.dataframe(
        display_home_win[
            ["Matches", "HomeWinPct"]
        ]
    )
elif page == "Elo Analytics":
    st.title("📈 Elo Analytics")

    elo = pd.read_csv("clubdata/EloRatings.csv")
    elo["date"] = pd.to_datetime(elo["date"])

    st.subheader("📊 Elo Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        f"{len(elo):,}"
    )

    col2.metric(
        "Total Clubs",
        elo["club"].nunique()
    )

    col3.metric(
        "Countries",
        elo["country"].nunique()
    )
    peak_clubs = elo.loc[
    elo.groupby("club")["elo"].idxmax()
    ]
    st.divider()
    st.subheader("🏆 Highest Elo Ratings Ever")

    st.dataframe(
        peak_clubs
        .sort_values(
            "elo",
            ascending=False
        )
        .head(10)
    )
    import matplotlib.pyplot as plt
    top_clubs = [
    "Real Madrid",
    "Barcelona",
    "Bayern Munich",
    "Liverpool",
    "Man City"
    ] 
    fig, ax = plt.subplots(figsize=(6,4))

    for club in top_clubs:
        club_data = elo[elo["club"] == club]

        ax.plot(
            club_data["date"],
            club_data["elo"],
            label=club
        )

    ax.set_title("Elo Ratings Through Time")
    ax.set_xlabel("Year")
    ax.set_ylabel("Elo Rating")
    ax.legend()
    st.pyplot(fig, use_container_width=False)
    club_growth = elo.groupby("club").agg(
    FirstElo=("elo", "first"),
    LastElo=("elo", "last")
    )

    club_growth["Improvement"] = (
        club_growth["LastElo"]
        - club_growth["FirstElo"]
    )
    st.subheader("📈 Most Improved Clubs")

    st.dataframe(
        club_growth
        .sort_values(
            "Improvement",
            ascending=False
        )
        .head(10)
    )
    st.subheader("📉 Biggest Elo Declines")

    st.dataframe(
        club_growth
        .sort_values(
            "Improvement"
        )
        .head(10)
    )
elif page == "Player Analytics":
    import matplotlib.pyplot as plt
    st.title("👤 Player Analytics")

    files = [
        "playersdata/cleaned_2017-18.csv",
        "playersdata/cleaned_2018-19.csv",
        "playersdata/cleaned_2019-20.csv",
        "playersdata/cleaned_2020-21.csv",
        "playersdata/cleaned_2021-22.csv",
        "playersdata/cleaned_2022-23.csv",
        "playersdata/cleaned_2023-24.csv"
    ]

    dfs = []

    for file in files:
        dfs.append(pd.read_csv(file))

    all_players = pd.concat(dfs, ignore_index=True)

    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        f"{len(all_players):,}"
    )

    col2.metric(
        "Unique Players",
        all_players["player"].nunique()
    )

    col3.metric(
        "Seasons",
        all_players["season"].nunique()
    )
    st.write(
    f"📅 Seasons Covered: {all_players['season'].min()} → {all_players['season'].max()}"
    )
    st.divider()
    st.subheader("Top Goalscorers")

    top_scorers = (
        all_players.groupby("player")["Goals"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(4,2.5))

    top_scorers.sort_values().plot(
        kind="barh",
        ax=ax
    )

    ax.set_xlabel("Goals")

    st.pyplot(fig, use_container_width=False)
    st.subheader("Top Assist Providers")

    top_assists = (
        all_players.groupby("player")["Assists"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(4,2.5))

    top_assists.sort_values().plot(
        kind="barh",
        ax=ax
    )

    ax.set_xlabel("Assists")

    st.pyplot(fig, use_container_width=False)
    st.subheader("Top Goal Contributions")

    top_ga = (
        all_players.groupby("player")["Goals & Assists"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(4,2.5))

    top_ga.sort_values().plot(
        kind="barh",
        ax=ax
    )

    ax.set_xlabel("Goals + Assists")

    st.pyplot(fig, use_container_width=False)
    all_players["Minutes"] = all_players["Avg Mins per Match"]

    serious_players = all_players[
        all_players["Minutes"] >= 1000
    ]
    st.subheader("Most Progressive Passers")

    top_passers = (
        serious_players.groupby("player")["Progressive Passes"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(4,2.5))

    top_passers.sort_values().plot(
        kind="barh",
        ax=ax
    )

    ax.set_xlabel("Progressive Passes")

    st.pyplot(fig, use_container_width=False)
    st.subheader("Most Progressive Carriers")

    top_carriers = (
        serious_players.groupby("player")["Progressive Carries"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(4,2.5))

    top_carriers.sort_values().plot(
        kind="barh",
        ax=ax
    )

    ax.set_xlabel("Progressive Carries")

    st.pyplot(fig, use_container_width=False)
elif page == "Messi vs Ronaldo":
    import matplotlib.pyplot as plt
    mr = pd.read_csv("playersdata/MessiRonaldo.csv")

    mr["Liga_GA"] = mr["Liga_Goals"] + mr["Liga_Asts"]
    mr["CL_GA"] = mr["CL_Goals"] + mr["CL_Asts"]

    mr["Liga_Goals_per90"] = (
        mr["Liga_Goals"] * 90 / mr["Liga_Mins"]
    )

    mr["CL_Goals_per90"] = (
        mr["CL_Goals"] * 90 / mr["CL_Mins"]
    )

    mr["Total_GA"] = (
        mr["Liga_Goals"]
        + mr["Liga_Asts"]
        + mr["CL_Goals"]
        + mr["CL_Asts"]
    )
    st.title("🐐 Messi vs Ronaldo Analytics")
    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Records",
        len(mr)
    )

    col2.metric(
        "Players",
        mr["Player"].nunique()
    )

    col3.metric(
        "Seasons",
        mr["Season"].nunique()
    )

    st.write(
        f"📅 Seasons Covered: {mr['Season'].min()} → {mr['Season'].max()}"
    )
    st.divider()
    st.subheader("League Career Totals")

    career_league = mr.groupby("Player")[
        ["Liga_Goals","Liga_Asts","Liga_GA"]
    ].sum()

    st.dataframe(career_league)
    st.subheader("Champions League Career Totals")

    career_ucl = mr.groupby("Player")[
        ["CL_Goals","CL_Asts","CL_GA"]
    ].sum()

    st.dataframe(career_ucl)
    st.subheader("Goals Per 90 Comparison")

    g90 = mr.groupby("Player")[
        ["Liga_Goals_per90","CL_Goals_per90"]
    ].mean()

    st.dataframe(g90.round(2))
    st.subheader("Best League Seasons")

    best_league = mr.sort_values(
        "Liga_Goals",
        ascending=False
    )[
        ["Season","Player","Liga_Goals","Liga_Asts"]
    ]

    st.dataframe(best_league.head(10))
    st.subheader("Best Champions League Seasons")

    best_ucl = mr.sort_values(
        "CL_Goals",
        ascending=False
    )[
        ["Season","Player","CL_Goals","CL_Asts"]
    ]

    st.dataframe(best_ucl.head(10))
    st.subheader("League Goals by Season")

    league_goals = mr.pivot(
        index="Season",
        columns="Player",
        values="Liga_Goals"
    )

    fig, ax = plt.subplots(figsize=(7,4))

    league_goals.plot(
        marker="o",
        ax=ax
    )

    ax.set_title("League Goals by Season")

    st.pyplot(fig, use_container_width=False)
    st.subheader("Champions League Goals by Season")

    ucl_goals = mr.pivot(
        index="Season",
        columns="Player",
        values="CL_Goals"
    )

    fig, ax = plt.subplots(figsize=(7,4))

    ucl_goals.plot(
        marker="o",
        ax=ax
    )

    ax.set_title("Champions League Goals by Season")

    st.pyplot(fig, use_container_width=False)
    st.subheader("League Goal Contributions by Season")

    league_ga = mr.pivot(
        index="Season",
        columns="Player",
        values="Liga_GA"
    )

    fig, ax = plt.subplots(figsize=(7,4))

    league_ga.plot(
        marker="o",
        ax=ax
    )

    ax.set_title("League Goal Contributions by Season")

    st.pyplot(fig, use_container_width=False)
    st.subheader("Champions League Goal Contributions by Season")

    ucl_ga = mr.pivot(
        index="Season",
        columns="Player",
        values="CL_GA"
    )

    fig, ax = plt.subplots(figsize=(7,4))

    ucl_ga.plot(
        marker="o",
        ax=ax
    )

    ax.set_title(
        "Champions League Goal Contributions by Season"
    )

    st.pyplot(fig, use_container_width=False)
elif page == "Match Prediction":
    matches = pd.read_csv("clubdata/Matches.csv")
    st.title("⚽ Football Intelligence Platform")
    st.write(
        "Welcome to the Football Intelligence Platform."
    )

    st.header("Match Predictor")
    st.write(
    "Enter Home/Away club names to predict a match outcome."
    )
    teams = sorted(
        list(
            set(matches["HomeTeam"].dropna())
            |
            set(matches["AwayTeam"].dropna())
        )
    )

    home_team = st.selectbox(
        "Home Team",
        teams
    )

    away_team = st.selectbox(
        "Away Team",
        teams
    )
    home_data = matches[
    (matches["HomeTeam"] == home_team)
    ].sort_values("MatchDate")

    away_data = matches[
        (matches["HomeTeam"] == away_team)
    ].sort_values("MatchDate")

    home_latest = home_data.iloc[-1]
    away_latest = away_data.iloc[-1]

    home_elo = float(home_latest["HomeElo"])
    away_elo = float(away_latest["HomeElo"])

    form3_home = float(home_latest["Form3Home"])
    form5_home = float(home_latest["Form5Home"])

    form3_away = float(away_latest["Form3Home"])
    form5_away = float(away_latest["Form5Home"])
    if st.button("Predict Match"):

        features = [[
            home_elo,
            away_elo,
            form3_home,
            form5_home,
            form3_away,
            form5_away
        ]]

        probs = model.predict_proba(features)[0]

        st.subheader("Prediction Results")

        col1, col2, col3 = st.columns(3)
        col1.metric(
        "Away Win",
        f"{probs[0]:.2%}"
        )

        col2.metric(
        "Draw",
        f"{probs[1]:.2%}"
        )

        col3.metric(
        "Home Win",
        f"{probs[2]:.2%}"
        )

        prediction = model.predict(features)[0]
        max_prob = max(probs)
        if max_prob >= 0.60:
            st.success("🔥 High Confidence Prediction")
        elif max_prob >= 0.45:
            st.warning("⚡ Medium Confidence Prediction")
        else:
            st.info("🤝 Very Close Match")
        result_map = {
        "H": "Home Win",
        "D": "Draw",
        "A": "Away Win"
        }
        st.success(
                f"Predicted Result: {result_map[prediction]}"
            )
        st.caption(
            "Model uses Elo ratings, recent form (3 & 5 matches), and historical match data from 2000–2025."
        )
elif page == "Live Football Data":

        st.title("Live Football Data")

        league = st.selectbox(
            "Choose League",
            ["Premier League", "La Liga", "Bundesliga"]
        )

        league_id = {
            "Premier League": "4328",
            "La Liga": "4335",
            "Bundesliga": "4331"
        }[league]

        url = f"https://www.thesportsdb.com/api/v1/json/3/lookuptable.php?l={league_id}&s=2024-2025"

        response = requests.get(url)
        data = response.json()

        table = data["table"]
        teams = []

        for team in table:
            teams.append({
                "Position": team["intRank"],
                "Team": team["strTeam"],
                "Played": team["intPlayed"],
                "Points": team["intPoints"],
                "Goal Difference": team["intGoalDifference"]
            })
        st.subheader(f"{league} Standings")

        st.dataframe(
            teams,
            use_container_width=True
        )

        st.subheader("🔴 Live Scores")

        st.warning(
         "Live score data is currently unavailable from the selected data source."
        )

        st.subheader("📅 Upcoming Fixtures")

        try:

                fixture_url = (
                    "https://www.thesportsdb.com/api/v1/json/3/eventsnextleague.php?id=4335"
                )

                fixture_response = requests.get(
                    fixture_url,
                    timeout=10
                )

                st.write("Fixture Status:", fixture_response.status_code)

                fixture_data = fixture_response.json()

                if fixture_data.get("events") is None:

                    st.warning(
                        "⚽ No upcoming fixtures available at the moment.\n\n"
                        "Most major European leagues are currently in their offseason period. "
                        "Once the new season schedule is released, fixture data should automatically appear here."
                    )

                else:

                    st.write(fixture_data)

        except Exception as e:

                st.error(e)
        st.subheader("🔍 Team Information")
        team_name = st.text_input(
            "Enter Team Name",
            placeholder="e.g. Juventus, PSG, Inter Milan"
        )
        if st.button("Get Team Info") and team_name:
        
                try:

                    team_url = (
                        f"https://www.thesportsdb.com/api/v1/json/3/searchteams.php?t={team_name}"
                    )

                    response = requests.get(team_url, timeout=10)

                    data = response.json()

                    team = data["teams"][0]
                    st.image(team["strBadge"], width=150)
                    st.markdown(f"### {team['strTeam']}")

                    st.write("🏆 League:", team["strLeague"])
                    st.write("🌍 Country:", team["strCountry"])
                    st.write("🏟 Stadium:", team["strStadium"])
                    st.write("📅 Formed:", team["intFormedYear"])

                    if team["strDescriptionEN"]:
                        st.write("📖 Description:")
                        st.write(team["strDescriptionEN"])

                except Exception as e:

                        st.error(e)