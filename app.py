
import streamlit as st
import fitz  # PyMuPDF

# Page configuration
st.set_page_config(
    page_title="AI StudyMate",
    page_icon="📚",
    layout="wide"
)

# Application title
st.title("📚 AI StudyMate")
st.subheader("Your AI-Powered Learning Companion")

st.write(
    "Upload your study PDF and extract text "
    "with page numbers."
)

st.divider()

# PDF upload
uploaded_file = st.file_uploader(
    "Upload your Study PDF",
    type=["pdf"]
)

if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    # Read PDF
    pdf_bytes = uploaded_file.read()
    pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

    st.write(f"Total Pages: {len(pdf_document)}")

    st.divider()
    st.subheader("📄 Extracted PDF Content")

    # Extract text page by page
    for page_number, page in enumerate(pdf_document, start=1):

        page_text = page.get_text()

        with st.expander(f"Page {page_number}"):

            if page_text.strip():
                st.write(page_text)
            else:
                st.warning("No extractable text found on this page.")

    pdf_document.close()

    st.success("PDF text extraction completed successfully!")

else:
    st.info("Please upload a PDF file to begin.")
