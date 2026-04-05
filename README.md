# LLM Response Studio

LLM Response Studio is a full-stack web app for testing how well large language models follow structured instructions in English and Chinese.

It combines:
- a React frontend for entering prompts and reviewing results
- a Flask backend for calling the model and evaluating responses
- a Supabase-backed data layer for sessions, messages, and error records
- rule-based checkers for validating instruction-following behavior

![Architecture Diagram](docs/media/architecture_diagram.png)

## Features

- Submit prompts and inspect the model response in a browser UI
- Evaluate responses against rule constraints including length, content keywords, tense, and voice/agreement
- Build prompts with a template generator and structured constraints
- View error analysis and summary metrics in the dashboard
- Test rule-following behavior in English and Chinese

## Tech Stack

- Frontend: React
- Backend: Flask
- Database and realtime sync: Supabase
- Model provider: Hugging Face Inference Providers
- State management: Zustand

## Quick Start

### Prerequisites

- Node.js and npm
- Python 3.9+

### Installation

From the project root:

```bash
npm install
cd backend
pip install -r requirements.txt
cd ..
touch .env
touch frontend/.env.local
```

Add your required local backend and frontend environment variables before running the app.

### Run locally

From the project root:

```bash
npm run dev
```

More setup detail is available in [SETUP.md](SETUP.md).

## How It Works

1. The frontend sends a prompt and optional structured constraints to the Flask API.
2. The backend calls the configured Hugging Face model.
3. The backend runs rule checkers against the model output.
4. The frontend stores sessions, chat history, and rule results in Supabase.
5. The UI displays the response, pass/fail results, and error analysis.

## API Endpoints

- `POST /api/test_prompt`: run a prompt and evaluate the response
- `GET /api/rule_constraints`: fetch available rule options for the template builder
- `POST /api/error_analysis`: aggregate error data for dashboard summaries

## Project Structure

```text
.
├── backend/     Flask API, LLM client, and rule checkers
├── frontend/    React application and Supabase integration
├── docs/        project documentation and supporting assets
├── SETUP.md     setup instructions
└── package.json root scripts for running the app
```

## Current Status

This repository includes an integrated frontend, backend, and database-backed session flow for interactive LLM response evaluation.

## License

No license file is included yet.
