# Project Overview

## What the Application Does

**AI Engineering Assistant** is a local-first developer knowledge assistant that combines a locally hosted Large Language Model (**Ollama + Llama 3.2**) with **Retrieval-Augmented Generation (RAG)** over user-uploaded technical documentation (PDF, TXT, Markdown).

Users can:
1. **Chat with a local LLM** in a persistent multi-turn conversation interface.
2. **Upload and index technical documents** into a local vector store (**ChromaDB**) with metadata tracked in **SQLite**.
3. **Ask grounded questions** that retrieve relevant document chunks, construct a cited prompt, and clearly distinguish between document-backed answers, general LLM knowledge, and insufficient evidence.
4. **Inspect source citations** (filename, chunk/page metadata, retrieved excerpt) separately from the generated answer.
5. **Run the Engineering Research Assistant workflow** (`/api/research`) to execute a deterministic, multi-step research pipeline returning structured findings with citations.

## The Problem It Solves

Engineering teams accumulate specifications, ADRs, runbooks, and PDFs that are hard to search by keyword alone. Cloud AI tools often require paid APIs or sending proprietary documents to third-party servers. This project demonstrates how to build a privacy-preserving, zero-API-cost RAG assistant that runs locally on Windows 11.

## High-Level Architecture

- **Frontend (`frontend/`)**: React 18 + TypeScript + Vite dark-theme developer UI communicating with FastAPI over REST.
- **Backend (`backend/`)**: Python 3.12 + FastAPI modular layered architecture (`api/routes` -> `services` -> `database/repositories` + `models`).
- **Storage**: SQLite (conversations, messages, document metadata) + ChromaDB (chunk text, metadata, and `nomic-embed-text` vectors).
- **Local AI**: Ollama (`http://localhost:11434`) serving `llama3.2` for generation and `nomic-embed-text` for embeddings.

