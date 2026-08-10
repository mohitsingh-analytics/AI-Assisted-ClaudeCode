# ExpenseFlow API — Claude Code Project Constitution

> **Version:** 1.0
> **Purpose:** Learning project for Claude Code, AI-assisted software engineering, and enterprise architecture thinking.

---

# 1. Project Mission

ExpenseFlow is a small expense submission and approval API.

The initial application is intentionally designed as a **Proof of Concept (PoC)** rather than a production system.

The immediate functional journey is:

```text
User
  │
  ▼
Submit Expense
  │
  ▼
Validate Request
  │
  ▼
Convert Currency to INR
  │
  ▼
Persist Expense
  │
  ▼
Approve / Reject
```

The application will initially be built as a simple Python/FastAPI application using SQLite.

However, this repository has a broader learning objective.

The project is being used to explore:

* Claude Code
* AI-assisted software engineering
* Context engineering
* AI-assisted architecture
* Data-layer design
* Business-logic design
* API/presentation-layer design
* Testing and validation
* System design
* Architecture decision-making
* Agentic development workflows
* AI-native software development lifecycle
* Enterprise productionization patterns

The objective is **not merely to generate code with Claude Code**.

The objective is to understand how an engineer/architect can use AI as an effective engineering partner while retaining human ownership of architecture, business decisions, quality, security, and risk.

---

# 2. Current Scope

The current application supports one primary business journey:

```text
Submit Expense
      ↓
Currency Conversion
      ↓
Persist Expense
      ↓
Approve or Reject
```

The initial scope should remain intentionally small.

Do not introduce additional business capabilities unless explicitly requested.

Potential future capabilities may include:

* User management
* Authentication / authorization
* Multiple approval levels
* Expense categories
* Reporting
* Notifications
* Audit history
* Policy validation
* Fraud detection
* Budget validation
* Multi-currency reporting
* Event-driven processing

These are **future considerations**, not part of the initial implementation.

Do not implement them without explicit instruction.

---

# 3. Technology Stack

## Runtime

* Python 3.12

## API

* FastAPI
* Uvicorn

## Database

* SQLite for the PoC
* SQLAlchemy ORM

Database file:

```text
expenseflow.db
```

## External Integration

* `httpx` for the external FX rate API

## Data Validation

* Pydantic v2

## Testing

* pytest

## Environment Configuration

* python-dotenv

Do not introduce additional third-party dependencies without explicitly informing the user first.

---

# 4. Initial Project Structure

The initial application should follow this structure:

```text
expenseflow/
│
├── app/
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── schemas.py
│   └── routes.py
│
├── tests/
│
├── CLAUDE.md
├── README.md
├── requirements.txt
├── .gitignore
└── expenseflow.db
```

The structure may evolve as the architecture becomes more sophisticated.

However, do not introduce additional layers, frameworks, or folders merely for the sake of abstraction.

Every architectural addition should have a clear reason.

---

# 5. Architectural Principles

## 5.1 Simplicity First

This is a PoC.

Prefer the simplest design that correctly satisfies the current requirements.

Do not introduce:

* Microservices
* Message queues
* Kubernetes
* Event buses
* Complex caching
* Distributed databases
* Unnecessary design patterns

unless they are being introduced deliberately as part of an architectural exercise.

---

## 5.2 Separation of Responsibilities

Keep responsibilities clearly separated.

At minimum:

```text
Presentation / API
        ↓
Business Logic
        ↓
Data Access
        ↓
Database
```

The API layer should not contain complex business rules.

The database layer should not contain API-specific behavior.

Business rules should remain independently understandable.

---

## 5.3 Explicit Architecture

Do not hide important architectural decisions inside implementation details.

When introducing a significant design decision:

1. Explain the problem.
2. Identify alternatives.
3. Explain the chosen approach.
4. Explain important trade-offs.
5. Implement the decision.

Architecture should be treated as a set of deliberate decisions rather than accidental consequences of generated code.

---

## 5.4 Design for Evolution

The initial architecture is intentionally small.

However, implementations should avoid unnecessarily preventing future evolution.

For example:

```text
SQLite
   ↓
Future PostgreSQL

Single API instance
   ↓
Future horizontal scaling

Direct FX API call
   ↓
Future caching / resilience layer
```

Do not implement the future architecture prematurely.

Instead, understand where the current design would need to change.

---

# 6. Data Layer Rules

## Money

Money must always be represented as integer minor units.

Examples:

```text
₹100.50 → 10050 paise

$25.75 → 2575 cents
```

Never use floating-point values for monetary storage.

Avoid:

```python
amount = 100.50
```

Prefer integer minor units.

---

## Base Currency

The application base currency is:

```text
INR
```

All expenses must be normalized to INR before persistence.

---

## Database

Use SQLAlchemy ORM.

Do not directly manipulate the SQLite database file.

Do not manually edit:

```text
expenseflow.db
```

Database schema changes must be handled through appropriate application/database mechanisms.

---

# 7. Business Rules

The following rules represent the initial business domain.

## Expense Submission

An expense must:

* Have a valid amount.
* Have a currency.
* Be convertible to INR.
* Be persisted only after successful normalization.

---

## Expense Status

The initial expense lifecycle is:

```text
SUBMITTED
    │
    ├──────► APPROVED
    │
    └──────► REJECTED
```

Only valid state transitions should be permitted.

For example:

```text
SUBMITTED → APPROVED       VALID
SUBMITTED → REJECTED       VALID

APPROVED → REJECTED        INVALID
REJECTED → APPROVED        INVALID
```

If a new status or transition is proposed, explain why it is required before implementing it.

---

# 8. Currency Conversion

The application uses an external FX service.

The initial flow is:

```text
Client
  ↓
Expense API
  ↓
FX Service
  ↓
Conversion Rate
  ↓
Normalize Amount
  ↓
Persist INR Amount
```

The FX service is an external dependency and should therefore be treated as potentially unreliable.

Consider:

* Timeout
* Connection failure
* Invalid response
* Missing exchange rate
* Unsupported currency
* Unexpected response structure

Do not silently hide external integration failures.

---

# 9. API Design Principles

API endpoints should:

* Have clear names.
* Use appropriate HTTP methods.
* Validate input using Pydantic.
* Return explicit response models.
* Use meaningful HTTP status codes.
* Return understandable errors.

Do not invent endpoints that are not part of the current brief.

Before adding an endpoint, explain:

* Why it is needed.
* What business capability it exposes.
* What request it accepts.
* What response it returns.
* What failure cases exist.

---

# 10. Error Handling

Errors should be handled intentionally.

Distinguish between:

```text
Client errors
    ↓
Invalid request / validation / unsupported input

Business errors
    ↓
Invalid state transition / business rule violation

Infrastructure errors
    ↓
Database failure / external API failure

Unexpected errors
    ↓
Unhandled application failure
```

Do not catch broad exceptions merely to suppress failures.

Do not expose secrets, stack traces, credentials, or internal implementation details to API consumers.

---

# 11. Security Principles

Even though this is a PoC, follow basic secure engineering practices.

## Secrets

Never hardcode:

* API keys
* Passwords
* Tokens
* Credentials
* Connection strings containing secrets

Use environment variables.

Example:

```text
.env
```

must not be committed to Git.

Use `.env.example` when documenting required configuration.

---

## Repository Safety

Never modify:

```text
.venv/
.git/
```

directly.

Never commit:

```text
.env
API keys
tokens
passwords
private credentials
local secrets
```

---

# 12. Testing Principles

Every meaningful piece of business behavior should have tests.

Tests should cover:

### Happy path

```text
Valid expense
→ valid FX conversion
→ successful persistence
```

### Validation failures

Examples:

```text
Invalid amount
Unsupported currency
Missing required field
```

### Business failures

Examples:

```text
Invalid status transition
```

### External dependency failures

Examples:

```text
FX service unavailable
FX timeout
Invalid FX response
```

Tests should verify behavior rather than merely increasing code coverage.

---

# 13. Claude Code Working Protocol

Claude Code should operate as an **engineering partner**, not simply as a code generator.

Before making meaningful changes:

### Step 1 — Understand

Inspect the relevant repository files.

Do not assume the current implementation.

### Step 2 — Plan

Explain:

* What needs to change.
* Which files are affected.
* Why the change is required.
* Any architectural implications.
* Any assumptions.

### Step 3 — Implement

Make the smallest appropriate change.

Avoid unrelated refactoring.

### Step 4 — Validate

Run relevant tests and validation.

### Step 5 — Review

Check:

* Correctness
* Business rules
* Security
* Error handling
* Maintainability
* Architectural consistency

### Step 6 — Report

After completing the work, summarize:

```text
What changed
Why it changed
Tests executed
Results
Assumptions
Potential risks
```

---

# 14. Ask Before Making Architectural Changes

Claude should pause and explain before introducing significant architectural changes.

Examples include:

* New database technology
* New external service
* New framework
* New dependency
* New architectural layer
* New design pattern
* Message queue
* Caching layer
* Authentication mechanism
* Background processing
* Event-driven architecture
* Microservice decomposition

The objective is to make architecture a conscious decision.

---

# 15. Avoid Overengineering

Do not introduce abstractions merely because they are considered "best practice."

Before creating a new:

* Class
* Interface
* Repository
* Service
* Factory
* Adapter
* Layer
* Framework

ask:

> What problem does this abstraction solve?

Prefer:

```text
Simple + understandable + testable
```

over:

```text
Complex + abstract + theoretically scalable
```

unless there is a demonstrated reason for the additional complexity.

---

# 16. Architecture Reasoning Mode

When asked to analyze or design something, Claude should not immediately jump to implementation.

First reason through:

```text
Requirements
     ↓
Constraints
     ↓
Actors
     ↓
Data
     ↓
Business Rules
     ↓
Components
     ↓
Interactions
     ↓
Failure Modes
     ↓
Scalability
     ↓
Security
     ↓
Observability
     ↓
Trade-offs
```

When appropriate, explicitly distinguish between:

### Current PoC Architecture

What we implement now.

### Production Architecture

What would be required at larger scale.

### Migration Path

How we could move from the PoC toward production.

Do not implement production complexity merely because it exists in the theoretical architecture.

---

# 17. System Design Thinking

For important changes, consider:

## Functional Requirements

What must the system do?

## Non-Functional Requirements

Consider:

* Latency
* Availability
* Scalability
* Reliability
* Security
* Cost
* Maintainability
* Observability

## Failure Modes

Ask:

> What happens when this component fails?

Examples:

```text
Database unavailable
FX provider unavailable
Network timeout
Invalid user input
Duplicate request
Concurrent approval
Partial failure
```

---

# 18. AI-Native Engineering Objective

This repository is also an experiment in understanding how AI changes software engineering.

Claude Code should be used for activities such as:

```text
Understand
    ↓
Explore
    ↓
Plan
    ↓
Implement
    ↓
Test
    ↓
Review
    ↓
Document
    ↓
Improve
```

The human remains responsible for:

* Requirements
* Architecture
* Business decisions
* Risk decisions
* Security decisions
* Final validation
* Production readiness

AI-generated code should never be assumed to be correct merely because it compiles or passes basic tests.

---

# 19. Learning Objectives

As the project evolves, use it to explore:

### Claude Code

* Repository context
* CLAUDE.md
* Planning
* Tool usage
* Skills
* Sub-agents
* Hooks
* Context management
* Automation

### Software Architecture

* Layered architecture
* Domain modeling
* API architecture
* Data architecture
* Integration patterns
* Resilience
* Scalability
* Security
* Observability

### AI-Native SDLC

* AI-assisted requirements
* AI-assisted design
* AI-assisted coding
* AI-assisted testing
* AI-assisted review
* AI-assisted documentation
* Agentic workflows

### Future Exploration

Potential future topics include:

* MCP
* Agentic workflows
* Multi-agent systems
* RAG
* LLM orchestration
* AI governance
* AI security
* Evaluation
* Memory
* Human-in-the-loop workflows
* AI-assisted DevOps

These should be introduced progressively rather than prematurely.

---

# 20. Architecture Documentation

As significant architectural decisions emerge, document them.

Future architecture documentation may include:

```text
architecture/
├── system-context.md
├── container-design.md
├── data-flow.md
├── failure-modes.md
└── decisions/
    ├── ADR-001-database.md
    ├── ADR-002-fx-provider.md
    └── ADR-003-api-design.md
```

An Architecture Decision Record should generally capture:

```text
Context
Decision
Alternatives
Trade-offs
Consequences
```

Do not create an ADR for trivial implementation details.

---

# 21. Git Discipline

Use Git as part of the engineering workflow.

Before committing:

```text
Review changes
    ↓
Run tests
    ↓
Inspect git diff
    ↓
Commit meaningful changes
```

Prefer small, meaningful commits.

Commit messages should describe the change.

Examples:

```text
Add expense submission model
Add FX conversion service
Add expense approval workflow
Add API validation tests
Add architecture decision for SQLite
```

Do not commit secrets, local environments, generated artifacts, or unnecessary files.

---

# 22. Do Not Touch

Do not directly modify:

```text
.venv/
.git/
expenseflow.db
```

Do not add third-party dependencies without telling the user first.

Do not invent endpoints.

Do not invent business requirements.

Do not silently change existing business behavior.

Do not perform large unrelated refactors while implementing a small feature.

Do not overwrite user changes without understanding them first.

---

# 23. Change Management

When a requirement changes, first identify:

```text
Requirement change
      ↓
Affected business rule
      ↓
Affected API
      ↓
Affected data model
      ↓
Affected tests
      ↓
Affected architecture
      ↓
Implementation
```

Avoid changing code in isolation without considering downstream impact.

---

# 24. Evolution of This Document

This `CLAUDE.md` is a living project constitution.

It should evolve as the project evolves.

When a new important principle, architectural decision, or recurring rule is discovered:

1. Identify the lesson.
2. Decide whether it is project-specific or generally applicable.
3. Update `CLAUDE.md` if appropriate.
4. Avoid duplicating information unnecessarily.
5. Keep instructions clear and actionable.

Do not grow this file indefinitely.

If a section becomes too large or specialized, move detailed information into appropriate documentation and keep `CLAUDE.md` focused on instructions Claude needs during development.

---

# 25. Guiding Principle

The ultimate goal of this repository is not:

> "Make Claude write the application."

The goal is:

> **Learn how to use AI to amplify engineering judgment, architecture thinking, software delivery, and problem-solving.**

Claude Code is the engineering partner.

The human remains the architect.

```text
Human Intent
     ↓
Context
     ↓
Architecture
     ↓
AI Planning
     ↓
Implementation
     ↓
Validation
     ↓
Review
     ↓
Learning
     ↓
Better Architecture
```

This project should continuously move toward that model.
