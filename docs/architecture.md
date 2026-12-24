
# System Architecture

## 1. Architecture Overview

AgentHub follows a local-first, modular architecture designed to support extensibility, maintainability and testability.

The system initially follows a modular monolith architecture, with a separate frontend and backend. External services and AI models are accessed through replaceable integrations.

```mermaid
flowchart TD
    USER[User] <--> UI[React User Interface]
    UI <--> API[FastAPI Backend]

    subgraph Backend
        API <--> AGENT[Agent Runtime]
        API <--> TASKS[Task Management]
        API <--> SPEECH[Speech Processing]

        AGENT <--> MEMORY[Memory Management]
        AGENT <--> LLM[LLM Provider Interface]
        AGENT <--> TOOLS[Tool Management]

        TOOLS --> SECURITY[Security and Permissions]
        SECURITY --> EXECUTION[Tool Execution]
    end

    LLM <--> OLLAMA[Ollama]
    OLLAMA <--> MODEL[Local LLM]

    SPEECH <--> WHISPER[Local Whisper Model]

    MEMORY <--> DB[(SQLite)]
    TASKS <--> DB

    EXECUTION --> FILES[File System]
    EXECUTION --> TASKS
    EXECUTION -.-> CODEX[Codex - Future]
    EXECUTION -.-> GMAIL[Gmail - Future]
    EXECUTION -.-> CALENDAR[Calendar - Future]
    EXECUTION -.-> GITHUB[GitHub - Future]
```

## 2. System Components

| Component | Responsibility |
|---|---|
| User Interface | Provides chat, voice input, task management and activity views. |
| Backend API | Handles frontend communication, validation and application requests. |
| Agent Runtime | Interprets requests, coordinates tool calls and manages task execution. |
| Task Management | Manages tasks, priorities, deadlines, completion status and daily briefings. |
| LLM Provider | Provides an abstraction for communication with language models. |
| Speech Processing | Converts recorded speech into text locally. |
| Tool Management | Handles tool registration, discovery and configuration. |
| Tool Execution | Executes validated and authorised tool calls. |
| Memory Management | Stores and retrieves relevant conversation and execution context. |
| Security and Permissions | Enforces access restrictions and user approval requirements. |
| Database | Provides persistent application storage. |

## 3. Architectural Principles

### 3.1 Separation of Concerns

Each module shall have a clearly defined responsibility. Business logic, infrastructure, presentation and external integrations shall remain separated.

### 3.2 Dependency Inversion

High-level application logic shall depend on abstractions rather than concrete implementations.

```mermaid
flowchart TD
    A[Agent Runtime] --> B[LLM Provider Interface]
    C[Ollama Provider] -. implements .-> B
    D[LM Studio Provider] -. implements .-> B
    E[Cloud LLM Provider] -. implements .-> B
```

Alternative providers can be introduced without modifying the core agent logic.

### 3.3 Dependency Injection

Concrete implementations shall be supplied to application components through dependency injection.

### 3.4 Local-First Design

AI inference, speech recognition and persistent storage shall operate locally by default.

Cloud services shall remain optional.

### 3.5 Extensibility

New tools and integrations shall be introduced through defined interfaces and a tool registration mechanism.

### 3.6 Deterministic Business Logic

Operations such as task persistence, deadline calculation, permission enforcement and input validation shall be handled by application code rather than delegated to the LLM.

## 4. Agent Execution Flow

The agent runtime operates through an iterative execution loop.

```mermaid
flowchart TD
    A[Receive User Request] --> B[Retrieve Relevant Context]
    B --> C[Request LLM Response]
    C --> D{Tool Call Required?}

    D -->|No| E[Return Final Response]
    D -->|Yes| F[Validate Tool Request]
    F --> G{Approval Required?}
    G -->|Yes| H[Request User Approval]
    H -->|Approved| I[Execute Tool]
    H -->|Rejected| J[Return Rejection Result]
    G -->|No| I

    I --> K[Return Tool Result to Runtime]
    J --> K
    K --> L{Execution Limit Reached?}
    L -->|No| C
    L -->|Yes| M[Stop and Report Status]

    E --> N[Persist Relevant History]
    M --> N
```

The runtime shall enforce execution limits and handle tool failures to prevent uncontrolled execution loops.

## 5. Task Management

Task management shall operate as an independent application module.

The module shall support:

- Manual task creation and modification.
- Task creation through natural language.
- Priorities and deadlines.
- Task completion status.
- Upcoming and overdue task views.
- Daily briefing generation when the application is opened.

The agent shall interact with task management through registered tools and application services.

## 6. Voice Interaction

```mermaid
flowchart LR
    A[Microphone] --> B[Audio Recording]
    B --> C[Local Whisper Model]
    C --> D[Transcribed Text]
    D --> E[Agent Runtime]
    E --> F[Agent Response]
```

Voice input shall be converted into text before being processed by the agent runtime.

## 7. Data Persistence

The initial system shall use SQLite for persistent storage.

The database shall store:

- Tasks and task metadata.
- Conversation history.
- Agent execution records.
- Tool execution results.
- Application configuration.

Credentials and authentication tokens shall be stored separately using appropriate secure storage mechanisms.

## 8. Security Architecture

The system shall apply the following security principles:

- Least privilege.
- Explicit user approval for sensitive actions.
- Restricted file system access.
- Tool input and output validation.
- Secure credential management.
- Execution timeouts and iteration limits.
- Protection against untrusted instructions in external data.
- Activity logging without exposing credentials.
- No secrets or personal data committed to GitHub.

The language model shall not have unrestricted access to the operating system or external services.

## 9. Component Communication

| Communication | Mechanism |
|---|---|
| Frontend to Backend | REST API |
| Backend to Agent Runtime | Internal application interfaces |
| Runtime to LLM Provider | Provider interface |
| Ollama Provider to Ollama | Local HTTP API |
| Runtime to Tools | Registered tool interfaces |
| Backend to Database | Data access layer |
| Speech Processing | Local model integration |

## 10. Deployment Architecture

### Local Deployment

```mermaid
flowchart TD
    subgraph Local Computer
        A[Browser] <--> B[Frontend]
        B <--> C[Backend]
        C <--> D[Ollama]
        C <--> E[Whisper]
        C <--> F[(SQLite)]
        C <--> G[Authorised Local Files]
    end
```

The application shall be designed to run on a single consumer-grade computer.

### Future Cloud Deployment

The architecture shall accommodate optional deployment to Microsoft Azure.

Potential future additions include:

- Docker containerisation.
- GitHub Actions CI/CD.
- Azure Container Apps.
- Infrastructure as Code.
- Cloud monitoring and observability.
- Optional remote LLM providers.

## 11. Architecture Evolution

The architecture may evolve to support specialised agents, multi-agent orchestration, additional integrations and distributed deployment.

Architectural decisions shall be documented and reviewed as the project progresses.
