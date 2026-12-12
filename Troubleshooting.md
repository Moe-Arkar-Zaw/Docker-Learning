## 1.
Environment: Windows, Docker Desktop (WSL 2), PowerShell, 2026-11-29
Problem: docker pull failed; CLI could not connect to Docker engine.
Error message: open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
Cause: Docker Desktop engine was not running.
Solution: 
1) Start Docker Desktop 
2) Wait for "Engine running" 
3) Re-run docker pull
Workaround: Run "wsl --update" and restart PC; check virtualization is enabled; restart Docker Desktop.
Verification: "docker version" shows Client and Server; pull completes.
Notes: Enable "Start Docker Desktop when you sign in" to prevent this.

## 2.
Environment: Windows, Docker Desktop (WSL 2), PowerShell, Docker Compose, 2026-12-10
Problem: docker compose up --build failed; Compose rejected compose.yaml during validation.
Error message: services.redis.volumes must be a array
Cause: Missing space after "-" in YAML list items ("-redis-data:/data", "-"${API_PORT:-8000}:8000""), so YAML read them as plain text instead of lists.
Solution: 
1) Add a space after each dash: "- redis-data:/data" and "- "${API_PORT:-8000}:8000""
2) Run "docker compose config" to validate the file
3) Re-run "docker compose up --build"
Workaround: Use an editor with YAML support (e.g. the VS Code YAML / Docker extensions) to highlight syntax errors before running.
Verification: "docker compose config" prints the full config without errors; containers start.
Notes: YAML list items must be "- item" (dash + space). Compose reports only the first error, so the ports line failed next after the volumes fix. Always run "docker compose config" after editing.

## 3.
Environment: Windows, Docker Desktop (WSL 2), PowerShell, Docker Compose, 6-telecom-rag, 2026-12-12
Problem: docker compose up failed to start rag-app; the host port could not be published.
Error message: Error response from daemon: ports are not available: exposing port TCP 127.0.0.1:3001 -> 127.0.0.1:0: listen tcp4 127.0.0.1:3001: bind: An attempt was made to access a socket in a way forbidden by its access permissions.
Cause: Port 3001 was inside a Windows reserved (excluded) port range (2945-3044). Hyper-V / WSL 2 / WinNAT reserves these blocks, often different ones after each reboot. No other program was using the port; Windows simply forbids binding to it.
Solution: 
1) Check reserved ranges: "netsh interface ipv4 show excludedportrange protocol=tcp"
2) Pick a host port outside those ranges and change the mapping in compose.yaml: "127.0.0.1:3001:8501" -> "127.0.0.1:8501:8501"
3) Re-run "docker compose up --build"
Workaround: Keep port 3001 by restarting WinNAT in an admin terminal: "net stop winnat" then "net start winnat" (briefly drops Docker/WSL networking; the port may be reserved again after a reboot).
Verification: "docker compose ps" shows "127.0.0.1:8501->8501/tcp" for rag-app; http://127.0.0.1:8501 opens.
Notes: "forbidden by its access permissions" on Windows usually means a reserved port, not a port already in use. To check whether a port is actually in use: "Get-NetTCPConnection -LocalPort <port>". Only the host side (left number) needs to change; the container port stays 8501.

## 4.
Environment: Windows, Docker Desktop (WSL 2), PowerShell, Docker Compose, 6-telecom-rag, 2026-12-12
Problem: Embeddings service logged many HTTP 429 errors at startup, and the browser showed "can't reach the page" on localhost:8501.
Error message: HTTP Error 429 thrown while requesting GET https://huggingface.co/api/models/sentence-transformers/all-MiniLM-L6-v2/tree/main ... Retrying in 8s [Retry 5/5].
Cause: 
1) 429 = "Too Many Requests". Hugging Face rate-limits requests that don't use a token. The service still started ("Application startup complete") using the model it already had, so the error was not fatal.
2) The retries delayed startup by about a minute, so the page was opened before the app was ready. "localhost" can also resolve to IPv6 (::1) while the port only listens on 127.0.0.1.
Solution: 
1) Check that all containers are Up: "docker compose ps -a"
2) Check the app logs: "docker compose logs rag-app --tail 50" (look for "You can now view your Streamlit app")
3) Open http://127.0.0.1:8501 (type http:// explicitly) and refresh once startup has finished
Workaround: Remove the 429 warnings by creating a free token at huggingface.co and passing it to the embeddings service (e.g. "HF_TOKEN=..." in a .env file referenced by env_file). Don't commit the token.
Verification: "Invoke-WebRequest http://127.0.0.1:8501/_stcore/health" returns "ok"; the Streamlit page loads in the browser.
Notes: A warning in the logs isn't always the reason something failed. Check "docker compose ps" and each service's logs before changing anything. Treat 429 as fatal only if the service never reaches "startup complete".

## 5.
Environment: Windows, Docker Desktop (WSL 2), PowerShell, Docker Compose, 6-telecom-rag, 2026-12-12
Problem: rag-app crashed with a Python traceback when calling the embeddings service.
Error message: httpx.ConnectError: [Errno 111] Connection refused
Cause: 
1) The embeddings service loads the model BEFORE uvicorn starts listening on port 8001. While loading, it spent about a minute retrying Hugging Face (HTTP 429, see #4), so nothing was listening on port 8001 yet.
2) "depends_on: - embeddings" only waits for the container to START, not for the app inside it to be READY. rag-app (or "docker compose run ... ingest") called http://embeddings:8001 too early and the connection was refused.
Solution: 
1) Skip the Hugging Face calls. The Dockerfile already downloads the model into the image, so add to the embeddings service:
   environment:
     HF_HUB_OFFLINE: "1"
2) Add a healthcheck to embeddings (python-slim has no curl, so use Python):
   healthcheck:
     test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8001/health')"]
     interval: 5s
     timeout: 5s
     retries: 30
     start_period: 10s
3) Make rag-app wait for it:
   depends_on:
     embeddings:
       condition: service_healthy
     chroma:
       condition: service_started
4) Validate and restart: "docker compose config --quiet" then "docker compose up -d --build"
Workaround: Wait until the embeddings logs show "Uvicorn running on http://0.0.0.0:8001" before using the app or running the ingest commands.
Verification: 
- "docker compose up" shows "embeddings Waiting -> Healthy -> rag-app Starting"
- "docker compose ps" shows embeddings as "(healthy)"
- From inside rag-app: docker compose exec rag-app python -c "import httpx; print(httpx.post('http://embeddings:8001/embed', json={'texts':['test']}).status_code)" prints 200
Notes: "Connection refused" = the host was reachable but nothing was listening on that port yet (or the service had crashed). "Container started" doesn't mean "app ready", so use healthcheck + condition: service_healthy for services that depend on each other. With HF_HUB_OFFLINE=1 the log line "Could not reach the Hub ... offline mode is enabled" is expected. If you change EMBED_MODEL, download the new model in the Dockerfile too (or remove HF_HUB_OFFLINE), otherwise loading will fail.