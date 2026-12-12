# Docker Learning 🐳

My Docker learning journey, from "what is a container?" to a multi-container RAG chatbot running with Docker Compose. The repo holds study notes, hands-on tutorial projects, screenshots of my practice, and a log of every error I hit and how I fixed it.

**Started:** 2026-11-29 · **Environment:** Windows 11, Docker Desktop (WSL 2), PowerShell

---

## Repository Map

```
docker learning/
├── README.md                  # ← you are here: overview of everything
├── learning-note.md           # Study notes (Docker guide + YouTube lessons)
├── Troubleshooting.md         # Error log: problem → cause → solution → verification
├── Docker_Complete_Guide.pdf  # Reference guide used for study
├── screenshots/               # Proof of practice (terminal + app screenshots)
└── docker-tutorial-main/      # Hands-on projects, step 0 → 6
    ├── README.md              # Tutorial overview and run commands
    ├── 0-hello-api/
    ├── 1-hello-api-docker/
    ├── 2-layer-caching/
    ├── 3-volume/
    ├── 4-multi-stage-builds/
    ├── 5-docker-compose/
    └── 6-telecom-rag/         # Capstone project (has its own README)
```

---

## Learning Path

| # | Topic | Where |
|---|---|---|
| 1 | venv vs VM vs container, installing Docker, first commands | `learning-note.md` |
| 2 | Images, tags vs digests, container lifecycle, `docker run` | `learning-note.md` |
| 3 | Dockerfile instructions, efficient `RUN`, Docker Compose, service keys, `.env`, `depends_on` | `learning-note.md` |
| 4 | Build and run real projects, one concept at a time | `docker-tutorial-main/` 0 → 6 |
| 5 | Debug real errors and write them up | `Troubleshooting.md` |

---

## Hands-on Projects (`docker-tutorial-main/`)

Each folder adds one Docker concept on top of the one before.

| Step | Folder | Concept | What I learned |
|---|---|---|---|
| 0 | [`0-hello-api`](docker-tutorial-main/0-hello-api) | Baseline | FastAPI app running locally, no Docker |
| 1 | [`1-hello-api-docker`](docker-tutorial-main/1-hello-api-docker) | Dockerfile basics | `FROM`, `WORKDIR`, `COPY`, `RUN`, `CMD`; build and run my first image |
| 2 | [`2-layer-caching`](docker-tutorial-main/2-layer-caching) | Layer caching | Copy dependency files before the code so rebuilds stay fast |
| 3 | [`3-volume`](docker-tutorial-main/3-volume) | Volumes | Keep data outside the container so it survives restarts |
| 4 | [`4-multi-stage-builds`](docker-tutorial-main/4-multi-stage-builds) | Multi-stage builds | Run tests in a builder stage and ship a small runtime image |
| 5 | [`5-docker-compose`](docker-tutorial-main/5-docker-compose) | Docker Compose | FastAPI + Redis with networks, volumes, `depends_on`, variables |
| 6 | [`6-telecom-rag`](docker-tutorial-main/6-telecom-rag) | Capstone | Streamlit + embedding service + ChromaDB + Groq LLM, healthchecks, optional GPU |

Run instructions: [`docker-tutorial-main/README.md`](docker-tutorial-main/README.md)

### Capstone: Telecom RAG Chatbot

A customer-care chatbot made of 3 containers:

```
 Browser ──▶ rag-app (Streamlit :8501)
                ├──▶ embeddings (FastAPI :8001)  → turns text into vectors
                ├──▶ chroma     (:8000)          → vector search: faq · tickets · guides
                └──▶ Groq API                    → LLM writes the answer
```

```powershell
cd docker-tutorial-main/6-telecom-rag
Copy-Item rag-app/.env.example rag-app/.env      # add GROQ_API_KEY
docker compose up --build
docker compose run --rm rag-app python -m src.ingest.faq
docker compose run --rm rag-app python -m src.ingest.tickets
docker compose run --rm rag-app python -m src.ingest.pdf
# open http://127.0.0.1:8501
```

Full details: [`6-telecom-rag/README.md`](docker-tutorial-main/6-telecom-rag/README.md)

---

## Troubleshooting Log

Every real error I hit, written up in [`Troubleshooting.md`](Troubleshooting.md) in the format **Environment → Problem → Error → Cause → Solution → Workaround → Verification → Notes**.

| # | Date | Error | Cause | Lesson |
|---|---|---|---|---|
| 1 | 2026-11-29 | `open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified` | Docker Desktop engine not running | Run `docker version` first; the CLI needs the engine (server) running |
| 2 | 2026-12-10 | `services.redis.volumes must be a array` | Missing space after `-` in YAML lists | Lists need `- item`; run `docker compose config` after editing |
| 3 | 2026-12-12 | `ports are not available ... forbidden by its access permissions` | Port 3001 in a Windows reserved range | Check `netsh interface ipv4 show excludedportrange protocol=tcp` |
| 4 | 2026-12-12 | `HTTP Error 429` from Hugging Face / page not loading | Hugging Face rate limit delayed startup | A warning isn't always the cause; check `docker compose ps` + logs |
| 5 | 2026-12-12 | `httpx.ConnectError: [Errno 111] Connection refused` | App called a service before it was ready | "Started" ≠ "ready": use `healthcheck` + `condition: service_healthy` |

---

## Screenshots

| File | What it shows |
|---|---|
| [`venv vs container vs vm.png`](screenshots/venv%20vs%20container%20vs%20vm.png) | Comparing virtual env vs container vs virtual machine |
| [`1.png`](screenshots/1.png) – [`5.png`](screenshots/5.png) | Practice: running containers (`docker run -d`, `docker ps`, …) |
| [`6.png`](screenshots/6.png) | Capstone working: Telecom Support chatbot UI in the browser |

---

## Docker Cheat Sheet

### Images
```powershell
docker pull python:3.11-slim          # Download an image
docker images                         # List local images
docker build -t myapp:v1 .            # Build from Dockerfile in current folder
docker rmi myapp:v1                   # Remove an image
docker image prune                    # Remove dangling images
```

### Containers
```powershell
docker run -d -p 8000:8000 --name api myapp:v1   # Run in background, map port
docker run -it python:3.13-slim                  # Interactive shell
docker run -v mydata:/data myapp:v1              # Mount a named volume
docker ps                                        # Running containers
docker ps -a                                     # All containers (incl. exited)
docker logs -f api                               # Follow logs
docker exec -it api sh                           # Shell into a running container
docker stop api; docker rm api                   # Stop and remove
```

### Compose
```powershell
docker compose up --build             # Build and start all services
docker compose up -d                  # Start in background
docker compose ps -a                  # Service status (look for "healthy")
docker compose logs -f <service>      # Follow one service's logs
docker compose config --quiet         # Validate compose.yaml
docker compose run --rm <svc> <cmd>   # One-off command in a new container
docker compose exec <svc> <cmd>       # Command in a running container
docker compose down                   # Stop, keep volumes
docker compose down -v                # Stop and DELETE volumes
```

### Debugging checklist
1. `docker version`: is the engine running?
2. `docker compose config`: is the YAML valid?
3. `docker compose ps -a`: which container is down, and what's its exit code?
4. `docker compose logs <service>`: read the **first** real error, not the last line
5. `docker compose exec <svc> ...`: test connections from inside the network
6. On Windows, port errors: check reserved ranges with `netsh` and port usage with `Get-NetTCPConnection`

---

## Key Takeaways

- **Container vs VM:** containers share the host kernel, so they're lighter and faster than VMs.
- **Layer order matters:** put things that rarely change (base image, dependencies) first and code last.
- **Containers are disposable:** keep data in volumes, not inside the container.
- **Small images:** use slim bases, `.dockerignore` and multi-stage builds.
- **Compose networking:** services reach each other by name (`http://embeddings:8001`), not `localhost`.
- **Started ≠ ready:** use healthchecks for services that depend on each other.
- **Secrets stay out:** use `.env` + `env_file`, gitignore `.env`, commit only `.env.example`.
- **Write errors down:** a troubleshooting log turns every bug into a lesson.

---

## Next Steps

- [ ] Push images to a registry (Docker Hub / GHCR)
- [ ] Run as a non-root `USER` in Dockerfiles
- [ ] Add `restart:` policies and resource limits everywhere
- [ ] CI pipeline: build and test images with GitHub Actions
- [ ] Learn Kubernetes basics (Pods, Deployments, Services)
