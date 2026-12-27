
import numpy as np
import faiss
import streamlit as st

from sentence_transformers import SentenceTransformer
from openai import OpenAI


# ---------------------------------
# Load and cache embedding model
# ---------------------------------

@st.cache_resource
def get_embedding_model():

    return SentenceTransformer("all-MiniLM-L6-v2")


# ---------------------------------
# Create Groq client
# ---------------------------------

def get_client(api_key):

    return OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )


# ---------------------------------
# Create FAISS index
# ---------------------------------

def create_index(chunks):

    if not chunks:
        raise ValueError("No document chunks available.")

    embedding_model = get_embedding_model()

    texts = [chunk["text"] for chunk in chunks]

    embeddings = embedding_model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    index = faiss.IndexFlatIP(
        embeddings.shape[1]
    )

    index.add(embeddings)

    return index


# ---------------------------------
# Retrieve relevant PDF chunks
# ---------------------------------

def retrieve_chunks(
    question,
    chunks,
    index,
    chat_history=None
):

    if not chunks or index is None:
        return []

    if chat_history is None:
        chat_history = []

    # Add recent context for follow-up questions
    previous_context = ""

    for message in chat_history[-4:]:

        previous_context += (
            message["content"] + " "
        )

    search_query = (
        previous_context + question
    )

    embedding_model = get_embedding_model()

    query_embedding = embedding_model.encode(
        [search_query],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    ).astype("float32")

    scores, ids = index.search(
        query_embedding,
        min(6, len(chunks))
    )

    relevant_chunks = [
        chunks[i]
        for i in ids[0]
        if i >= 0
    ]

    return relevant_chunks


# ---------------------------------
# Ask questions using Groq
# ---------------------------------

def ask_question(
    question,
    chunks,
    index,
    api_key,
    chat_history=None
):

    client = get_client(api_key)

    relevant_chunks = retrieve_chunks(
        question,
        chunks,
        index,
        chat_history
    )

    if not relevant_chunks:
        return (
            "I could not find relevant information in the uploaded PDFs.",
            []
        )

    # Prepare document context
    context = "\n\n".join(
        f"File: {chunk.get('source', 'PDF')} | "
        f"Page: {chunk.get('page', 'Unknown')} | "
        f"Content: {chunk['text']}"
        for chunk in relevant_chunks
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are DocBot, a PDF question-answering assistant. "
                "Answer using only the provided document context. "
                "Use conversation history to understand follow-up questions. "
                "Never invent facts. "
                "If information is unavailable, clearly say so. "
                "Give clear and concise answers."
            )
        },
        {
            "role": "system",
            "content": (
                f"Relevant document context:\n{context}"
            )
        }
    ]

    # Add recent chat history
    if chat_history:

        for message in chat_history[-6:]:

            if message["role"] in [
                "user",
                "assistant"
            ]:

                messages.append({
                    "role": message["role"],
                    "content": message["content"]
                })

    messages.append({
        "role": "user",
        "content": question
    })

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=messages
    )

    answer = response.choices[0].message.content

    # Collect source references
    source_pages = []

    for chunk in relevant_chunks:

        source_name = chunk.get(
            "source",
            "PDF"
        )

        page_number = chunk.get(
            "page",
            "Unknown"
        )

        source = (
            f"{source_name} - Page {page_number}"
        )

        if source not in source_pages:
            source_pages.append(source)

    return answer, source_pages


# ---------------------------------
# Generate PDF summaries
# ---------------------------------

def generate_summary(chunks, api_key):

    if not chunks:
        raise ValueError("No PDF documents available.")

    client = get_client(api_key)

    # Group chunks by PDF filename
    documents = {}

    for chunk in chunks:

        filename = chunk.get(
            "source",
            "PDF"
        )

        if filename not in documents:
            documents[filename] = []

        documents[filename].append(
            chunk["text"]
        )

    summaries = {}

    # Generate summary for each PDF
    for filename, texts in documents.items():

        document_text = "\n\n".join(texts)

        # Limit input size for API request
        document_text = document_text[:40000]

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional document summarization assistant. "
                        "Create a structured summary using only the supplied content. "
                        "Include the main topics, important facts, key points "
                        "and conclusions. Never invent information."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Summarize this PDF document:\n\n"
                        f"{document_text}"
                    )
                }
            ]
        )

        summaries[filename] = (
            response.choices[0].message.content
        )

    return summaries
