# Camp Impact Application

This application manages city queues and organization outreach, facilitating the qualification and tracking of leads. It consists of a FastAPI backend for data management and a Next.js frontend for the user interface.

## Setup & Installation

### 1. Environment Variables
- **Root**: Copy `.env.example` to `.env`. Fill in `SUPABASE_URL`, `SUPABASE_KEY`, and `DATABASE_URL`.
- **Frontend**: Create `frontend/.env.local` and add `NEXT_PUBLIC_BASE_API_URL=http://localhost:8000`.

### 2. Backend Setup
```bash
# Install dependencies
pip install -r backend/requirements.txt

# Initialize Database (Run from project root)
python -m backend.cli create_tables
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

## Running the Application

### Backend (Port 8000)
Run from project root:
```bash
uvicorn backend.main:app --reload
```
API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Frontend (Port 3000)
Run from `frontend` directory:
```bash
npm run dev
```
App: [http://localhost:3000](http://localhost:3000)
