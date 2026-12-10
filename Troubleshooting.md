### 1.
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

### 2.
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