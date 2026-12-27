
import os
import streamlit as st
from dotenv import load_dotenv

from document_processor import extract_text, split_text
from rag_pipeline import create_index, ask_question, generate_summary


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

st.set_page_config(
    page_title="DocBot | AI Document Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# DARK THEME DESIGN
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(79,140,255,.13), transparent 35%),
        radial-gradient(ellipse at 90% 5%, rgba(139,92,246,.13), transparent 35%),
        #0b1020;
    color: #edf2ff;
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

section[data-testid="stSidebar"] {
    background: #10182a;
    border-right: 1px solid #26344f;
}

h1, h2, h3, p, label {
    color: #edf2ff;
}

.hero {
    background: linear-gradient(120deg, #192747, #29204f);
    border: 1px solid #35436b;
    border-radius: 20px;
    padding: 28px;
    margin-bottom: 25px;
}

.hero-title {
    font-size: 30px;
    font-weight: 800;
    color: white;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 14px;
    color: #bdc9e2;
    line-height: 1.7;
}

.metric-card {
    background: linear-gradient(145deg, #17243c, #131b2e);
    border: 1px solid #26344f;
    border-radius: 16px;
    padding: 20px;
    min-height: 115px;
}

.metric-label {
    color: #9eacc8;
    font-size: 13px;
    margin-bottom: 10px;
}

.metric-value {
    color: white;
    font-size: 28px;
    font-weight: 800;
}

.metric-icon {
    font-size: 20px;
    margin-bottom: 8px;
}

.section-heading {
    font-size: 21px;
    font-weight: 700;
    color: #f4f6ff;
    margin: 15px 0 10px;
}

div[data-testid="stTabs"] button {
    color: #aebbd4;
    font-weight: 600;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: white;
    border-bottom-color: #9b7bff;
}

.stButton > button {
    background: linear-gradient(100deg, #6d55df, #4f8cff);
    color: white;
    border: 0;
    border-radius: 10px;
    padding: 10px 15px;
    font-weight: 600;
}

.stButton > button:hover {
    color: white;
    border: 0;
    filter: brightness(1.12);
}

.stDownloadButton > button {
    background: #202d47;
    border: 1px solid #35476a;
    color: white;
    border-radius: 9px;
}

.stTextInput input {
    background: #111b2e;
    color: white;
    border: 1px solid #34425e;
}

div[data-testid="stFileUploader"] {
    background: #151f34;
    border: 1px dashed #596b91;
    border-radius: 14px;
    padding: 12px;
}

div[data-testid="stChatMessage"] {
    background: #151f34;
    border: 1px solid #263653;
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
}

div[data-testid="stExpander"] {
    background: #141e32;
    border: 1px solid #2a3956;
    border-radius: 12px;
}

.document-item {
    background: #17243a;
    border: 1px solid #2b3b59;
    border-radius: 10px;
    padding: 11px;
    margin: 7px 0;
    color: #e7edff;
    font-size: 13px;
    overflow-wrap: anywhere;
}

hr {
    border-color: #293751;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "chunks": [],
    "index": None,
    "messages": [],
    "processed_files": [],
    "summaries": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def show_sources(sources):

    if not sources:
        return

    with st.expander("📚 View answer sources"):

        for source in sources:

            if isinstance(source, dict):

                filename = source.get(
                    "source",
                    source.get("filename", "PDF document")
                )

                page = source.get("page", "?")

                st.write(f"📄 {filename} — Page {page}")

            else:
                st.write(f"📄 {source}")


def reset_documents():

    st.session_state.chunks = []
    st.session_state.index = None
    st.session_state.messages = []
    st.session_state.processed_files = []
    st.session_state.summaries = {}


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🤖 DocBot")
    st.caption("Your AI-powered PDF assistant")

    st.divider()

    st.markdown("### 📂 Upload Documents")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("⚡ Process Documents", use_container_width=True):

        if not api_key:

            st.error("GROQ_API_KEY not found in .env file.")

        elif not uploaded_files:

            st.warning("Please upload at least one PDF.")

        else:

            all_chunks = []
            processed_names = []

            try:

                with st.spinner("Reading PDFs and creating embeddings..."):

                    for pdf in uploaded_files:

                        pdf.seek(0)

                        pages = extract_text(pdf)
                        chunks = split_text(pages)

                        for chunk in chunks:
                            chunk["source"] = pdf.name

                        if chunks:
                            all_chunks.extend(chunks)
                            processed_names.append(pdf.name)

                    if not all_chunks:

                        st.error("No readable text found in uploaded PDFs.")

                    else:

                        index = create_index(all_chunks)

                        st.session_state.chunks = all_chunks
                        st.session_state.index = index
                        st.session_state.messages = []
                        st.session_state.summaries = {}
                        st.session_state.processed_files = processed_names

                        st.success(
                            f"{len(processed_names)} PDF(s) processed successfully!"
                        )

            except Exception as e:

                st.error(f"Error while processing PDFs: {e}")

    st.divider()

    st.markdown("### 📑 Processed Documents")

    if st.session_state.processed_files:

        for filename in st.session_state.processed_files:

            st.markdown(
                f'<div class="document-item">📄 {filename}</div>',
                unsafe_allow_html=True
            )

        st.caption(
            f"Total chunks: {len(st.session_state.chunks)}"
        )

    else:

        st.caption("No documents processed yet.")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    if st.button("Remove All Documents", use_container_width=True):

        reset_documents()
        st.rerun()

    st.divider()

    st.caption("DocBot • AI Document Assistant")


# --------------------------------------------------
# MAIN DASHBOARD HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-title">
        Your Documents. One AI Assistant. ✨
    </div>
    <div class="hero-subtitle">
        Upload your PDFs, ask questions in natural language,
        and get context-aware answers with document references.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">📄</div>
        <div class="metric-label">Uploaded Documents</div>
        <div class="metric-value">{len(st.session_state.processed_files)}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">🧩</div>
        <div class="metric-label">Text Chunks</div>
        <div class="metric-value">{len(st.session_state.chunks)}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">💬</div>
        <div class="metric-label">Chat Messages</div>
        <div class="metric-value">{len(st.session_state.messages)}</div>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

chat_tab, summary_tab, documents_tab = st.tabs([
    "💬 Chat with PDFs",
    "📝 PDF Summary",
    "📚 Documents"
])


# --------------------------------------------------
# CHAT TAB
# --------------------------------------------------

with chat_tab:

    st.markdown(
        '<div class="section-heading">Ask Your Documents</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Search your uploaded PDFs and get answers based on their content."
    )

    if st.session_state.index is None:

        st.info(
            "Upload PDF documents from the sidebar and click "
            "**Process Documents** to start chatting."
        )

    else:

        st.markdown("**Try asking:**")

        suggestions = [
            "Give me a short overview of this document.",
            "What are the most important points?",
            "What is my CGPA?"
        ]

        suggestion_cols = st.columns(3)

        for i, suggestion in enumerate(suggestions):

            with suggestion_cols[i]:

                if st.button(
                    suggestion,
                    key=f"suggestion_{i}",
                    use_container_width=True
                ):

                    st.session_state["selected_question"] = suggestion

        # Display previous messages

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                if message["role"] == "assistant":

                    show_sources(message.get("sources", []))

        question = st.chat_input(
            "Ask a question about your PDFs..."
        )

        if st.session_state.get("selected_question"):

            question = st.session_state.selected_question
            st.session_state.selected_question = None

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Searching documents and generating answer..."):

                    try:

                        chat_history = st.session_state.messages[:-1]

                        # IMPORTANT: Correct argument order
                        answer, sources = ask_question(
                            question,
                            st.session_state.chunks,
                            st.session_state.index,
                            api_key,
                            chat_history=chat_history
                        )

                        st.markdown(answer)

                        show_sources(sources)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    except Exception as e:

                        st.error(f"Something went wrong: {e}")


# --------------------------------------------------
# SUMMARY TAB
# --------------------------------------------------

with summary_tab:

    st.markdown(
        '<div class="section-heading">AI-powered PDF Summary</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Generate a structured summary of your uploaded PDF documents."
    )

    if st.session_state.index is None:

        st.info("Please upload and process PDF documents first.")

    else:

        if st.button(
            "✨ Generate PDF Summary",
            use_container_width=True
        ):

            if not api_key:

                st.error("GROQ_API_KEY not found in .env file.")

            else:

                try:

                    with st.spinner("Generating PDF summaries..."):

                        summaries = generate_summary(
                            st.session_state.chunks,
                            api_key
                        )

                        st.session_state.summaries = summaries

                    st.success("Summary generated successfully!")

                except Exception as e:

                    st.error(f"Summary generation failed: {e}")

        if st.session_state.summaries:

            for filename, summary in st.session_state.summaries.items():

                with st.expander(f"📄 {filename}", expanded=True):

                    st.markdown(summary)

                    st.download_button(
                        label="⬇️ Download Summary",
                        data=summary,
                        file_name=f"{filename.rsplit('.', 1)[0]}_summary.txt",
                        mime="text/plain",
                        key=f"download_{filename}"
                    )


# --------------------------------------------------
# DOCUMENTS TAB
# --------------------------------------------------

with documents_tab:

    st.markdown(
        '<div class="section-heading">Your Document Library</div>',
        unsafe_allow_html=True
    )

    if not st.session_state.processed_files:

        st.info("No documents available. Upload PDFs using the sidebar.")

    else:

        st.write(
            f"You currently have **{len(st.session_state.processed_files)}** "
            "processed document(s)."
        )

        for filename in st.session_state.processed_files:

            file_chunks = [
                chunk for chunk in st.session_state.chunks
                if chunk.get("source") == filename
            ]

            with st.expander(f"📄 {filename}"):

                st.write(f"**Text chunks:** {len(file_chunks)}")

                if file_chunks:

                    st.write("**Extracted text preview:**")

                    st.write(file_chunks[0]["text"][:700])

