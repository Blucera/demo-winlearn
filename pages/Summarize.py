import streamlit as st

from core import is_domain_allowed
from core.summarizeAgent import SummarizeAgent

resp = is_domain_allowed()
if not resp[0]:
    st.error("This app is not allowed on this domain.")
    st.stop()

st.set_page_config(
    page_title="Summarize",
    layout="wide"
)

st.title("Summarize your PDF Lecture!")

msg_container = st.container()

try:
    with open("./user_upload.txt", "r", encoding="utf-8") as f:
        content = f.read()

    if not content or len(content.strip()) == 0:
        raise ValueError("No text found in the Uploaded PDF.")

    if content:
        agent = SummarizeAgent()
        st.write_stream(agent.summarize(content))


except FileNotFoundError as e:
    st.error("File Not Found! Go to [Upload](/Upload) to upload your PDF first.")
except ValueError as e:
    st.error("Empty PDF! Go to [Upload](/Upload) to upload correct PDF first.")
finally:
    content = ""
