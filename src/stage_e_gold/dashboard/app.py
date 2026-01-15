# Author: Shadi-Ahmad
# Description: Stage E - Streamlit Dashboard
# -------------------------------------------------

import os
import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


# -------------------------------------------------
# Paths
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STAGE_E_DIR = os.path.dirname(BASE_DIR)
SRC_DIR = os.path.dirname(STAGE_E_DIR)
PROJECT_DIR = os.path.dirname(SRC_DIR)

DB_PATH = os.path.join(PROJECT_DIR, "out", "gold_sqlite", "gold.db")


# -------------------------------------------------
# Helpers
# -------------------------------------------------
def read_sql(query: str) -> pd.DataFrame:
    con = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, con)
    con.close()
    return df


def section_header(title: str, subtitle: str = ""):
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


# -------------------------------------------------
# Page config
# -------------------------------------------------
st.set_page_config(
    page_title="Road Accidents Dashboard (Stage E)",
    layout="wide",
)

st.title("Road Accidents Dashboard (Stage E)")
st.caption("Data source: GOLD tables in SQLite (out/gold_sqlite/gold.db)")

if not os.path.exists(DB_PATH):
    st.error(f"SQLite database not found at: {DB_PATH}")
    st.stop()


# -------------------------------------------------
# Load GOLD tables
# -------------------------------------------------
df_q1 = read_sql("SELECT * FROM gold_q1_yearly_trend ORDER BY Year;")
df_q2 = read_sql("SELECT * FROM gold_q2_monthly_seasonality ORDER BY Year, Month;")
df_q3 = read_sql("SELECT * FROM gold_q3_weather_light ORDER BY Year, rank_in_year;")
df_q4 = read_sql("SELECT * FROM gold_q4_driver_gender ORDER BY Year, rank_in_year;")


# -------------------------------------------------
# Sidebar filters (global)
# -------------------------------------------------
st.sidebar.header("Filters")
years = sorted(df_q1["Year"].dropna().unique().tolist())
year_min = int(min(years))
year_max = int(max(years))

selected_year = st.sidebar.slider("Select Year", min_value=year_min, max_value=year_max, value=year_max)

tabs = st.tabs([
    "Overview",
    "Q1 - Yearly Trend",
    "Q2 - Monthly Seasonality",
    "Q3 - Weather & Light",
    "Q4 - Driver Gender"
])


# -------------------------------------------------
# Overview
# -------------------------------------------------
with tabs[0]:
    section_header("Overview", "Quick summary across the four analysis questions.")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Years covered", f"{year_min}–{year_max}")
    with c2:
        latest = df_q1[df_q1["Year"] == selected_year]
        if not latest.empty:
            st.metric(f"Accidents in {selected_year}", f"{int(latest.iloc[0]['accidents_count']):,}")
        else:
            st.metric(f"Accidents in {selected_year}", "N/A")
    with c3:
        # Top month in selected year (lowest rank = 1)
        top_month = df_q2[(df_q2["Year"] == selected_year) & (df_q2["month_rank_in_year"] == 1)]
        if not top_month.empty:
            m = int(top_month.iloc[0]["Month"])
            cnt = int(top_month.iloc[0]["accidents_count"])
            st.metric(f"Top month in {selected_year}", f"Month {m} ({cnt:,})")
        else:
            st.metric(f"Top month in {selected_year}", "N/A")
    with c4:
        # Top Weather+Light in selected year
        top_wl = df_q3[(df_q3["Year"] == selected_year) & (df_q3["rank_in_year"] == 1)]
        if not top_wl.empty:
            st.metric("Top Weather+Light", f"{top_wl.iloc[0]['Weather_Conditions']} + {top_wl.iloc[0]['Light_Conditions']}")
        else:
            st.metric("Top Weather+Light", "N/A")

    st.divider()

    st.write("### Preview of GOLD tables")
    colA, colB = st.columns(2)

    with colA:
        st.write("**Q1 (Yearly)**")
        st.dataframe(df_q1.head(13), use_container_width=True)

        st.write("**Q3 (Top 5 Weather+Light per year)**")
        st.dataframe(df_q3.head(15), use_container_width=True)

    with colB:
        st.write("**Q2 (Monthly)**")
        st.dataframe(df_q2.head(24), use_container_width=True)

        st.write("**Q4 (Gender per year)**")
        st.dataframe(df_q4.head(15), use_container_width=True)


# -------------------------------------------------
# Q1 - Yearly Trend
# -------------------------------------------------
with tabs[1]:
    section_header(
        "Q1 – Yearly Trend",
        "How did the number of road accidents change over the years? Includes YoY growth using window function."
    )

    st.dataframe(df_q1, use_container_width=True)

    # Plot accidents_count over years
    fig = plt.figure()
    plt.plot(df_q1["Year"], df_q1["accidents_count"])
    plt.xlabel("Year")
    plt.ylabel("Accidents Count")
    st.pyplot(fig)

    # Plot YoY growth
    fig2 = plt.figure()
    plt.plot(df_q1["Year"], df_q1["yoy_growth_percent"])
    plt.xlabel("Year")
    plt.ylabel("YoY Growth (%)")
    st.pyplot(fig2)


# -------------------------------------------------
# Q2 - Monthly Seasonality
# -------------------------------------------------
with tabs[2]:
    section_header(
        "Q2 – Monthly Seasonality",
        "Which months are the most dangerous, and does the seasonal pattern repeat across years?"
    )

    df_year = df_q2[df_q2["Year"] == selected_year].copy()
    st.write(f"### Selected year: {selected_year}")
    st.dataframe(df_year, use_container_width=True)

    # Bar plot monthly accidents
    fig = plt.figure()
    plt.bar(df_year["Month"], df_year["accidents_count"])
    plt.xlabel("Month")
    plt.ylabel("Accidents Count")
    st.pyplot(fig)

    # Interactive: choose month and compare with avg across years
    month_list = sorted(df_q2["Month"].dropna().unique().tolist())
    selected_month = st.selectbox("Compare a specific month to its historical average", month_list, index=0)

    month_avg = df_q2[df_q2["Month"] == selected_month][["Year", "accidents_count", "avg_accidents_for_that_month"]].copy()
    st.write(f"### Month {selected_month}: yearly values vs historical average")
    st.dataframe(month_avg, use_container_width=True)

    fig2 = plt.figure()
    plt.plot(month_avg["Year"], month_avg["accidents_count"])
    plt.plot(month_avg["Year"], month_avg["avg_accidents_for_that_month"])
    plt.xlabel("Year")
    plt.ylabel("Accidents Count")
    st.pyplot(fig2)


# -------------------------------------------------
# Q3 - Weather & Light
# -------------------------------------------------
with tabs[3]:
    section_header(
        "Q3 – Weather & Light Conditions",
        "How do weather and light conditions affect accidents over time? (Top 5 combinations per year)"
    )

    df_year = df_q3[df_q3["Year"] == selected_year].copy()
    st.write(f"### Selected year: {selected_year} (Top combinations)")
    st.dataframe(df_year, use_container_width=True)

    # Interactive: choose rank (1..5) and display across years
    rank_choice = st.selectbox("Choose rank to compare across years (1 = most common)", [1, 2, 3, 4, 5], index=0)
    df_rank = df_q3[df_q3["rank_in_year"] == rank_choice].copy()

    st.write(f"### Rank {rank_choice} combination across years")
    st.dataframe(df_rank, use_container_width=True)

    fig = plt.figure()
    plt.plot(df_rank["Year"], df_rank["accidents_count"])
    plt.xlabel("Year")
    plt.ylabel("Accidents Count")
    st.pyplot(fig)


# -------------------------------------------------
# Q4 - Driver Gender
# -------------------------------------------------
with tabs[4]:
    section_header(
        "Q4 – Driver Gender",
        "Is there a difference in accident involvement based on the driver’s gender?"
    )

    df_year = df_q4[df_q4["Year"] == selected_year].copy()
    st.write(f"### Selected year: {selected_year}")
    st.dataframe(df_year, use_container_width=True)

    # Pie chart of gender distribution for selected year (clean & readable)
    df_pie = df_year[["Sex_of_Driver", "accidents_count"]].copy()

    total = df_pie["accidents_count"].sum()
    if total > 0:
        df_pie["pct"] = 100.0 * df_pie["accidents_count"] / total

        # Keep only meaningful categories (>= 1%)
        df_pie = df_pie[df_pie["pct"] >= 1.0]

        fig = plt.figure(figsize=(6, 6))
        plt.pie(
            df_pie["accidents_count"],
            labels=df_pie["Sex_of_Driver"],
            autopct="%1.1f%%",
            startangle=90
        )
        plt.title(f"Driver gender distribution – {selected_year}")
        plt.axis("equal")
        st.pyplot(fig)
    else:
        st.info("No data for this year.")


    # Trend for Male vs Female over years (interactive)
    gender_options = sorted(df_q4["Sex_of_Driver"].dropna().unique().tolist())
    chosen_gender = st.selectbox("Choose gender to show trend across years", gender_options, index=0)

    df_gender = df_q4[df_q4["Sex_of_Driver"] == chosen_gender].copy()
    st.write(f"### Trend across years: {chosen_gender}")
    st.dataframe(df_gender, use_container_width=True)

    fig2 = plt.figure()
    plt.plot(df_gender["Year"], df_gender["pct_in_year"])
    plt.xlabel("Year")
    plt.ylabel("Percent within year (%)")
    st.pyplot(fig2)
