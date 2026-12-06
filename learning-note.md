### Docker Guide

1. 
-venv vs vm vs docker
-installation docker
-docker commands 
(docker images, docker run ..., docker run -it python:3.13-slim)

2.
-working with images
-finding and pulling images
-tags vs digests (mutable vs immutable)
-working with containers
-docker run
-container lifecycle (created -> running -> paused -> exited -> removed)
-work with container

3.
-docker file (FROM, WORKDIR, COPY, ADD, RUN, CMD, ENTRYPOINT, ENV, ARG, EXPOSE, VOLUME, USER, LABEL, HEALTHCHECK, SHELL, STOPSIGNAL, ONBUILD)
-writing efficient RUN instructions 
-docker compose
-essential compose commands
-commonly used service keys (image, build, command/entrypoint, ports, expose, environment/env_file, volumnes, networks, depends_on, restart, container health test, deploy.resources, profiles, secrets/configs, user, working_dir, read_only, cap_drop)
-variables and .env files
-depends _on and startup order
----------------------------------

### Youtube

1.
-docker ps -a (show all created containers)
-docker ps (only show running containers)
-client-server architecture 
-docker image (1.slim OS, 2.Runtime, 3.3rd-party apps, 4.App files, 5.Env & config)
-pratical of my first docker container 

2.
-docker Layers
-Layers caching
-volumne