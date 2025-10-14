import streamlit as st

from core.documentParser.pdfParser import PDFParser
from core import is_domain_allowed

resp = is_domain_allowed()
if not resp[0]:
    st.error("This app is not allowed on this domain.")
    st.stop()


st.set_page_config(
    page_title="Upload",
    layout="wide")

st.title("Upload your PDF Lecture!")
st.caption("You can only upload 1 PDF, Uploading new PDF will overwrite the previous one...")

message_container = st.container()

uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

if uploaded_file is not None:
    parser = PDFParser()
    text = parser.load_document(uploaded_file)
    parser.save_to_file(text, "./user_upload.txt")

    with message_container:
        st.success("PDF uploaded successfully!")
