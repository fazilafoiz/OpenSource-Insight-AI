import streamlit as st
import requests
from datetime import datetime, timezone

# ------------------------------------
# PAGE CONFIG
# ------------------------------------
st.set_page_config(
    page_title="OpenSource Insight AI",
    page_icon="🚀",
    layout="wide"
)

# ------------------------------------
# HEADER
# ------------------------------------
st.title("🚀 OpenSource Insight AI")
st.caption("GitHub Repository Health & Sustainability Analyzer")

# ------------------------------------
# SIDEBAR
# ------------------------------------
with st.sidebar:
    st.header("📌 Repository Input")

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/streamlit/streamlit"
    )

    analyze = st.button("🔍 Analyze Repository")


# ------------------------------------
# FETCH REPO DATA
# ------------------------------------
def get_repo_data(repo_url):

    repo_url = repo_url.strip()

    if not repo_url.startswith("https://github.com/"):
        return None

    parts = repo_url.rstrip("/").split("/")

    if len(parts) < 5:
        return None

    owner = parts[-2]
    repo = parts[-1]

    github_api = f"https://api.github.com/repos/{owner}/{repo}"

    response = requests.get(github_api, timeout=15)

    if response.status_code != 200:
        return None

    data = response.json()

    stars = data.get("stargazers_count", 0)
    forks = data.get("forks_count", 0)
    issues = data.get("open_issues_count", 0)

    # Contributors
    contributor_count = 0

    contributors_response = requests.get(
        data["contributors_url"],
        timeout=15
    )

    if contributors_response.status_code == 200:
        contributor_count = len(
            contributors_response.json()
        )

    # Last update
    updated_at = data["updated_at"]

    last_update = datetime.strptime(
        updated_at,
        "%Y-%m-%dT%H:%M:%SZ"
    ).replace(tzinfo=timezone.utc)

    days_since_update = (
        datetime.now(timezone.utc) - last_update
    ).days

    # Activity Status
    if days_since_update < 30:
        activity = "Highly Active ✅"
    elif days_since_update < 90:
        activity = "Moderately Active ⚠️"
    else:
        activity = "Inactive ❌"

    # Health Score
    health_score = 50

    health_score += min(stars // 1000, 15)
    health_score += min(forks // 100, 10)
    health_score += min(contributor_count, 15)

    if issues < 50:
        health_score += 10

    if days_since_update < 30:
        health_score += 10

    health_score = min(health_score, 100)

    # Sustainability Forecast
    if (
        contributor_count >= 5
        and stars > 100
        and days_since_update < 30
    ):
        sustainability = "12+ Months"
        abandonment_risk = "Low ✅"

    elif (
        contributor_count >= 2
        and days_since_update < 90
    ):
        sustainability = "6-12 Months"
        abandonment_risk = "Medium ⚠️"

    else:
        sustainability = "Less than 6 Months"
        abandonment_risk = "High ❌"

    return {
        "name": data["name"],
        "owner": data["owner"]["login"],
        "description": data.get("description", "No description available"),
        "stars": stars,
        "forks": forks,
        "contributors": contributor_count,
        "issues": issues,
        "updated_at": updated_at,
        "activity": activity,
        "health_score": health_score,
        "sustainability": sustainability,
        "abandonment_risk": abandonment_risk
    }


# ------------------------------------
# ANALYSIS
# ------------------------------------
if analyze:

    repo_data = get_repo_data(repo_url)

    if repo_data is None:
        st.error(
            "❌ Please enter a valid GitHub repository URL."
        )

    else:

        st.success("✅ Repository Found")

        # KPI CARDS
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("⭐ Stars", repo_data["stars"])
        col2.metric("🍴 Forks", repo_data["forks"])
        col3.metric("👥 Contributors", repo_data["contributors"])
        col4.metric("🐞 Issues", repo_data["issues"])

        st.divider()

        st.metric(
            "❤️ Health Score",
            f"{repo_data['health_score']}/100"
        )

        st.progress(repo_data["health_score"] / 100)

        # TABS
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 Overview",
            "🔮 Forecast",
            "🧠 AI Summary",
            "💡 Suggestions"
        ])

        # -------------------
        # TAB 1
        # -------------------
        with tab1:

            st.subheader("Repository Details")

            st.write(
                f"**Repository:** {repo_data['name']}"
            )

            st.write(
                f"**Owner:** {repo_data['owner']}"
            )

            st.write(
                f"**Description:** {repo_data['description']}"
            )

            st.write(
                f"**Last Updated:** {repo_data['updated_at']}"
            )

            st.info(
                f"Activity Status: {repo_data['activity']}"
            )

        # -------------------
        # TAB 2
        # -------------------
        with tab2:

            st.subheader(
                "🔮 Repository Sustainability Forecast"
            )

            st.info(
                f"Expected Active Period: {repo_data['sustainability']}"
            )

            st.info(
                f"Abandonment Risk: {repo_data['abandonment_risk']}"
            )

            if repo_data["abandonment_risk"] == "Low ✅":
                st.success(
                    "Future Activity: Likely Active ✅"
                )

            elif repo_data["abandonment_risk"] == "Medium ⚠️":
                st.warning(
                    "Future Activity: Moderate ⚠️"
                )

            else:
                st.error(
                    "Future Activity: At Risk ❌"
                )

        # -------------------
        # TAB 3
        # -------------------
        with tab3:

            summary = f"""
Repository '{repo_data['name']}' is currently {repo_data['activity']}.

Stars: {repo_data['stars']}
Forks: {repo_data['forks']}
Contributors: {repo_data['contributors']}
Open Issues: {repo_data['issues']}

Predicted Sustainability:
{repo_data['sustainability']}

Abandonment Risk:
{repo_data['abandonment_risk']}
"""

            st.info(summary)

        # -------------------
        # TAB 4
        # -------------------
        with tab4:

            if repo_data["stars"] == 0:
                st.write(
                    "• Improve repository visibility."
                )

            if repo_data["forks"] == 0:
                st.write(
                    "• Encourage community contributions."
                )

            if repo_data["contributors"] <= 1:
                st.write(
                    "• Add more contributors."
                )

            if repo_data["issues"] == 0:
                st.write(
                    "• Continue maintaining project quality."
                )