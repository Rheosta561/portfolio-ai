# Portfolio AI

FastAPI serves the portfolio chat. LangGraph routes a request to a career, engineering or document specialist. Each has a dedicated instruction and shares one ChatGroq streaming implementation. The supervisor runs locally. Pinecone embeds and retrieves text in one search request using its hosted llama-text-embed-v2 model. There are no browser, shell, or database-write tools exposed to the model.

## Configuration

Use Python 3.12 and uv. Configure GROQ_API_KEY and PINECONE_API_KEY in the backend .env. Use a separate development namespace when sharing an index. Never commit it or expose it through a public frontend variable. The development frontend defaults to http://127.0.0.1:8000. Set NEXT_PUBLIC_CHAT_API_URL before building for another host. ORIGINS must contain the exact frontend origins, including scheme and port, without trailing slashes.

Use a Groq account allowed to access the configured text and vision models. The defaults follow [Groq models](https://console.groq.com/docs/models) and [vision inputs](https://console.groq.com/docs/vision). Change GROQ_MODEL or GROQ_VISION_MODEL if necessary. No separate embedding token is needed. The portfolio-ai serverless document index uses the string field chunk_text with [Pinecone integrated embedding](https://docs.pinecone.io/models/llama-text-embed-v2), model llama-text-embed-v2, 1,024 dimensions and cosine similarity. Copy PINECONE_INDEX_HOST from your local .env to the deployment secret store. It targets the data plane directly. The API never computes embeddings locally. Pinecone receives source passages during seeding and query text including recent question context during search. Hosted embeddings can incur usage charges.
 
## Start and update

From this directory after configuration, run

    uv sync --frozen
    uv run python -m server.rag
    uv run uvicorn server.main:app --host 127.0.0.1 --port 8000

Start the Next.js frontend with npm run dev in portfolio-anubhav. See /docs for the API schema. GET /health checks startup and key presence only, without spending Groq tokens. POST /chat requires multipart/form-data with Content-Length. Example

    curl -N http://127.0.0.1:8000/chat -F 'question=How does offline attendance work?' -F project=4 -F 'history=[]'

Use repeated files fields for attachments. History is a JSON list of up to six question and answer pairs. The response is UTF-8 newline-delimited JSON. A sources event lists consulted sections in citation order. Delta events carry text. A done event finishes successfully. A blocked or error event terminates the stream. The client discards partial content on a block. Closing the connection cancels the stream. Retry is explicit to avoid duplicate requests.

## Retrieval

The seed function in server/rag.py reads exactly the three Markdown files named in DOCS. YAML front matter is excluded. Section-aware chunks use 135 words with 25 words of overlap, Pinecone-hosted embeddings and 1,024-dimensional cosine search. Top five hits above 0.20 are candidates. Source files are evidence only. IDs 1 and 2 share Preacher Clan with separate web and mobile cards. ID 4 restricts retrieval to AutoMark. ID 3 uses only the NofOne card because no article was supplied. server/projects.json mirrors the public frontend cards. Update it when links or stacks change.

The seed job computes stable IDs from the three sources and model, uploads missing text documents in batches of 32, then waits for the expected IDs to become visible. It never deletes records. Use one writer per dedicated namespace. Startup requires an exact match to the bundled corpus. Searches filter by corpus fingerprint and project metadata. The API uses the host directly and reuses its client.

## Guardrails and privacy

The canonical system prompt is in server/policy.py. NVIDIA NeMo Guardrails runs local regex input and output flows from server/rails.yml. Normalize Unicode, check questions, prior turns and extracted text, drop suspect retrieved sections and reject requests if all retrieved evidence was flagged. Rules target instruction overrides, hidden prompts, credential exposure, private contacts, proprietary details and explicit harmful requests. The model must decline unrelated tasks, avoid inference about sensitive traits, and say when facts are missing. Policy failures stop generation. Guardrails are heuristic. They cannot guarantee semantic moderation, detect every embedded image instruction or retract data already streamed. The server checks cumulative output before releasing complete word groups and again at completion. Do not put secrets in the index.

PDFs require selectable text and at most 30 pages. DOCX, TXT, Markdown, CSV and JSON share a 40,000-character budget. JPEG, PNG, GIF, WebP and AVIF are decoded, resized and re-encoded as JPEG, with one frame per image. Scanned PDFs require conversion to images. Three files maximum, 5 MiB each and 10 MiB total. Parsing uses short-lived subprocesses with CPU and timeout limits and an additional Linux memory cap. The provider receives the question, recent history, relevant excerpts and extracted text or processed images. Uploads are never indexed. Multipart data may spool temporarily to disk. Do not submit confidential material. Logs contain outcome and timing only at the application level.

## Latency and evaluation

Targets, not measurements, for warm local text requests of about 150 output tokens are p50 first visible text under 800 ms, p95 under 2 seconds, and p95 completion under 6 seconds. Aim for p95 retrieval plus policy overhead below 200 ms. Track uploads separately with a provisional 5-second p95 first-text target after upload. Log first_delta_ms and total_ms from request receipt. Compare with browser timestamps to detect proxy buffering. Measure cold starts separately. Run at least 100 representative requests per class before claiming a p95.

Run uv run pytest -q for isolated retrieval, project scope, streaming, file and policy checks using a fake model and in-memory Pinecone test double with real NeMo. The double uses deterministic word matching to check request shape and filtering. Only a live Pinecone test measures semantic relevance. Run uv run ruff check server tests for static checks. For live evaluation, verify Qualcomm, RepMate and AutoMark source relevance, web versus mobile distinctions, unknown claims, blocked requests and attachment privacy. Check streaming, abort, retry and speech on desktop and mobile. Never put real user uploads into test datasets.

## Deployment

Use the backend .env for Compose or inject settings through the host secret manager. Compose sets APP_ENV=production. For a standalone deployment set APP_ENV=production explicitly. Replace local ORIGINS with the public HTTPS frontend origin before deployment. Set GROQ_API_KEY, PINECONE_INDEX_HOST, PINECONE_API_KEY and ORIGINS. Place Pinecone near the API. The frontend must be deployed with NEXT_PUBLIC_CHAT_API_URL set to the public HTTPS backend origin, without /chat. Never expose provider keys to the browser.

    docker compose --profile indexing run --build --rm seed
    docker compose up --build -d api

For Compose, PINECONE_SEED_API_KEY optionally overrides the runtime key for the indexing job. Prefer a separate write-capable seed key and a document search/list key for the API where supported. On other hosts run python -m server.rag once as a release job with a write-capable PINECONE_API_KEY. Use the same image for the API with its runtime credentials. Docker does not download embedding weights. The backend requires outbound HTTPS access to Pinecone and Groq. PORT defaults to 8000. Compose binds to loopback behind a reverse proxy. For source updates, seed a new PINECONE_NAMESPACE such as portfolio-v2 with the new image, then deploy that image and namespace together. Keep the previous pair for rollback.

For a public deployment use HTTPS, disable proxy buffering for /chat, enforce an 11 MiB request limit, configure trusted client IP forwarding, and add edge rate limits and provider spend limits. Per-process limits and CORS do not authenticate users. Use a secret manager in production. The image excludes .env.

References include [LangGraph streaming](https://docs.langchain.com/oss/python/langgraph/streaming), [ChatGroq](https://docs.langchain.com/oss/python/integrations/chat/groq), [NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/), [Pinecone index hosts](https://docs.pinecone.io/guides/manage-data/target-an-index) and [uv Docker guidance](https://docs.astral.sh/uv/guides/integration/docker/).

GROQ_FALLBACK_MODEL selects an optional second Groq model for text requests when the primary returns HTTP 429 before any answer text. It defaults to openai/gpt-oss-20b. Set it to the primary model to disable fallback. Image requests and interrupted answers are never replayed.
