# AI Baby Cry Analyzer Backend

A production-ready FastAPI backend that accepts audio files of infant cries, uses multimodal AI (Google GenAI `gemini-2.5-flash`) to classify the reason, and saves the history for authenticated parents.

## Architecture Highlights
- **Framework:** FastAPI (async)
- **Database:** PostgreSQL with `asyncpg` + SQLAlchemy 2.0
- **Migrations:** Alembic (async support)
- **Timezone:** Models use Timezone-aware DateTimes. Docker container sets `TZ=Asia/Dhaka`.
- **Security:** OAuth2 Password Bearer with JWT and BCrypt hashing.
- **AI Integration:** Google GenAI SDK (`google-genai`).

## Setup & Running Instructions

### 1. Environment Variables
Copy the `.env.example` file to `.env`:
```bash
cp .env.example .env
```
Ensure you edit the `.env` file to insert a secure `SECRET_KEY` and your actual Google `GEMINI_API_KEY`. The database URL is preconfigured for the Docker setup.

### 2. Spin up the Containers
Make sure Docker Desktop (or your Docker daemon) is running, then execute:
```bash
docker-compose up --build -d
```
This builds your FastAPI API and starts the PostgreSQL database in the background. It also provisions an underlying persistent volume for your DB.

### 3. Run Alembic Migrations
Since we wait until the DB is ready, once the containers are running, you need to create the database schema:

```bash
docker-compose exec api alembic revision --autogenerate -m "Initial migration"
docker-compose exec api alembic upgrade head
```

## API Testing Guide (cURL Commands)

This sequence walks you through the complete flow: registering a user, logging in, analyzing an audio file, and checking history.

### Step 1: Register an Account
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
     -H "Content-Type: application/json" \
     -d '{"email":"parent@example.com", "password":"securepassword123"}'
```

### Step 2: Login to Receive JWT
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=parent@example.com&password=securepassword123"
```
*Note: Copy the `access_token` returned from this response to use in the subsequent requests. We will refer to it as `$TOKEN`.*

### Step 3: Analyze Baby Cry Audio
*(Replace `/path/to/cry_sample.m4a` with a legitimate audio file on your local machine)*

```bash
curl -X POST "http://localhost:8000/api/v1/analyzer/analyze" \
     -H "Authorization: Bearer $TOKEN" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@/path/to/cry_sample.m4a;type=audio/m4a"
```
*The file will be securely uploaded to Google Servers, analyzed by `gemini-2.5-flash`, the result stored in your DB, and the file instantly deleted from Google's servers.*

### Step 4: Retrieve Analysis History
```bash
curl -X GET "http://localhost:8000/api/v1/analyzer/history" \
     -H "Authorization: Bearer $TOKEN" \
     -H "accept: application/json"
```
*This retrieves your crying logs in descending chronological order inside the `Asia/Dhaka` timezone context.*
