import streamlit as st
import requests
from datetime import datetime, timezone

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="OpenSource Insight AI",
    page_icon="🚀",
    layout="wide"
)

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>
.metric-card {
    background-color: #262730;
    padding: 18px;
    border-radius: 12px;
    text-align: center;
    border: 1px solid #444;
}

.main-title {
    text-align:center;
    color:#4CAF50;
}

.sub-title {
    text-align:center;
    color:gray;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# HEADER
# -----------------------------
st.markdown(
    "<h1 class='main-title'>🚀 OpenSource Insight AI</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p class='sub-title'>GitHub Repository Health & Sustainability Analyzer</p>",
    unsafe_allow_html=True
)

# -----------------------------
# SIDEBAR
# -----------------------------
with st.sidebar:

    st.header("📌 Repository Input")

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/streamlit/streamlit"
    )

    analyze = st.button("🔍 Analyze Repository")

# -----------------------------
# GITHUB DATA FUNCTION
# -----------------------------
def get_repo_data(repo_url):

    parts = repo_url.rstrip("/").split("/")

    if len(parts) < 5:
        return None

    owner = parts[-2]
    repo = parts[-1]

    api_url = f"https://api.github.com/repos/{owner}/{repo}"

    response = requests.get(api_url)

    if response.status_code != 200:
        return None

    data = response.json()

    stars = data["stargazers_count"]
    forks = data["forks_count"]
    issues = data["open_issues_count"]

    contributor_count = 0

    contributors_response = requests.get(
        data["contributors_url"]
    )

    if contributors_response.status_code == 200:
        contributor_count = len(
            contributors_response.json()
        )

    updated_at = data["updated_at"]

    last_update = datetime.strptime(
        updated_at,
        "%Y-%m-%dT%H:%M:%SZ"
    ).replace(tzinfo=timezone.utc)

    days_since_update = (
        datetime.now(timezone.utc) - last_update
    ).days

    # Activity
    if days_since_update < 30:
        activity = "Highly Active ✅"
    elif days_since_update < 90:
        activity = "Moderately Active ⚠️"
    else:
        activity = "Inactive ❌"

    # Health Score
    health_score = 50

    health_score += min(stars, 15)
    health_score += min(forks, 10)
    health_score += min(contributor_count * 5, 15)

    if issues == 0:
        health_score += 10

    if days_since_update < 30:
        health_score += 10

    health_score = min(health_score, 100)

    # Sustainability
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
        "description": data["description"],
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

# -----------------------------
# ANALYSIS
# -----------------------------
if analyze:

    repo_data = get_repo_data(repo_url)

    if repo_data is None:
        st.error("❌ Invalid Repository URL")
        st.stop()

    st.success("✅ Repository Found")

    # -----------------------------
    # DASHBOARD CARDS
    # -----------------------------
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("⭐ Stars", repo_data["stars"])
    c2.metric("🍴 Forks", repo_data["forks"])
    c3.metric("👥 Contributors", repo_data["contributors"])
    c4.metric("🐞 Issues", repo_data["issues"])

    st.divider()

    # -----------------------------
    # HEALTH BAR
    # -----------------------------
    st.subheader("❤️ Repository Health")

    st.metric(
        "Health Score",
        f"{repo_data['health_score']}/100"
    )

    st.progress(
        repo_data["health_score"] / 100
    )

    # -----------------------------
    # TABS
    # -----------------------------
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📊 Overview",
            "🔮 Forecast",
            "🧠 AI Summary",
            "💡 Recommendations"
        ]
    )

    # =============================
    # TAB 1
    # =============================
    with tab1:

        st.subheader("Repository Details")

        st.write(
            f"**Repository Name:** {repo_data['name']}"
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
            f"Current Activity Status: {repo_data['activity']}"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("✅ Strengths")

            if repo_data["contributors"] > 1:
                st.write("✅ Multiple contributors")

            if repo_data["stars"] > 100:
                st.write("✅ Strong community interest")

            if repo_data["activity"] == "Highly Active ✅":
                st.write("✅ Recently updated")

        with col2:

            st.subheader("⚠️ Weaknesses")

            if repo_data["stars"] == 0:
                st.write("⚠️ No stars yet")

            if repo_data["forks"] == 0:
                st.write("⚠️ No forks yet")

            if repo_data["contributors"] <= 1:
                st.write("⚠️ Limited contributor base")

    # =============================
    # TAB 2
    # =============================
    with tab2:

        st.subheader("🔮 Sustainability Forecast")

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
                "Future Activity: Moderately Active ⚠️"
            )

        else:

            st.error(
                "Future Activity: At Risk ❌"
            )

    # =============================
    # TAB 3
    # =============================
    with tab3:

        st.subheader("🧠 AI Repository Summary")

        summary = f"""
Repository **{repo_data['name']}** appears to be
**{repo_data['activity']}**.

The repository currently has:

• {repo_data['stars']} stars

• {repo_data['forks']} forks

• {repo_data['contributors']} contributors

• {repo_data['issues']} open issues

Predicted Sustainability:
**{repo_data['sustainability']}**

Abandonment Risk:
**{repo_data['abandonment_risk']}**
"""

        st.info(summary)

    # =============================
    # TAB 4
    # =============================
    with tab4:

        if repo_data["stars"] == 0:
            st.warning(
                "Promote the repository to improve visibility."
            )

        if repo_data["forks"] == 0:
            st.warning(
                "Encourage community participation."
            )

        if repo_data["contributors"] <= 1:
            st.warning(
                "Increase contributor involvement."
            )

        if repo_data["issues"] == 0:
            st.success(
                "Continue maintaining current quality standards."
            )