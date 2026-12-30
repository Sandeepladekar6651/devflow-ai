
# DevFlow AI

**Multi-Agent Autonomous Software Development & Code Review Platform**

DevFlow AI is an AI-powered platform designed to assist developers with software development tasks using specialized AI agents.

The goal is to automate parts of the software development lifecycle, including repository analysis, implementation planning, code generation, testing, debugging, and code review.

## Problem Statement

Developers spend significant time understanding existing codebases, planning changes, writing code, debugging errors, and reviewing implementations.

DevFlow AI aims to reduce this manual effort through a coordinated multi-agent workflow while keeping developers involved in important decisions through human approval.

## Planned Features

- Repository analysis
- AI-powered implementation planning
- Automated code generation
- Test generation and execution
- Debugging assistance
- AI-powered code review
- Human-in-the-loop approval
- GitHub issue and pull request integration

## Technology Stack

- Python 3.13
- FastAPI
- LangChain
- LangGraph
- Ollama
- Llama 3.2 3B
- Pydantic
- Pytest
- Ruff

## AI Model Strategy

DevFlow AI currently uses Ollama with the Llama 3.2 3B model for local inference.

The initial implementation prioritizes open-source tools and local execution to avoid mandatory paid API usage.

## Project Setup

### Prerequisites

- Python 3.13
- Git
- Ollama
- Llama 3.2 3B model

### 1. Clone the repository

```bash
git clone https://github.com/Sandeepladekar6651/devflow-ai.git
cd devflow-ai
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements-dev.txt
```

### 5. Configure environment variables

Create a local `.env` file using `.env.example` as a reference.

Ensure Ollama is running and the configured model is available.

### 6. Run tests

```bash
python -m pytest -v
```

### 7. Run code quality checks

```bash
ruff check .
ruff format --check .
```

## Project Structure

```text
devflow-ai/
├── app/
│   ├── services/
│   │   └── llm_service.py
│   ├── config.py
│   └── main.py
├── tests/
├── docs/
├── prompts/
├── sandbox/
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```

The project structure will evolve as additional agents and services are implemented.

## Development Status

**Currently under development.**

The initial foundation includes:

- Centralized configuration management
- Ollama LLM integration
- LLM error handling
- Automated tests
- Ruff linting and formatting
- Dependency version management

Additional agents and workflows will be implemented incrementally.

## License

License to be decided.
