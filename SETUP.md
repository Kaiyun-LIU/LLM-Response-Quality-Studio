# Setup

This project has:
- a Flask backend in `backend/`
- a React frontend in `frontend/`
- a database-backed session layer

## Prerequisites
- Node.js and npm
- Python 3.9+

## 1) Install dependencies
From the project root:

```bash
npm install
cd backend
pip install -r requirements.txt
cd ..
```

## 2) Create your environment file
From the project root:

```bash
touch .env
touch frontend/.env.local
```

Add your required local backend and frontend environment variables to those files before starting the app.

## 3) Start the app
From the project root:

```bash
npm run dev
```
