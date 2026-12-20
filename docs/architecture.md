# System Architecture

## 1. Project Overview

Project: A Multi-Domain Intelligent Planning and
Progress Optimization Framework.

The system transforms user goals and contextual
information into structured plans, actionable tasks,
and measurable progress.

## 2. Architecture Style

The current system follows a partially layered
modular monolith architecture.

The backend is deployed as a single FastAPI
application with dedicated functional modules.

## 3. Technology Stack

- Frontend: Next.js and TypeScript
- Backend: Python and FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy
- Validation: Pydantic
- AI Infrastructure: Ollama
- LLM: llama3.2:3b
- Testing: unittest and FastAPI TestClient
- Version Control: Git and GitHub

## 4. Current Module Responsibilities

| Module                 | Responsibility                    |
| ---------------------- | --------------------------------- |
| main.py                | API endpoints and orchestration   |
| api/system.py          | System monitoring endpoints       |
| planning.py            | AI plan generation and validation |
| extraction.py          | Structured journal extraction     |
| progress.py            | Task completion calculations      |
| database.py            | Database connection and sessions  |
| models.py              | Database entity definitions       |
| schemas.py             | Input and output validation       |
| document_storage.py    | Goal document storage             |
| health.py              | Dependency readiness checks       |
| core/config.py         | Centralized configuration         |
| core/exceptions.py     | Custom AI exceptions              |
| core/error_handlers.py | HTTP error translation            |

## 5. Request Processing

```mermaid
flowchart TD
    A[Frontend] --> B[FastAPI]
    B --> C[Planning Service]
    B --> D[Extraction Service]
    B --> E[Progress Service]
    C --> F[Ollama]
    D --> F
    B --> G[SQLAlchemy]
    E --> G
    G --> H[PostgreSQL]
```

## 6. Error Handling

| Scenario               | HTTP Status |
| ---------------------- | ----------- |
| Resource not found     | 404         |
| Invalid AI response    | 502         |
| AI service unavailable | 503         |
| AI service timeout     | 504         |

AI service exceptions are translated into
appropriate HTTP responses.

Tested AI failure paths avoid database write calls.

## 7. Testing Strategy

The application uses deterministic automated
tests with mocked external dependencies.

| Test Module        | Tests |
| ------------------ | ----: |
| test_config.py     |     9 |
| test_system.py     |     6 |
| test_errors.py     |     7 |
| test_progress.py   |     8 |
| test_planning.py   |    15 |
| test_extraction.py |     8 |
| test_api_errors.py |     9 |
| Total              |    62 |

The manual_planning_demo.py script is excluded
from automatic test discovery.

## 8. Core Computer Science Integration

- OOP: Abstraction and dependency injection
- DBMS: ORM, sessions and data persistence
- DSA: Iteration and progress aggregation
- Computer Networks: HTTP and timeout handling
- Operating Systems: Environment configuration
- Software Engineering: Automated testing
- System Design: Modularity and reliability

## 9. Current Limitations

- AI-generated plans may contain logical errors.
- Resource feasibility is not independently verified.
- Progress calculation retrieves matching tasks
  into Python memory.
- Business logic remains partly coupled to API routes.
- Mocked tests do not prove database integrity.
- Authentication and authorization are planned.
- Production scalability has not been evaluated.

## 10. Planned Architecture Enhancements

- Domain-specific planning strategies
- Repository and service abstractions
- Database constraints and transaction management
- Task dependency graphs
- Cycle detection and topological sorting
- Priority-based scheduling
- Resource optimization
- Retrieval-Augmented Generation
- Progress deviation detection
- User-approved corrective recommendations

## 11. Architectural Principle

AI proposes.
Algorithms validate.
Optimization improves.
The user approves.
