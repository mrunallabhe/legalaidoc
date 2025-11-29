# Case Management API

This file documents the new Case Management endpoints and how to use them.

1. Create a Case (optional - single file upload auto-creates a case)

```
POST /cases
Content-Type: application/json

{
  "title": "Case 2025-11-29: Shop Altercation",
  "description": "Multiple artifacts: witness statement, CCTV footage, medical report"
}
```

Response: { "case_id": "<hex>" ... }

2. Upload a file to an existing case

```
POST /cases/{case_id}/upload
Form: multipart/form-data
file=@/path/to/evidence.pdf
```

3. Process a case (process all files under case raw_files)

```
POST /evidence/process_case
Content-Type: application/json

{
  "case_id": "<case_id_value>"
}
```

4. Retrieve a case report and preview

```
GET /reports/{case_id}
```

5. Retrieve a per-case graph (JSON)

```
GET /cases/{case_id}/graph
```

6. Retrieve global graph across all cases

```
GET /reports/graph
```

Notes:
- Case metadata is stored under `storage/case_data/{case_id}/case_meta.json` and includes `graph_path` after a case has been processed.
- Per-case graphs are persisted under `storage/case_data/{case_id}/graphs/graph.json`.
- Graphs are built from entities extracted in documents (persons, locations) and include edges that reference other cases when cross-case evidence exists.
