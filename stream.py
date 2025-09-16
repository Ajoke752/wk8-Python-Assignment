import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

# ----------------------------
# Load Data
# ----------------------------
@st.cache_data
def load_data():
    df = pd.read_json("metadata.json")  # adjust filename if needed
    
    # Convert publish date to datetime
    if "publish_time" in df.columns:
        df["publish_time"] = pd.to_datetime(df["publish_time"], errors="coerce")
        df["year"] = df["publish_time"].dt.year
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["year"] = df["date"].dt.year
    
    return df

df = load_data()

# ----------------------------
# App Layout
# ----------------------------
st.title("COVID-19 Research Metadata Explorer")
st.write("📊 Explore the CORD-19 metadata dataset with interactive visualizations.")

# Show sample of data
st.subheader("Sample Data")
st.dataframe(df.head(20))

# ----------------------------
# Sidebar Filters
# ----------------------------
st.sidebar.header("Filters")

# Year filter
years = df["year"].dropna().unique()
years = sorted([int(y) for y in years if pd.notnull(y)])
selected_years = st.sidebar.multiselect("Select Years", years, default=years)

# Top N publishers
top_n = st.sidebar.slider("Top N Journals", min_value=5, max_value=20, value=10)

# ----------------------------
# Visualizations
# ----------------------------

# 1. Publications over time
st.subheader("Publications Over Time")
pubs_per_year = df[df["year"].isin(selected_years)]["year"].value_counts().sort_index()

fig, ax = plt.subplots(figsize=(10,5))
sns.lineplot(x=pubs_per_year.index, y=pubs_per_year.values, marker="o", ax=ax)
ax.set_title("Number of Publications per Year")
ax.set_xlabel("Year")
ax.set_ylabel("Number of Publications")
st.pyplot(fig)

# 2. Top publishers bar chart
if "publisher" in df.columns:
    st.subheader("Top Journals / Publishers")
    top_publishers = (
        df[df["year"].isin(selected_years)]["publisher"]
        .value_counts()
        .head(top_n)
    )
    
    fig, ax = plt.subplots(figsize=(10,5))
    sns.barplot(x=top_publishers.values, y=top_publishers.index, ax=ax)
    ax.set_title(f"Top {top_n} Journals")
    ax.set_xlabel("Number of Publications")
    ax.set_ylabel("Publisher")
    st.pyplot(fig)

# 3. Word cloud of titles
if "name" in df.columns:
    st.subheader("Word Cloud of Titles")
    all_titles = " ".join(str(title) for title in df["name"].dropna())
    wordcloud = WordCloud(width=800, height=400, background_color="white").generate(all_titles)
    
    fig, ax = plt.subplots(figsize=(12,6))
    ax.imshow(wordcloud, interpolation="bilinear")
    ax.axis("off")
    st.pyplot(fig)
