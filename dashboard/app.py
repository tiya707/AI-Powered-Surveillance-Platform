import requests
import pandas as pd
import streamlit as st

API_BASE_URL = "http://127.0.0.1:8001"

st.set_page_config(
    page_title="AI Surveillance Dashboard",
    layout="wide"
)

st.title("AI-Powered Surveillance Dashboard")

st.markdown(
    """
    This dashboard visualizes tracked entity movement using the backend
    entity path API. It supports investigation of historical CCTV detections,
    global entity IDs, camera locations, and movement paths.
    """
)

st.sidebar.header("Entity Movement Map")

entity_id = st.sidebar.text_input(
    "Enter Global Entity ID",
    value="877b683c-4872-45cf-89c1-80aad1904e7f"
)

if st.sidebar.button("Load Entity Path"):
    response = requests.get(f"{API_BASE_URL}/entities/{entity_id}/path")

    if response.status_code != 200:
        st.error("Failed to fetch entity path.")
    else:
        data = response.json()

        if "error" in data:
            st.error(data["error"])
        else:
            st.subheader("Entity Path Summary")

            st.write({
                "entity_id": data["entity_id"],
                "entity_type": data["entity_type"],
                "point_count": data["point_count"]
            })

            points = data["points"]
            df = pd.DataFrame(points)

            st.subheader("Raw Movement Points")
            st.dataframe(df)

            map_df = df.dropna(subset=["latitude", "longitude"])

            if len(map_df) > 0:
                st.subheader("Map Visualization")
                st.map(map_df[["latitude", "longitude"]])
            else:
                st.warning(
                    "No latitude/longitude values found. "
                    "The path API works, but camera metadata does not currently contain coordinates."
                )

st.sidebar.markdown("---")
st.sidebar.markdown("### Backend API")
st.sidebar.code(API_BASE_URL)

st.sidebar.markdown("### Features")
st.sidebar.write("- Entity path lookup")
st.sidebar.write("- Detection history table")
st.sidebar.write("- Map visualization")
st.sidebar.write("- Cross-video entity tracking")