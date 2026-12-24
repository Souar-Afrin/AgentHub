
# Technology Decisions

| Component | Technology | Rationale |
|---|---|---|
| Frontend | React + TypeScript | Component-based development and type safety. |
| Backend API | FastAPI | Lightweight Python framework with validation and API documentation. |
| Agent Runtime | Python | Strong ecosystem for AI and machine learning. |
| Database | SQLite | Lightweight local persistence without a separate database server. |
| LLM Inference | Ollama | Local model execution and tool calling support. |
| LLM | Qwen3 4B | Initial candidate suitable for consumer-grade hardware. |
| Speech Recognition | Whisper | Local speech-to-text without paid API usage. |
| Backend Testing | Pytest | Automated testing of Python modules. |
| Containerisation | Docker | Reproducible environments and portable deployment. |
| CI/CD | GitHub Actions | Automated testing, building and deployment. |
| Cloud | Microsoft Azure | Optional future cloud deployment. |

Technology choices may be revised based on implementation experience, performance testing and evolving requirements.
