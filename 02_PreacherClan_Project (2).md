---
document_id: preacherclan-project
document_type: project_knowledge_base
subject: Preacher Clan
aliases: [PreacherClan, PreacherAI, Lagertha, RepMate, Repmate]
author_subject: Anubhav Mishra
as_of: 2026-12-24
language: en
primary_sources: [Resume_Anubhav_Mishra(2).pdf, "https://github.com/Rheosta561/PreacherClan"]
repository_snapshot: 1598a0a18faff0f56f5b50f30222c8653eb19351
verified_service_snapshots:
  PreacherAI: 365cf91823e48096cbdb4a030d021655113fd0b1
  Repmate-ByPreacherClan: 700a016483f90312cb07237bce9a9df7425f89e2
  Preacher_Clan_Application: f1f8bc7555f1ee095070c2b52522c9e22b867c0f
  Preacher_Clan_Waitlist: 9af155da5eb94e19aeb047ab7f01e2017a74e803
---

# Preacher Clan — Product, architecture and engineering knowledge base

## Project overview

Preacher Clan (also written PreacherClan) is a Viking-themed, community-driven fitness platform developed by Anubhav Mishra. It brings together gym-goers, workout partners, gym owners, trainers, gamified training experiences and AI-powered fitness assistance. Instead of being only an exercise tracker, the project integrates community engagement, matchmaking, workout planning, gym management workflows and intelligent recommendations.

The resume describes a cross-platform ecosystem with a dedicated React Native mobile application, gym matchmaking, real-time workout rooms and proximity-based gym check-ins. The central GitHub documentation describes a web-oriented React/Next.js experience supported by an Express/Node.js and MongoDB backend, with distinct repositories for the frontend and specialized AI services. Both mobile and web experiences belong to the ecosystem; React Native should not be mistaken for the Next.js implementation.

The project website is https://www.preacherclan.in/ . The repository documents a design objective of supporting more than 1,000 gyms across 28 states and thousands of users. This is intended architecture scale, not independently verified active gyms, customers or geographic reach.

Sources: supplied resume; central repository README, inspected December 24, 2026.

## Motivation and product problems

Preacher Clan addresses several related problems in fitness communities: difficulty finding compatible workout partners; lack of accountability and consistency; fragmented member engagement and gym-facing tools; and limited access to useful, contextual fitness assistance. By combining matchmaking, group engagement, attendance, leaderboards and AI integration, it aims to help users maintain training routines and enable gyms to improve member engagement.

The engineering objective is to offer these capabilities as independently evolving services connected through APIs and shared contracts, rather than coupling every feature to a single frontend or model.

## Repository inventory and ownership boundaries

The central repository's ecosystem table explicitly identifies four repositories:

| Repository | URL | Documented responsibility | Direct access status |
| --- | --- | --- | --- |
| PreacherClan core backend | https://github.com/Rheosta561/PreacherClan | Authentication, users, gyms, memberships, notifications, leaderboards, workout data and shared platform services | Public repository and documentation inspected |
| PreacherClan_V2 | https://github.com/Rheosta561/PreacherClan_V2 | Primary frontend and gym-facing workflows | GitHub returned 404 in an unauthenticated browser; roles and integration behavior derive from main README |
| PreacherAI | https://github.com/Rheosta561/PreacherAI | Lagertha streaming AI service, Pinecone RAG, Neo4j graph ingestion, OAuth MCP and guardrails | Public README, repository tree and selected source files inspected |
| Repmate-ByPreacherClan | https://github.com/Rheosta561/Repmate-ByPreacherClan | Independent FastAPI semantic gym-partner matcher and queue-based profile indexing | Public README, repository tree and selected source files inspected |

The V2 frontend remains unavailable to this unauthenticated GitHub session: both its linked .git URL and GitHub REST API return 404. Its internal source, dependencies, and current deployment cannot be independently verified. The PreacherAI and RepMate repositories are now public and were inspected directly. The four entries above reflect the central README ecosystem table.

Other related public repositories found on Anubhav's GitHub account (outside that table):

| Repository | URL | Evidence and role |
| --- | --- | --- |
| Preacher_Clan_Application | https://github.com/Rheosta561/Preacher_Clan_Application | Separate React Native/Expo mobile application; repository tree and package manifest verified |
| Preacher_Clan_Waitlist | https://github.com/Rheosta561/Preacher_Clan_Waitlist | React/TypeScript/Vite landing and waitlist project with branded workout-sharing UI components; tree and README verified |
| PreacherClan-Web | https://github.com/Rheosta561/PreacherClan-Web | GitHub metadata describes a backend/frontend repository; its default-branch tree and README were unavailable, so it is not assumed to be V2 |

The public mobile and waitlist repositories are separate projects and should not be conflated with PreacherClan_V2. GitHub repository visibility is not evidence of active production deployment.

The main repository was inspected on its master branch. The root contains Backend, Frontend/PreacherClan, .gitignore and README.md. The latest visible root documentation commit was 1598a0a18faff0f56f5b50f30222c8653eb19351.

Source: https://github.com/Rheosta561/PreacherClan#preacherclan-ecosystem

## Product capabilities and user experience

### Partner discovery and RepMate matchmaking

Preacher Clan includes swipe-oriented discovery of potential gym partners based on fitness goals, training preferences and availability. RepMate adds semantic similarity search and recommendation ranking, described in the backend integration documentation. Candidates can be filtered to avoid suggesting the current user, existing partners or users involved in pending match requests. This supports finding compatible partners rather than presenting an unfiltered directory.

### Workout rooms, communications and engagement

The resume identifies real-time workout rooms. The central backend documents messaging with Socket.IO and notification delivery for offline recipients. These capabilities support coordination and engagement between fitness users. The public mobile tree contains WorkoutJam, Chats, and Challenge components, but exact current V2 workout-room implementation and protocol are not verified.

### Gym check-ins and training streaks

Current resume and README descriptions specify proximity-based gym check-ins rather than QR-code check-ins. The intent is to recognize gym attendance in the vicinity of the gym and reward consistent training. Older project iterations may differ; the current documentation should take precedence. The exact positioning algorithm and proximity threshold are not specified.

### Gamification and leaderboards

Preacher Clan supports leaderboards, fitness challenges, workout jams and training streaks. The backend documents a global monthly score called preacherScore. Its leaderboard orders users by monthly points, with a stable ID tie-breaker. Completing training awards 10 points at most once per user per day; other activities can also contribute points.

The platform archives completed monthly score periods with month, year and streak, resets the current score and streak at month start, and exposes authenticated access to a user's own history. This separates current competition from historical progress.

### Gym and membership workflows

The platform supports gym ownership and trainer/member workflows, gym memberships, notifications, and member engagement. Its documentation mentions B2B loyalty, promotions, gamification, and integrated membership payments/subscriptions. The exact payment gateway, payment settlement architecture and deployment state are not established. Gym membership data can be made accessible to AI clients through the permitted user-context MCP tool.

### Authentication and notification capabilities

Google OAuth is documented as a supported sign-in option. Notifications can persist in the database, appear in real-time through Socket.IO, and be sent through Expo push or branded transactional email where configured. Users can receive unread counts, view stored notifications, mark them read, and receive workout summaries, announcements and messaging notifications.

Sources: resume; main repository README.

## Dedicated mobile application — verified public source structure

The public Preacher_Clan_Application repository contains the application in its PreacherClan/ subdirectory. The inspected package manifest lists React Native 0.81.5, Expo SDK 54, Expo Router 6, NativeWind 4, Axios, Socket.IO client, Google Sign-In, Expo Location, Expo Notifications, Secure Store, AsyncStorage and Firebase/Firestore dependencies.

The source tree shows authentication and protected route groups, swipe-oriented profile components (StackedSwipeCards, SwipableProfileCard), RepMateRequestCard, MatchListener, WorkoutJam, Challenges, gym components, workout splits, and chat components. Separate client contexts manage user state, sockets, chat, notifications, challenges and toast messages. Location-specific modules include LocationBootStrap, useLazyLocation, locationCache and distance utilities; notification-specific modules include usePushNotifications and registerPush. These filenames and dependencies substantiate mobile feature organization without establishing exact behavior, usage figures or deployment state.

A separate public waitlist repository uses React, TypeScript and Vite and includes a landing page, feature carousel, waitlist section, workout form, and EkRepAur preview/export/sharing components. It should be described as a related marketing and sharing experience, not the main Next.js frontend.

Sources: https://github.com/Rheosta561/Preacher_Clan_Application ; https://github.com/Rheosta561/Preacher_Clan_Waitlist

## Technology stack and responsibility

- Mobile interface: React Native; Expo push integration is documented for native clients.
- Web interface: React and Next.js; documented frontend notification context and MCP consent UI.
- Core backend: Node.js, Express.js, JavaScript; platform-level TypeScript is listed in the resume.
- AI services: Python 3.12+, FastAPI, LangChain, LangGraph, Groq-hosted chat inference, Pinecone, Neo4j graph ingestion, NVIDIA Nemotron Safety Guard through NeMo Guardrails, and Model Context Protocol (MCP).
- Core database: MongoDB, retaining authoritative platform records.
- Semantic retrieval: Pinecone vector search for AI retrieval and RepMate; MongoDB Atlas vector search is documented as a matcher fallback.
- Realtime communication: Socket.IO.
- Background processing: Google Cloud Tasks; configurable RepMate queue may use RabbitMQ or GCP.
- Cloud: containerized services orchestrated on Google Kubernetes Engine (GKE), according to the resume.
- LLM observability: Langfuse.
- Transactional email: Resend, as documented in the backend configuration.
- Other documented integration configuration: Google OAuth, Gemini API, Cloudinary.
- Security: signed access and refresh credentials, OAuth 2.1, PKCE, scope checks, consent, ownership enforcement and auditing through MCP.

Technologies in this list reflect the resume or central repository documentation. A configuration reference alone does not establish that every external service is actively enabled in production.

## System architecture and boundaries

The resume reports four containerized microservices orchestrated on GKE, with Google Cloud Tasks handling asynchronous notifications and background processing. The ecosystem comprises core backend, user-facing frontend, AI service and RepMate companion service. The exact mapping between the four documented repositories and four deployed GKE workloads is not established; the frontend may or may not be counted as a microservice.

A conceptual view of the declared architecture:

    React Native mobile app / Next.js web application
                         |
                   Core Express API
                         |
         MongoDB (authoritative platform data)
                         |
            +------------+------------+
            |                         |
     RepMate matcher              Notifications
    FastAPI + Pinecone         Socket.IO / push / email
            |                         |
     Queue-based indexing      Background scheduling
            |
     Semantic recommendation

    AI clients / Lagertha
            |
       OAuth MCP endpoint
            |
      Scoped platform tools
            |
        Core backend

    PreacherAI: LangGraph / RAG / Pinecone / Langfuse
    Groq inference / NeMo + NVIDIA guardrails / Neo4j graph ingestion
    (service README and selected source verified)

The diagram is an explanatory synthesis, not an independently verified network topology. It intentionally does not assign IPs, Kubernetes namespaces, replicas, ingress resources, or specific queue workers.

## Main backend structure and engineering organization

The accessible repository's Backend directory contains the following relevant folders: Connection, Controllers, Manipulations, Middleware, Models, Routes, Scripts, Services, Socket, Utils, assets, config, docs, mcp and tests.

Key visible files include app.js, socket.js, package.json, package-lock.json, .env.example, README.md, MCP_STRATEGY.md, seedSplits.js and migration/test scripts. The mcp folder contains tools.js. A RepMate indexing backfill script is referenced as Scripts/seedRepmateMatcher.js. The README also refers to Utils/emailService.js and Utils/matchService.js.

This layout indicates separate routing, controller, model, service, middleware, socket, configuration, MCP and testing concerns. The precise responsibilities of individual implementation modules beyond the documented examples have not been exhaustively audited.

Source: https://github.com/Rheosta561/PreacherClan/tree/master/Backend

## RepMate semantic recommendation architecture

### Online candidate retrieval

The frontend continues to use GET /repmate/:userId?page=&limit=. The Express API obtains the current user's profile and compiles exclusion IDs: the current user, accepted partners, and both sides of pending requests. It passes textual profile data and exclusions to a private FastAPI matcher endpoint, POST /internal/profiles/{user_id}/neighbors, authenticated using a service-level secret header.

The matcher uses Pinecone Integrated Inference to generate a query embedding and retrieve similar profiles with cosine search. It returns candidate IDs. Express resolves those IDs against MongoDB, checks exclusions again, applies interaction-based reranking and uses existing MongoDB Atlas vector, geospatial and non-geospatial fallbacks to fill candidate shortfalls. The public frontend response remains page, limit, count and profiles. Pagination remains owned by Express.

MongoDB is the authoritative profile data store. Pinecone stores vector identities and compact metadata; the matcher does not replace MongoDB as the user database. This separation also keeps Pinecone credentials and service authentication details outside the frontend.

### Asynchronous profile indexing

Profile create, update and delete flows publish ingestion requests to POST /internal/profiles/ingest. A configurable queue, using RabbitMQ or GCP, processes these events. Upserts generate and store one semantic passage/vector for each profile; delete operations remove the corresponding vector. Express sends text, not precomputed embeddings. If a profile update removes all searchable fields, a delete event is queued to avoid leaving an obsolete searchable vector.

Stable MongoDB user IDs allow repeated upserts to remain idempotent. Existing profiles can be backfilled using Scripts/seedRepmateMatcher.js, including a dry-run mode and configurable limit/concurrency.

### Reliability and fallback tradeoffs

The README describes profile indexing delivery as best-effort: an enqueue failure is logged but does not abort a profile database write, and there is no transactional outbox. Consequently, the vector index may temporarily diverge from MongoDB, requiring monitoring and an idempotent backfill if events are missed. A queue-acceptance response of HTTP 202 does not prove indexing completion. Existing candidate fallbacks remain important until the matcher index is populated and verified.

The documented default matcher timeout is 8 seconds. The fallback behavior and core-owned pagination preserve the user-facing API contract even if the semantic matcher is unavailable or returns too few candidates.

### Matcher implementation and index details (direct source review)

The independent RepMate repository contains app/main.py, app/query_vectors.py, app/schemas.py, app/settings.py, app/vector_store.py, app/queueing.py and app/work.py, plus Dockerfile, docker-compose.yml and pyproject.toml. The service documents the dedicated default index repmate-profile-vectors, namespace profiles-v1, hosted llama-text-embed-v2 embeddings, 768 dimensions and cosine similarity. Document/profile embeddings and query embeddings use the appropriate passage/query modes of the same hosted model. One semantic record per profile combines fitness goals, ambitions, training genre, preferences and related context; stable MongoDB user IDs are used as vector IDs. Returned candidates carry cosine similarity scores; the source text is intentionally not stored in metadata.

The service exposes public health monitoring at GET /health, protected ingestion at POST /internal/profiles/ingest, protected neighbor retrieval at POST /internal/profiles/{user_id}/neighbors, and protected Cloud Tasks delivery at POST /internal/tasks/ingest. All endpoints other than health require constant-time verification of the configured service credential. RabbitMQ mode uses durable queue delivery, acknowledges completed vector work, and requeues errors; the README recommends bounded retries/dead-lettering to avoid poison-message loops. GCP mode schedules HTTP tasks, with retry/backoff and dedicated OIDC identity recommended for deployment. Broker/task acceptance and vector completion are distinct events.

The README documents startup creation of a dedicated Pinecone index when enabled, local Docker Compose setup, an isolated vector-query utility, and operational monitoring of queue age, inference/index errors and fallback usage. These are implementation/configuration details, not measured latency or a production incident report.

Sources: https://github.com/Rheosta561/Repmate-ByPreacherClan ; https://github.com/Rheosta561/PreacherClan#repmate-matcher-integration

## PreacherAI and Lagertha — AI fitness assistance

The resume documents a guardrailed RAG-based fitness chatbot created by Anubhav, with ten-plus indexed documents and more than 1,000 embeddings. Direct inspection of the now-public PreacherAI repository confirms a separate FastAPI service implemented in Python, LangChain and LangGraph. Lagertha is its original Viking-inspired fitness guide, focused on exercise, training, workout planning and supported Preacher Clan tasks. The service does not implement text-to-speech.

### Agent architecture

The agent dynamically discovers platform tools through LangChain's MultiServerMCPClient over authenticated Streamable HTTP; it uses LangChain create_agent with ChatGroq and a LangGraph checkpointer. The documented default Groq model is llama-3.3-70b-versatile (configurable). In addition to backend MCP tools, the service adds training-manual semantic retrieval, fitness-focused web search and exercise demonstration video search. These agent-local capabilities are distinct from MCP-server tool registrations.

HumanInTheLoopMiddleware identifies mutations using tool annotations and a conservative write-name fallback. A proposed workout change pauses the agent graph until the same authenticated conversation receives explicit approval or rejection. A separately consented MCP write token must belong to the same user as the login token; neither an ordinary login nor a read-only MCP token grants workout-write permission.

### Pinecone RAG ingestion and retrieval

The chat knowledge pipeline supports multipart PDF uploads, public web article URLs and configured PDF paths via the dedicated /api/v1/rag/index endpoints. Documents are extracted and split into chunks, indexed in the Pinecone Documents API, and retrieved with source/page metadata. Stable source identities and content digests prevent duplicate indexing of unchanged sources; modified sources replace old chunks. The service does not automatically build the index at process startup, and the Docker image excludes document assets and prebuilt vectors.

The Pinecone index schema determines which of two hosted embedding pathways is used:

- For an integrated text-embedding field, the configured current model is llama-text-embed-v2 and Pinecone embeds indexed and query text.
- For a dense-vector field, hosted NVIDIA Nemotron 3.5 Embed 1B generates 2,048-dimensional embeddings; the intended metric is cosine. No embedding model is downloaded locally.

The documented defaults are index preacherclan-fitness-vectors, namespace fitness-knowledge, chunk size 900 characters, overlap 120 characters, batch size 32, and top-k retrieval 4. These are defaults, not immutable deployment settings. This fitness-document index is separate from the RepMate profile-vector index.

| RAG endpoint | Purpose |
| --- | --- |
| GET /api/v1/rag/index/status | Index/namespace readiness, configured embedding provider and vector count |
| POST /api/v1/rag/index/configured-pdfs | Index configured PDF paths |
| POST /api/v1/rag/index/pdf | Upload and index a PDF (documented limit 50 MB) |
| POST /api/v1/rag/index/web | Fetch and index a public article URL |

### Separate Neo4j knowledge graph

PreacherAI also has a legacy/separate graph ingestion pipeline behind /api/v1/ingest, /api/v1/ingest/batch and /api/v1/ingest/upload. Its stages are document loading and text extraction, cleaning, chunking, LLM-based entity/relationship extraction, validation/normalization, deduplication, graph persistence and ingestion reporting. Visible graph-domain models include exercise, muscle, equipment, training principle, workout, user and source document. The pipeline records outcomes and provenance, and includes ingestion and service tests. The Neo4j pipeline does not populate the chat Pinecone index. The current agent's documented chat retrieval is Pinecone-based; do not claim live graph-RAG lookup occurs in every chat turn.

### Guardrails and fitness-focused search

The inspected guardrail code/config and chat call sites show NeMo Guardrails with a hosted NVIDIA Nemotron Safety Guard model (llama-3.1-nemotron-safety-guard-8b-v3), input and output checks, and a default 4-second timeout that fails closed. The agent also enforces fitness scope in its instructions. The README contains an inconsistent later note stating the output classifier is disabled, but the inspected current code calls output screening for completed answers/approval text and the checked-in policy config defines both input and output rails. Deployment-specific behavior remains untested; do not treat the contradictory note as definitive runtime evidence.

Fitness web search uses DDGS with a limited source allowlist (including CDC, HHS, WHO, NIH/PubMed, ACE, ACSM, NHS and Mayo Clinic). Exercise video search normalizes valid YouTube results into watch URLs rather than fabricating links. Search failures can yield no tutorial URLs without blocking a separately approved update.

### Streaming, context compaction and LLM observability

POST /api/v1/chat uses Server-Sent Events. The documented event types include conversation, status, text_delta, context_compaction, context_compaction_delta, tool_start, ui_component, approval_required, done and error. Typed UI components represent profile cards, workout splits, proposed workout updates, training-manual citations and fitness web sources. This permits structured user interfaces to render tool data separately from conversational prose.

The LangGraph InMemorySaver checkpointer keys state by authenticated user and conversation. When estimated conversation tokens reach the configured fraction of the model context budget, older messages are summarized by Groq and replaced with the summary while recent turns are preserved. Documented defaults are 131,072 context tokens, an 80% compaction threshold, four recent turns and a 1,200-token summary limit. Token estimates approximate four characters per token, so the mechanism is a heuristic rather than an exact tokenizer count. In-memory checkpoints are process-local and do not establish durable conversation storage across restarts or replicas.

Langfuse supports request-level tracing and model observability; the README describes manually managed request spans. The chat service's normal login credential is validated through the core backend to obtain a read-only MCP credential. It additionally requires server-side chat authorization, and write actions require the separate user-consented token and human approval. Actual credentials are intentionally excluded.

### Implementation organization

The tree includes app/api/routes (chat, RAG, ingestion), app/core (configuration and Langfuse), app/services (fitness agent, chat, conversation, RAG, guardrails and search), app/ingestion (document loading, extraction, validation and graph persistence), app/db, app/models and app/repositories. Dockerfile, dependency manifests, a guardrail policy directory, and ingestion/integration tests are present. The repository was inspected statically; no networked services or production model evaluations were run.

Sources: https://github.com/Rheosta561/PreacherAI ; https://github.com/Rheosta561/PreacherAI/tree/master/app/services ; https://github.com/Rheosta561/PreacherAI/blob/master/app/services/chat_service.py ; https://github.com/Rheosta561/PreacherAI/blob/master/config/guardrails/config.yml

## OAuth-enabled Model Context Protocol architecture

MCP exposes structured platform capabilities to interoperable AI clients. Preacher Clan's documented backend exposes a stateless Streamable HTTP MCP endpoint at /mcp and authenticates clients using OAuth 2.1 authorization code with PKCE S256. It supports public OAuth clients with dynamic registration. Normal REST access tokens are separate from MCP bearer credentials; the regular login token is used in consent/session exchange, not directly as the MCP authorization token.

OAuth client and grant records are retained in MongoDB. Users can inspect the requesting client name, redirect host and requested permission scopes on the frontend consent page. Read permissions are the default, and workout modification permission must be explicitly approved. Tools derive identity from the authenticated grant, rather than trusting a caller-supplied user ID.

### Confirmed documentation of tools and scope

| Documented tool | Required scope | Capability |
| --- | --- | --- |
| get_user_context | mcp:read:user | Retrieve permitted profile, training and gym-membership context |
| get_current_workout_split | mcp:read:split | Retrieve the user's active training split |
| update_workout_split | mcp:write:split | Make an authorized modification to the caller's workout split |

The resume describes eight or more MCP tools and interoperability with twenty or more GenAI inference platforms and AI coding agents. The inspected core backend master-branch tools.js registerTools function registers exactly the three MCP tools above. The AI service also provides separate agent-local tools for manual search, fitness web search and YouTube demonstration search. The resume’s eight-plus MCP tool claim is not corroborated by the current inspected core source, and twenty-plus client integrations have not been tested. Do not count agent-local tools as MCP tools or invent an additional inventory.

### Consent, identity and session behavior

The standard OAuth endpoints are /register, /authorize, /token and /revoke. The authorization-server discovery endpoint is /.well-known/oauth-authorization-server, and the protected-resource metadata is exposed at /.well-known/oauth-protected-resource/mcp.

By default, MCP access credentials have a 10-minute lifetime. Refresh credentials rotate; reuse of a rotated credential revokes the grant, and grant revocation invalidates its tokens. REST and MCP signing secrets are independently configured. App consent and tool endpoints restrict origins; standard OAuth endpoints use the SDK cross-origin policy to support compatible web clients. A production reverse proxy must be appropriately trusted for HTTPS detection.

The internal authenticated POST /mcp/oauth/chat-token endpoint allows Lagertha to exchange a normal user's access token for a short-lived MCP token carrying only user and split read scopes. The service holds the token server-side. Such exchange does not authorize workout writes; write access continues to require standard user consent.

### Workout tool semantics

update_workout_split replaces the full exercise list for each explicitly provided day override. Each exercise requires a name, integer sets between 1 and 20, and integer reps between 1 and 100; optional fields may be omitted. An empty exercise list clears that day. If the current active split is a shared preset or belongs to another user, the tool creates a personal copy before applying the changes, leaving the source intact.

get_user_context normalizes newer and older membership schemas, including membership type, status, dates, gym identity and allowable membership history. This avoids interpreting a missing current membership as evidence that no prior membership existed.

Scope checks, ownership checks, audit records and per-user/per-client rate limiting are documented. The default rates are 120 read calls and 20 write calls per minute. Audit records include operation, client, scope, outcome and time, rather than storing raw prompts or tool payloads.

### MCP client interoperability

The repository explicitly documents OpenCode, Claude Code and Python/LangChain clients as examples. Each can use the OAuth-enabled MCP Streamable HTTP transport and permission model. Client integrations should use OAuth-issued MCP credentials, not a static REST JWT. The project's claimed broader compatibility of twenty-plus platforms is from the resume, not an independently tested list.

Source: https://github.com/Rheosta561/PreacherClan#mcp-server

## Notifications and realtime workflows

The core backend documents authenticated routes under /notifications. User-scoped operations require that the authenticated user match the requested user ID. Broadcast messages additionally require an administrator flag in MongoDB.

| Method and path | Documented role |
| --- | --- |
| GET /notifications/unread/:userId | Return unread notification count |
| GET /notifications/:userId?limit=50 | Return stored recent notifications, with limit bounded from 1 to 100 |
| POST /notifications/read/:userId | Mark the current user's notifications read |
| POST /notifications/:userId | Persist a notification and deliver through available channels |
| POST /notifications/send-multiple | Administrator broadcast |
| POST /notifications/push-token | Register an authenticated native client's Expo push token |

Next.js notification context retrieves persisted notifications and unread count, marks them read using the API, and listens to the notification Socket.IO event for real-time updates. The browser does not generate fake Expo device tokens; a native client registers a genuine push token.

Offline direct messages trigger persisted in-app notifications and attempts at socket and push delivery. Online direct messages use the message socket event. Gym announcements and weekly training summaries persist notices and independently attempt configured delivery channels. The monthly score reset sends branded email but is not documented as generating an in-app notification. A legacy match-notification helper is noted as not wired into a controller.

Delivery failures are isolated where possible, so failure in one channel does not stop another. The branded transactional email service uses Resend. The weekly job captures each user's training count, resets it, persists a notification and delivers the weekly summary. The default schedule is Monday at midnight in Asia/Kolkata, configurable via CRON_TIMEZONE. The documentation describes a stubbed dry-run test for this flow.

Source: central repository README, Notifications API and Weekly user updates sections.

## Session lifecycle, legal acceptance, and leaderboard APIs

- POST /auth/refresh validates a refresh credential and the corresponding user and issues a new access/refresh pair. The frontend refreshes near expiry or retries once after HTTP 401; transient connectivity failures do not automatically end the session.
- GET /legal/terms and GET /legal/privacy retrieve versioned backend-owned policy text; GET /legal/versions retrieves current versions. PATCH /user/:userId/legal-consent records acceptance by the authenticated account owner.
- GET /leaderboard?page=1&limit=20 retrieves a paginated leaderboard ordered by monthly preacherScore.
- GET /leaderboard/rank/:userId returns current score and rank.
- GET /leaderboard/history/:userId retrieves authenticated personal score history; an optional year filter narrows the results.

These contracts show separation of frontend presentation from backend-owned identity, policies, leaderboard calculations and persistence.

Source: central repository README.

## Cloud deployment and engineering outcomes

Anubhav's resume reports containerization and orchestration of four microservices on Google Kubernetes Engine, with Google Cloud Tasks for asynchronous notifications and background jobs. Containerization supports consistent service packaging; Kubernetes supports container workload orchestration; Cloud Tasks decouples scheduled/background work from synchronous user requests. RepMate's documented queue provider selection supports RabbitMQ or GCP. These statements do not establish regional clusters, node counts, autoscaling thresholds, measured uptime, cost or active traffic.

Documented numerical project claims from the resume:

- Four microservices orchestrated on GKE.
- Eight or more MCP tools.
- Twenty or more interoperable GenAI inference platforms and coding agents.
- Ten or more indexed fitness knowledge documents.
- More than 1,000 vector embeddings.
- Main repository design target: 1,000+ gyms across 28 states; not a realized deployment figure.

These metrics refer to different project dimensions and must not be combined as a single adoption or performance statistic. The central documentation and inspected tools.js confirm three registered MCP tools in the examined branch and several named clients; the eight-plus MCP claim and twenty-plus platform count remain resume-reported rather than corroborated. No benchmark for response latency, match quality, user adoption or RAG accuracy is supplied.

## Technical design decisions demonstrated

Preacher Clan demonstrates several engineering concepts: division of a system into independently evolving services, stable contracts between clients and APIs, asynchronous event processing, semantic ranking with structured filtering, separation of system-of-record and vector index, backend-owned policy acceptance, typed tool interfaces with scoped authorization, user-context normalization, copy-on-write ownership protection for shared workout plans, multi-channel notification reliability, and AI observability.

The system balances productivity with authorization: users can authorize external agents to read their fitness context, while writes require a separate consent scope. It balances recommendation quality and availability: semantic search augments a core API that retains fallback logic. It balances background work and responsiveness: asynchronous indexing and notification mechanisms reduce dependency on completing background tasks within synchronous requests.

## Retrieval-ready FAQ

**What is Preacher Clan?** A cross-platform, Viking-inspired fitness community ecosystem combining partner matchmaking, workouts, gamification, gym-facing features and AI assistance.

**Who built Preacher Clan?** Anubhav Mishra lists Preacher Clan as his academic project. The accessible core repository identifies the GitHub account Rheosta561 (Anubhav Mishra).

**What are the ecosystem repositories?** PreacherClan (core backend), PreacherClan_V2 (frontend), PreacherAI (AI assistance) and Repmate-ByPreacherClan (companion/matcher service).

**What is RepMate?** The documented partner recommendation integration uses a FastAPI matcher and Pinecone semantic search, with filtering, reranking, MongoDB hydration and fallback discovery in Express.

**What is Lagertha?** An original Viking-inspired fitness agent powered by Groq, LangChain/LangGraph, Pinecone RAG, NeMo/NVIDIA guardrails, fitness web/video search and OAuth-protected MCP. It streams SSE events, compacts older context, and uses human approval for authorized workout changes.

**How does the project use RAG?** PDFs and public article URLs are chunked, deduplicated by source/content digest and indexed in Pinecone through schema-selected hosted embeddings. The resume reports ten-plus knowledge documents and 1,000-plus embeddings. A separate Neo4j graph ingestion pipeline extracts and validates entities/relations; it is not the chat vector index.

**How does MCP protect users?** OAuth 2.1 with PKCE, explicit scopes, consent, identity bound to the OAuth grant, ownership checks, rotating refresh credentials, rate limits and audit records.

**Where is the project deployed?** The resume reports four containerized microservices orchestrated on GKE and Google Cloud Tasks for background tasks. Exact deployment configuration was not inspected.

**Does Preacher Clan already serve 1,000 gyms?** The README states a scale objective of 1,000+ gyms across 28 states, not a verified real-world customer count.

**What frontend technologies are used?** React Native for the dedicated mobile experience, React and Next.js for the documented web frontend.

**What makes it a notable engineering project?** It integrates community applications, real-time features, independently evolving services, scalable asynchronous processes, vector recommendations, guardrailed RAG and an OAuth-based AI tool interface.

## Sources, limits and update notes

1. Resume_Anubhav_Mishra(2).pdf, December 2026: project technology stack, deployment claims, MCP/RAG counts and mobile capabilities.
2. https://github.com/Rheosta561/PreacherClan — public main repository README, verified in browser on 2026-12-24; source of repository roles, product intent and documented contracts.
3. https://github.com/Rheosta561/PreacherClan/tree/master/Backend — visible backend tree.
4. https://github.com/Rheosta561/PreacherClan/blob/master/Backend/mcp/tools.js — visible MCP tool source file; not exhaustively audited.
5. https://github.com/Rheosta561/PreacherClan_V2 — still returns 404 to unauthenticated requests, so frontend V2 implementation is not verified.
6. https://github.com/Rheosta561/PreacherAI — directly inspected README, tree, guardrails configuration, agent/chat/RAG and graph-ingestion source on 2026-12-24.
7. https://github.com/Rheosta561/Repmate-ByPreacherClan — directly inspected README, tree and selected matcher implementation source on 2026-12-24.
8. https://github.com/Rheosta561/Preacher_Clan_Application — mobile tree and package manifest, verified snapshot.
9. https://github.com/Rheosta561/Preacher_Clan_Waitlist — waitlist repository tree and README.
10. https://github.com/Rheosta561/PreacherClan-Web — public account repository metadata only; no contents verified.
11. https://www.preacherclan.in/ — website link supplied in the resume and repository; live product behavior was not tested.

This document records project documentation and self-reported achievements, not a complete security review, implementation audit or independent verification of production behavior. No credentials, API keys, user profile data or proprietary service configuration are included.
