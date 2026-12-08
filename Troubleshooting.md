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