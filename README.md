# RAG Agent

A Flask-based Retrieval-Augmented Generation (RAG) API for education workflows. The project lets users upload PDF knowledge sources, ask student-facing or teacher-facing questions against that knowledge base, generate multiple-choice questions, and validate submitted answers.

## Features

- PDF ingestion into a per-user knowledge base
- Student-focused explanation endpoint
- Teacher-focused explanation endpoint
- Automatic MCQ generation from uploaded material
- Answer validation with weak-topic and improvement feedback
- PostgreSQL + `pgvector` storage through Agno
- Gemini-powered generation and embeddings

## Tech Stack

- Python
- Flask
- Agno
- Google Gemini
- PostgreSQL
- pgvector

## Project Structure

```text
.
|- brain.py        # Orchestrates the main agent entrypoints
|- gate.py         # Flask API routes
|- know_base.py    # Knowledge base ingestion and retrieval
|- question.py     # Question generation agent
|- student.py      # Student assistant agent
|- teacher.py      # Teacher assistant agent
|- validate.py     # Answer validation agent
|- wsgi.py         # Local app entrypoint
```

## Requirements

- Python 3.10+
- PostgreSQL database with `pgvector` enabled
- A Google API key with Gemini access

## Environment Variables

Create a `.env` file based on `.env.example`.

```env
GOOGLE_API_KEY=your_google_api_key
DATABASE_URL=postgresql+psycopg://user:password@host:5432/database
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run Locally

```bash
python wsgi.py
```

The API starts on `http://localhost:5000`.

## API Endpoints

### `POST /upload_pdf`

Adds one or more PDF URLs to a user's knowledge base.

Example payload:

```json
{
  "commonDetails": {
    "id": "user-123"
  },
  "serviceDetails": {
    "docsUrl": [
      "https://example.com/lesson.pdf"
    ]
  }
}
```

### `POST /student`

Returns a student-friendly explanation using the uploaded knowledge base.

### `POST /teacher`

Returns a teacher-focused explanation or teaching guidance using the uploaded knowledge base.

### `POST /question`

Generates 7 multiple-choice questions from the user's knowledge base.

### `POST /validate_answers`

Evaluates submitted answers and returns weak topics plus short improvement advice.

## Notes

- Each user's knowledge is stored in a dedicated vector table keyed by user ID.
- The current implementation expects PDF sources to be accessible by URL.
- This repository currently focuses on API behavior and agent orchestration rather than deployment automation.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
