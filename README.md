
# 🤖 DocBot – AI-Powered PDF Assistant

DocBot is an AI-powered document question-answering application that allows users to upload PDF files, ask questions in natural language, and receive context-aware answers based on the uploaded documents.

It uses Retrieval-Augmented Generation (RAG) to retrieve relevant document content and generate accurate responses with source references.

## ✨ Features

- 📄 Upload and process multiple PDF documents.
- 🔍 Extract text and split it into manageable chunks.
- 🧠 Generate semantic embeddings using Sentence Transformers.
- ⚡ Perform similarity search using FAISS.
- 💬 Ask questions about uploaded PDFs in natural language.
- 🤖 Generate AI-powered answers using Groq.
- 📚 Display source references for generated answers.
- 📝 Generate and download PDF summaries.
- 🗂️ Maintain conversational context for follow-up questions.
- 🌙 Dark-themed interactive dashboard built with Streamlit.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | User interface |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| Groq API | AI answer generation |
| PyPDF | PDF text extraction |
| NumPy | Numerical operations |
| OpenAI Python SDK | Groq-compatible API client |

## ⚙️ How It Works

1. User uploads one or more PDF documents.
2. DocBot extracts text from the PDFs.
3. Extracted text is divided into smaller chunks.
4. Sentence Transformers converts chunks into embeddings.
5. FAISS stores and searches the vector representations.
6. When a user asks a question, relevant chunks are retrieved.
7. Groq generates an answer using the retrieved context.
8. DocBot displays the answer along with source references.

## 📁 Project Structure

```text
DocBot/
│
├── app.py
├── document_processor.py
├── rag_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shyamamishra/DocBot.git
cd DocBot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API key

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from [Groq Console](https://console.groq.com/keys).

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

`http://localhost:8501`

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| GROQ_API_KEY | API key used for AI answer generation |

Never upload your `.env` file or expose your API key publicly.

## 🎯 Project Goal

The goal of DocBot is to make information retrieval from lengthy PDF documents easier and faster through conversational AI.

Instead of manually searching through documents, users can simply ask questions and receive relevant answers with document references.

## 👩‍💻 Developer

**Shyama Mishra**

- GitHub: [@shyamamishra](https://github.com/shyamamishra)
- LinkedIn: [Shyama Mishra](https://www.linkedin.com/in/shyama-mishra-a25493319/)

---

⭐ If you find this project useful, consider giving it a star!
