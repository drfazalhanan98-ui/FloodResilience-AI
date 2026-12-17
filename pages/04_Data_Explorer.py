import streamlit as st
from components.common import page_footer,page_header,simulated_data_notice
from core.data_service import load_dashboard_data

st.set_page_config(page_title="Data Explorer | FloodResilience AI",page_icon="🗂️",layout="wide")
page_header("Data Explorer","Inspect the currently loaded community sample")
simulated_data_notice()
try:
    data=load_dashboard_data()
except Exception as exc:
    st.error(f"Unable to load demonstration data: {exc}")
    st.stop()
districts=["All districts"]+sorted(data["district"].unique().tolist())
district=st.selectbox("Filter by district",districts)
filtered=data if district=="All districts" else data[data["district"]==district]
search=st.text_input("Search community")
if search.strip():
    filtered=filtered[filtered["community"].str.contains(search.strip(),case=False,na=False)]
st.metric("Records displayed",len(filtered))
st.dataframe(filtered,use_container_width=True,hide_index=True)
st.warning("The current file is a small simulated sample. It does not establish coverage of all districts in Khyber Pakhtunkhwa and must not be cited as verified population or disaster data.")
page_footer("Retain data provenance and verification status when real datasets are introduced.")
