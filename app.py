
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="IPL Analysis Dashboard",
    page_icon="🏏",
    layout="wide"
)

# =====================================
# 2. LOAD DATASET
# =====================================

file_path = (
    Path(__file__).parent
    / "data"
    / "processed"
    / "matches_clean.csv"
)

@st.cache_data
def load_data():
    return pd.read_csv(file_path)

try:
    matches = load_data()
except FileNotFoundError:
    st.error("Dataset not found! Check your CSV file location.")
    st.write("Expected location:", str(file_path))
    st.stop()

# =====================================
# 3. DASHBOARD TITLE
# =====================================

st.title("🏏 IPL DATA ANALYSIS DASHBOARD")
st.write("Explore IPL matches, teams, players and seasons.")

st.divider()

# =====================================
# 4. SIDEBAR FILTERS
# =====================================

st.sidebar.title("Dashboard Filters")

if "season" in matches.columns:
    matches["season"] = matches["season"].astype(str)

    seasons = sorted(matches["season"].dropna().unique())

    selected_season = st.sidebar.selectbox(
        "Select Season",
        ["All Seasons"] + list(seasons)
    )
else:
    selected_season = "All Seasons"

if "winner" in matches.columns:
    teams = sorted(matches["winner"].dropna().unique())

    selected_team = st.sidebar.selectbox(
        "Select Team",
        ["All Teams"] + list(teams)
    )
else:
    selected_team = "All Teams"

# Apply filters
df = matches.copy()

if selected_season != "All Seasons":
    df = df[df["season"] == selected_season]

if selected_team != "All Teams":
    df = df[df["winner"] == selected_team]

# =====================================
# 5. KEY PERFORMANCE INDICATORS
# =====================================

st.subheader("📊 IPL Overview")

total_matches = len(df)

total_teams = (
    df["winner"].nunique()
    if "winner" in df.columns else 0
)

if "winner" in df.columns and df["winner"].notna().any():
    most_wins = df["winner"].value_counts()
    best_team = most_wins.index[0]
    highest_wins = most_wins.iloc[0]
else:
    best_team = "N/A"
    highest_wins = 0

if "player_of_match" in df.columns:
    awards = df["player_of_match"].value_counts()
    top_player = awards.index[0] if not awards.empty else "N/A"
else:
    top_player = "N/A"

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Matches", total_matches)
col2.metric("Teams with Wins", total_teams)
col3.metric("Most Successful Team", best_team)
col4.metric("Top Award Winner", top_player)

# =====================================
# 6. TEAM PERFORMANCE
# =====================================

st.divider()
st.subheader("🏆 Team Performance Analysis")

if "winner" in df.columns:

    team_wins = (
        df["winner"]
        .value_counts()
        .reset_index()
    )

    team_wins.columns = ["Team", "Wins"]

    fig1 = px.bar(
        team_wins,
        x="Team",
        y="Wins",
        color="Team",
        text="Wins",
        title="Matches Won by Each IPL Team"
    )

    fig1.update_layout(showlegend=False)

    st.plotly_chart(fig1, use_container_width=True)

# =====================================
# 7. SEASON-WISE ANALYSIS
# =====================================

st.divider()
st.subheader("📅 Season-wise Match Analysis")

if "season" in df.columns:

    season_data = (
        df["season"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    season_data.columns = ["Season", "Matches"]

    fig2 = px.line(
        season_data,
        x="Season",
        y="Matches",
        markers=True,
        title="Matches Played in Each IPL Season"
    )

    st.plotly_chart(fig2, use_container_width=True)

# =====================================
# 8. PLAYER ANALYSIS
# =====================================

st.divider()
st.subheader("⭐ Top 10 Players")

if "player_of_match" in df.columns:

    player_data = (
        df["player_of_match"]
        .dropna()
        .value_counts()
        .head(10)
        .reset_index()
    )

    player_data.columns = ["Player", "Awards"]

    fig3 = px.bar(
        player_data,
        x="Awards",
        y="Player",
        orientation="h",
        color="Awards",
        title="Top 10 Players by Player of the Match Awards"
    )

    st.plotly_chart(fig3, use_container_width=True)

# =====================================
# 9. VENUE ANALYSIS
# =====================================

st.divider()
st.subheader("🏟️ Venue Analysis")

if "venue" in df.columns:

    venue_data = (
        df["venue"]
        .dropna()
        .value_counts()
        .head(10)
        .reset_index()
    )

    venue_data.columns = ["Venue", "Matches"]

    fig4 = px.bar(
        venue_data,
        x="Matches",
        y="Venue",
        orientation="h",
        title="Top 10 IPL Venues"
    )

    st.plotly_chart(fig4, use_container_width=True)

# =====================================
# 10. BATTING FIRST VS CHASING
# =====================================

st.divider()
st.subheader("🏏 Batting First vs Bowling First")

if "result" in df.columns:

    result_clean = (
        df["result"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    win_type = result_clean.map({
        "runs": "Batting First",
        "wickets": "Bowling First"
    }).fillna("Other / No Result")

    win_data = win_type.value_counts().reset_index()
    win_data.columns = ["Winning Method", "Matches"]

    fig5 = px.pie(
        win_data,
        names="Winning Method",
        values="Matches",
        title="Matches Won by Batting First vs Chasing"
    )

    st.plotly_chart(fig5, use_container_width=True)

# =====================================
# 11. MATCH DATA TABLE
# =====================================

st.divider()
st.subheader("📋 IPL Match Records")

st.dataframe(
    df,
    use_container_width=True
)

# =====================================
# 12. FOOTER
# =====================================

st.divider()

st.markdown(
    "**IPL Data Analysis Project** | "
    "Developed using Python, Pandas, Streamlit and Plotly"
)
