## Backend Service

FastAPI-based orchestration tier handling evidence ingestion, processing, reasoning, and reporting.

### Local Setup
1. `python -m venv .venv && .venv\\Scripts\\activate`
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`

### Case Management API

This repository supports explicit case creation and per-case uploads:

- Create a new case: `POST /cases` with optional `title` and `description` JSON body
- Upload a file to a case: `POST /cases/{case_id}/upload` (multipart/form-data `file=@...`)
- List cases: `GET /cases`
- Get case metadata: `GET /cases/{case_id}`
- Fetch per-case graph JSON: `GET /cases/{case_id}/graph`

You can also use existing endpoints:
- Upload single file (creates case automatically): `POST /evidence/upload`
- Upload folder (creates case automatically): `POST /evidence/upload_folder`
- Process the entire case: `POST /evidence/process_case` with `case_id` in JSON

### Folder Structure
```
backend/
  app/
    api/        # REST endpoints
    services/   # domain logic for each pipeline stage
    models/     # Pydantic schemas shared across routes
    config.py   # environment + path settings
```

### Notes
- Processing functions are scaffolds; replace stubs with actual model inference calls.
- All steps emit structured logs to ease debugging and audit trail construction.

