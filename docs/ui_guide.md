# Web UI guide (owner-facing)

The product ships a single-file web UI (`src/learning_core/api/index.html`) served by the
FastAPI app at `/`. It is vanilla JS + inline CSS with no external CDNs or fonts — fully
offline.

## Launch

```bash
LEARNING_CORE_CONFIG=path/to/config.yaml \
  .venv/bin/uvicorn learning_core.api.app:create_app --factory --app-dir src --port 8742
```

Then open <http://localhost:8742>.

`create_app` via `--factory` starts the background job worker automatically, so Teach
(ingest) and Train jobs actually run.

## What's in the UI

| Tab | What the owner does | API it calls |
|---|---|---|
| Chat | Ask questions; see citations, a "backed by your documents" badge, the answer route (Calculated / Answered / Fallback), and approve the assistant's "let me study this" requests | `POST /packs/{id}/ask`, `POST /packs/{id}/request_learning` |
| Teach | Paste or drag-drop `.txt`/`.md` material; job status is polled live | `POST /packs/{id}/ingest`, `GET /jobs/{id}` |
| Correct | Fix a wrong answer (takes effect immediately) and re-ask in one click | `POST /packs/{id}/correct` |
| Train | Trigger gated training (kept only if it measurably improves, else rolled back) and run the self-test suite | `POST /packs/{id}/learn`, `GET /packs/{id}/selftest`, `GET /jobs/{id}` |
| Progress | Whole-system vs weights-only meters plus a per-training-round line chart | `GET /packs/{id}/score`, `GET /packs/{id}/history` |

The header shows `GET /health` (model + runtime). Workspaces are Domain Packs
(`POST /packs`); since the API has no pack-list endpoint yet, the workspace list is kept
in the browser's localStorage (see the TODO in `index.html`).
