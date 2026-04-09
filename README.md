# 🚀 Finveda API

A backend API system built using FastAPI that provides structured data processing and intelligent responses based on input datasets.

---

## 📌 Features

* RESTful API built with FastAPI
* Interactive API documentation using Swagger UI
* Clean and modular project structure
* OpenAPI specification included (`openapi.yaml`)
* Scalable and easy to extend

---

## 🏗️ Architecture & RAG Pipeline

The backend features a robust, production-ready document ingestion pipeline to crawl sites, structure data, and index high-quality text for intelligent RAG (Retrieval-Augmented Generation) responses:

1. **Selective HTML Extraction**: Extracts content intelligently from meaningful structural tags (`p`, `li`, `h1-h3`), avoiding navigational/script noise.
2. **Structure-Preserving Cleaner**: Keeps paragraph boundaries intact to enhance vector embedding semantics.
3. **Overlapping Chunking**: Blocks are chunked into 300-word segments with 50-word overlaps to preserve cross-boundary context.
4. **Validation Pipeline**: 3-level checks ensure only high-quality data enters the vector database.

---

## 📂 Project Structure

```
Finveda/
│── app/
│── openapi.yaml
│── README.md
│── requirements.txt
│── main.py
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```
git clone https://github.com/Lokesh754382/Finveda.git
cd Finveda
```

### 2. Create virtual environment

```
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```
pip install -r requirements.txt
```

### 4. Run the server

```
uvicorn main:app --reload
```

---

## 🌐 API Documentation

Once the server is running, access:

👉 Swagger UI: http://127.0.0.1:8000/docs

This provides:

* Interactive API testing
* Request/response schemas
* Endpoint details

---

## 📑 OpenAPI Specification

The API schema is available in:

```
openapi.yaml
```

---

## 🛠 Tech Stack

* Python
* FastAPI
* Uvicorn

---

## 📌 Future Improvements

* Add authentication (JWT)
* Deploy on cloud (AWS/GCP)
* Add database integration
* Improve response optimization

---

## 👨💻 Author

Lokesh Reddy
