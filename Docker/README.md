# 🐳 Docker — Complete Guide

Docker is an open-source platform for developing, shipping, and running applications inside lightweight, portable **containers**. It packages an application together with all its dependencies, libraries, and configuration files so it runs consistently across development, testing, and production environments.

## 📑 Table of Contents

* [Key Features](#-key-features)

* [Docker Architecture](#-docker-architecture)

* [Containers vs. Virtual Machines](#-containers-vs-virtual-machines)

* [Core Concepts](#-core-concepts)

* [Docker Lifecycle](#-docker-lifecycle)

* [Writing a Dockerfile (Multi-Stage Builds)](#-writing-a-dockerfile)

* [Multi-Container Apps with Docker Compose](#-multi-container-apps-with-docker-compose)

* [Storage & Volumes](#-storage--volumes)

* [Networking](#-networking)

* [Essential CLI Cheat Sheet](#-essential-cli-cheat-sheet)

* [Best Practices](#-best-practices)

---

## ✨ Key Features

* **Portability ("Build Once, Run Anywhere"):** Containers bundle code, runtime, system tools, and libraries, eliminating *"it works on my machine"* issues.

* **Lightweight & Fast:** Shares the host OS kernel instead of booting a full guest operating system—containers start in milliseconds to seconds.

* **Isolation:** Processes, filesystems, and networks are isolated per container using Linux namespaces and cgroups.

* **Layered Images & Caching:** Images are built in read-only layers; unchanged layers are cached to speed up rebuilds and save disk space.

* **Version Control for Environments:** Tag, push, pull, and roll back container images using registries like Docker Hub or GitHub Container Registry (GHCR).

* **Scalability & Orchestration:** Works seamlessly with Docker Compose for local multi-container setups and Kubernetes/Docker Swarm for production scaling.

* **Declarative Configuration:** Define entire environments as code via `Dockerfile` and `compose.yaml`.

---

## 🏗️ Docker Architecture

![Docker Architecture](images/docker-architecture.png)

Docker uses a **client-server architecture**:

```mermaid
flowchart LR
    subgraph Client["Docker Client"]
        CLI["docker build / pull / run"]
    end

    subgraph Host["Docker Host"]
        Daemon["Docker Daemon (dockerd)"]
        Images["Images"]
        Containers["Containers"]
        Volumes["Volumes & Networks"]
    end

    subgraph Registry["Docker Registry"]
        Hub["Docker Hub / GHCR / Private Registry"]
    end

    CLI -- "REST API" --> Daemon
    Daemon --> Images
    Daemon --> Containers
    Daemon --> Volumes
    Daemon <-- "pull / push" --> Hub
```

| Component | Role |
| :--- | :--- |
| **Docker Client (`docker`)** | The CLI users interact with to send commands via REST API. |
| **Docker Daemon (`dockerd`)** | Background service that builds, runs, and manages images, containers, networks, and volumes. |
| **Docker Host** | The machine (physical or virtual) running the Docker Daemon. |
| **Docker Registry** | Stores and distributes Docker images (e.g., Docker Hub, Amazon ECR, GHCR). |

---

## ⚖️ Containers vs. Virtual Machines

![Virtual Machines vs Containers](images/vms-vs-containers.png)

| Feature | Containers | Virtual Machines |
| :--- | :--- | :--- |
| **OS Kernel** | Shares the host OS kernel | Includes a full guest OS per VM |
| **Size** | Megabytes (MB) | Gigabytes (GB) |
| **Startup Time** | Milliseconds to a few seconds | Minutes |
| **Performance** | Near-native | Slight hypervisor overhead |
| **Isolation** | Process-level (namespaces/cgroups) | Hardware-level (hypervisor) |

### Why Performance Differs

* **Near-native (Containers):** Container processes run directly on the host OS kernel via namespaces and cgroups—no extra guest kernel or hardware emulation layer in between. CPU, memory, and I/O behave almost identically to bare metal.

* **Slight hypervisor overhead (VMs):** Each VM runs its own guest OS kernel on virtualized hardware managed by a hypervisor (e.g., KVM, VMware). Translation and scheduling across layers add a small tax, especially on heavy I/O or syscall-dense workloads.

---

## 🧠 Core Concepts

* **Image:** A read-only template with instructions for creating a container (built from a `Dockerfile`).

* **Container:** A runnable, isolated instance of an image.

* **Dockerfile:** A text file containing step-by-step instructions to assemble a Docker image.

* **Volume:** Persistent storage managed by Docker that survives container restarts and removal.

* **Network:** Virtual networks enabling secure communication between containers and the outside world.

* **Docker Compose:** A tool for defining and running multi-container applications using a single YAML file.

---

## 🔄 Docker Lifecycle

![Docker Container Lifecycle](images/docker-lifecycle.png)

```mermaid
stateDiagram-v2
    [*] --> Created: docker create
    Created --> Running: docker start
    [*] --> Running: docker run
    Running --> Paused: docker pause
    Paused --> Running: docker unpause
    Running --> Stopped: docker stop / kill
    Stopped --> Running: docker start
    Stopped --> [*]: docker rm
```

### `docker stop` vs. `docker pause`

| Aspect | `docker stop` | `docker pause` |
| :--- | :--- | :--- |
| **Mechanism** | Sends `SIGTERM` (graceful shutdown), then `SIGKILL` after timeout (default 10s). | Freezes container processes via Linux **cgroups freezer**. |
| **Process / Memory State** | Processes exit; in-memory state is lost. | Processes stay in memory with exact CPU/execution state preserved. |
| **Container Status** | Moves to `exited`; ports/endpoints tear down. | Stays `running (paused)`; sockets stay open but stop servicing. |
| **Resume Command** | `docker start <name>` | `docker unpause <name>` |
| **Typical Use** | Deploys, restarts, clean shutdowns. | Short maintenance freezes, debugging, snapshotting state. |

---

## 📄 Writing a Dockerfile

![Docker Multi-Stage Build Workflow](images/docker-multi-stage-build.png)

Example **multi-stage `Dockerfile`** (reduces final image size and improves security):

```dockerfile
# Stage 1: Build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Production
FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production

# Create a non-root system user and group (Alpine Linux / BusyBox syntax)
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
USER appuser

EXPOSE 3000
CMD ["node", "dist/index.js"]
```

> **About `RUN addgroup -S appgroup && adduser -S appuser -G appgroup`:**
>
> * `addgroup -S appgroup`: Creates a system group (`-S` = no normal login/password overhead).
> * `adduser -S appuser -G appgroup`: Creates a system user named `appuser` and assigns it to `appgroup`.
> * Paired with `USER appuser`, this limits blast radius if the app is compromised. *(On Debian/Ubuntu `-slim` images, use `groupadd --system` and `useradd --system --gid` instead.)*

Include a `.dockerignore` file to keep builds fast and clean:

```text
node_modules
.git
.env
*.log
dist
```

---

## 🧩 Multi-Container Apps with Docker Compose

Save as `compose.yaml` and run with `docker compose up -d`:

```yaml
services:
  api:
    build: .
    ports:
      - "3000:3000"
    environment:
      - DATABASE_URL=postgres://user:pass@db:5432/appdb
    tmpfs:
      - /app/tmp:rw,size=64m
    depends_on:
      db:
        condition: service_healthy
    networks:
      - app-net

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: appdb
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user -d appdb"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - app-net

volumes:
  pgdata:

networks:
  app-net:
```

---

## 💾 Storage & Volumes

![Docker Storage and Mount Types](images/docker-storage.png)

Containers have an ephemeral writable layer by default—when a container is removed, changes made inside that layer are gone. Mounts let you persist data, share files with the host, or keep sensitive scratch data in memory.

| Mount Type | Managed By | Persistence & Scope | Best Used For |
| :--- | :--- | :--- | :--- |
| **Volumes** | Docker (`/var/lib/docker/volumes`) | Persists across container & host restarts; portable | Databases, persistent production data, shared container state |
| **Bind Mounts** | Host filesystem (exact path) | Tied to host directory structure | Local development (live code reload), config file injection |
| **tmpfs Mounts** | Host memory (RAM) | Volatile (wiped on stop/reboot); Linux hosts primarily | Temporary sensitive data (tokens/secrets), fast scratch caches |

### Detailed Mount Explanations

* **Named Volumes (`--mount type=volume` / `-v name:/path`):** Docker controls the storage location and lifecycle. Easier to back up, migrate, and share across containers via `compose.yaml` without hardcoding host paths.

* **Bind Mounts (`--mount type=bind` / `-v /host/path:/container/path`):** Maps a specific host file or directory directly into the container. Great for editing source code on your machine and seeing changes immediately, though file permissions (UID/GID) and path differences across OSes require care.

* **tmpfs Mounts (`--mount type=tmpfs` / `--tmpfs /path`):** Keeps data exclusively in the host's volatile memory (RAM)—never written to disk. Useful for avoiding disk writes of secrets or short-lived build/cache artifacts, provided you cap its size so it doesn't exhaust host memory.

### Storage & Volume Commands Reference

| Command | What It Is Used For |
| :--- | :--- |
| `docker volume create <name>` | Creates a new named volume managed by Docker. |
| `docker volume ls` | Lists all Docker volumes on the host. |
| `docker volume inspect <name>` | Shows low-level metadata for a volume (driver, mountpoint, labels, options). |
| `docker volume rm <name>` | Deletes one or more unused volumes (fails if attached to a container). |
| `docker volume prune` | Removes all volumes not currently referenced by at least one container. |
| `docker run -v <vol>:<path> ...` | Shorthand flag to mount a named volume (or bind mount if `<vol>` starts with `/` or `.`). |
| `docker run --mount type=volume,source=<vol>,target=<path> ...` | Explicit mount syntax; fails fast if the source doesn't exist (preferred in scripts). |
| `docker run --mount type=bind,source=<host_dir>,target=<path>,readonly ...` | Mounts a host folder read-only for safer config/asset sharing. |
| `docker run --tmpfs <path>:rw,size=64m ...` | Mounts a RAM-backed `tmpfs` filesystem with read/write flags and a size cap. |
| `docker cp <container>:<path> <host_path>` | Copies files/folders between a container filesystem and the host (outside mounts). |
| `docker system df -v` | Breaks down disk usage across images, containers, local volumes, and build cache. |

### Practical Examples

```bash
# 1. Create, list, and inspect a named volume
docker volume create my-data
docker volume ls
docker volume inspect my-data

# 2. Run PostgreSQL with a named volume (explicit --mount syntax)
docker run -d \
  --name pg-db \
  --mount type=volume,source=my-data,target=/var/lib/postgresql/data \
  -e POSTGRES_PASSWORD=secret \
  postgres:16-alpine

# 3. Bind mount local source code for live development
docker run -d \
  --name dev-app \
  --mount type=bind,source="$(pwd)",target=/app \
  node:20-alpine

# 4. Mount a RAM-backed tmpfs directory for temporary/sensitive data
docker run -d \
  --name worker \
  --tmpfs /app/tmp:rw,noexec,nosuid,size=64m \
  my-app:1.0

# 5. Inspect disk usage and clean up unused volumes
docker system df -v
docker volume prune
```

---

## 🌐 Networking

![Docker Networking Drivers](images/docker-networking.png)

| Driver | Description |
| :--- | :--- |
| **`bridge`** | Default network for standalone containers on a single host. |
| **`host`** | Removes network isolation; container shares the host's network stack. |
| **`none`** | Disables networking for the container. |
| **`overlay`** | Connects containers across multiple Docker hosts (Swarm). |

### Networking Commands Reference

| Command | What It Is Used For |
| :--- | :--- |
| `docker network ls` | Lists all Docker networks. |
| `docker network create <name>` | Creates a custom user-defined network (enables DNS resolution by container name). |
| `docker network inspect <name>` | Displays subnet, gateway, and connected containers. |
| `docker network connect <net> <container>` | Attaches a running container to a network. |
| `docker network disconnect <net> <container>` | Detaches a container from a network. |
| `docker network rm <name>` | Removes an unused network. |

---

## ⌨️ Essential CLI Cheat Sheet

### Images

| Command | Description |
| :--- | :--- |
| `docker build -t my-app:1.0 .` | Builds an image from the `Dockerfile` in the current directory. |
| `docker images` | Lists all local Docker images. |
| `docker pull nginx:alpine` | Downloads an image from a registry. |
| `docker push username/my-app:1.0` | Uploads a local image to a registry. |
| `docker rmi my-app:1.0` | Removes a local image. |

### Containers

| Command | Description |
| :--- | :--- |
| `docker run -d -p 8080:80 --name web nginx:alpine` | Runs a container in detached mode with port mapping (`host:container`). |
| `docker ps` | Lists currently running containers. |
| `docker ps -a` | Lists all containers (including stopped ones). |
| `docker logs -f web` | Streams real-time logs from a container. |
| `docker exec -it web sh` | Opens an interactive shell inside a running container. |
| `docker pause web` / `docker unpause web` | Freezes / resumes container processes in memory. |
| `docker stop web` / `docker start web` | Gracefully stops / restarts a container. |
| `docker rm web` | Removes a stopped container. |

### Docker Compose

| Command | Description |
| :--- | :--- |
| `docker compose up -d --build` | Builds images and starts all services in the background. |
| `docker compose ps` | Lists status of Compose services. |
| `docker compose logs -f api` | Streams logs for a specific service. |
| `docker compose down -v` | Stops and removes containers, networks, and named volumes. |

### Cleanup & Monitoring

| Command | Description |
| :--- | :--- |
| `docker stats` | Shows live CPU, memory, network, and disk I/O usage per container. |
| `docker system df` | Displays disk usage summary for Docker objects. |
| `docker system prune -a` | Removes all unused containers, networks, and images. |

---

## ✅ Best Practices

1. **Use minimal base images** (`alpine`, `slim`, or `distroless`) to reduce image size and attack surface.

2. **Use multi-stage builds** to separate build dependencies from the final runtime image.

3. **Never run as `root`** in production—create and switch to a non-root `USER`.

4. **Pin image tags** (e.g., `node:20.11-alpine`) instead of `:latest` for reproducible builds.

5. **Leverage layer caching** by copying dependency manifests (`package.json`, `requirements.txt`) before source code.

6. **Never bake secrets** into Dockerfiles or images—use runtime environment variables, `tmpfs`, or Docker/CI secrets.

7. **Add `HEALTHCHECK` instructions** so orchestrators know when your app is truly ready.

---

