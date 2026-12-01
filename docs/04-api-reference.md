# RepoLens API Reference

All endpoints are prefixed with `/api/v1`. 
Authentication uses Bearer tokens (JWT). Include the header `Authorization: Bearer <token>` for protected routes.

## Authentication

### POST `/auth/register`
Creates a new user.
- **Body**: `{"email": "user@example.com", "password": "password123"}`
- **Response (201)**: `{"id": 1, "email": "user@example.com", "is_active": true, "created_at": "..."}`

### POST `/auth/login`
Authenticates a user and returns a JWT.
- **Body**: `{"email": "user@example.com", "password": "password123"}`
- **Response (200)**: `{"access_token": "eyJ...", "token_type": "bearer"}`
- **Rate Limit**: 5 requests per minute per IP.

## Repositories (Protected)

### POST `/repositories/`
Registers a new repository and queues a background analysis job.
- **Body**: `{"name": "my-repo", "url": "https://github.com/...", "default_branch": "main"}`
- **Response (201)**: Repository details.

### GET `/repositories/`
Lists all repositories owned by the current user.

## Jobs (Protected)

### GET `/jobs/{job_id}`
Checks the status of a background analysis job.
- **Response (200)**: `{"id": 1, "status": "completed", "error_message": null, ...}`

## Findings (Protected)

### GET `/findings/repository/{repo_id}`
Fetches all code quality findings for a specific repository.
- **Response (200)**: A list of finding objects (rule, severity, file_path, line_number, message).

## System

### GET `/health`
Liveness probe.
- **Response (200)**: `{"status": "ok", "service": "RepoLens", "version": "0.1.0"}`
