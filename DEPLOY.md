# Deploying the web app to get a public link

The scanner engine and the web app are the same codebase. Once deployed, the
platform URL (for example `https://ai-visibility-audit.onrender.com`) is the link
you post or send on Reddit.

## Option A — Render (fastest, free tier, no credit card)

1. Push this folder to a GitHub repository (public or private).
2. Sign in at [render.com](https://render.com) with GitHub.
3. **New → Blueprint**, pick the repository. The included `render.yaml`
   configures the Docker service automatically.
4. Click **Apply**. After the first build, the public URL is live.
5. Set any LLM variables in the service's **Environment** page if you later
   enable LLM scoring: `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`.

Manual alternative: **New → Web Service → Docker**, with
`Dockerfile` path `./Dockerfile` and health check `/health`.

## Option B — Railway / Fly.io

- **Railway:** New project → Deploy from GitHub repo; it detects the Dockerfile.
  Expose port `8000` and generate a public domain in Settings.
- **Fly.io:** `fly launch --no-deploy` (accept the existing Dockerfile),
  then `fly deploy`.

## Local run without Docker

```bash
uv sync
uv run aidiscan web --host 0.0.0.0 --port 8000
```

## Things to know about the MVP

- **Leads storage:** emails are appended to `leads.csv` (override the location
  with `AIDISCAN_LEADS_FILE`). Free-tier containers have ephemeral disks, so
  download the file before each redeploy, or wire the `/api/lead` endpoint to
  Google Sheets / a database before paid traffic.
- **Cold starts:** the free tier sleeps after inactivity; the first request may
  take ~30–50 seconds. Fine for validation; upgrade if conversion data justifies it.
- **Scan timeouts:** each scan opens several external requests; the platform
  request timeout must stay above 60 seconds (Render/Railway defaults are fine).
- **Reddit etiquette:** lead with the benchmark data and genuine findings rather
  than a raw link; reply with the URL when sellers ask how to test their store.
