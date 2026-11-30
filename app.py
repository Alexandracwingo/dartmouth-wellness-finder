"""Web page for the Wellness Resource Finder.

Run with:   streamlit run app.py
It opens in your browser at http://localhost:8501
"""
import streamlit as st

from db import connect, get_model
from search import CRISIS_WORDS, search

st.set_page_config(page_title="Campus Wellness Resource Finder", page_icon="🌿")

CATEGORIES = [
    "All", "mental-health", "physical-health", "academic",
    "community", "safety", "financial", "career", "crisis",
]


@st.cache_resource
def get_cursor():
    """Open one database connection and load the model once, not on every search."""
    get_model()
    return connect().cursor()


st.title("🌿 Campus Wellness Resource Finder")
st.write(
    "Describe what's going on in your own words, and we'll suggest campus "
    "resources that can help. Searches use InterSystems IRIS Vector Search."
)

query = st.text_area(
    "What's on your mind?",
    placeholder="e.g. I'm so stressed about midterms I can't sleep",
)
col1, col2 = st.columns(2)
category = col1.selectbox("Area (optional)", CATEGORIES)
top_k = col2.slider("Number of results", 1, 6, 3)

if st.button("Find resources", type="primary") and query.strip():
    if any(w in query.lower() for w in CRISIS_WORDS):
        st.error(
            "**If you're in crisis or thinking about hurting yourself, call or text 988** "
            "(Suicide & Crisis Lifeline, 24/7), or call 911 in an emergency."
        )

    try:
        results = search(
            get_cursor(), query, top_k, None if category == "All" else category
        )
    except Exception as e:
        st.warning(
            "Couldn't reach the database. Is Docker running and IRIS started "
            f"(`docker compose up -d`)? Details: {e}"
        )
        st.stop()

    if not results:
        st.info("No matches. Try rewording, or set Area back to All.")
    for name, cat, description, how, score in results:
        with st.container(border=True):
            st.subheader(name)
            st.caption(f"{cat} · match {score:.2f}")
            st.write(description)
            st.markdown(f"**How to access:** {how}")

st.divider()
st.caption(
    "A student project, not a substitute for professional help. "
    "In an emergency, call 911."
)
