# Container Health API

A hands-on DevOps learning lab demonstrating how to develop, test, containerize and deploy a small Python HTTP service.

> AI-assisted learning lab, not production or client work. This is a local practice project for understanding the DevOps delivery lifecycle; no cloud resources are provisioned.

## Architecture

```mermaid
flowchart LR
    A[Python health API] --> B[Unit and HTTP tests]
    B --> C[Docker image]
    C --> D[Docker Compose]
    C --> E[Local kind cluster]
    E --> F[ClusterIP service]
    G[GitHub Actions CI] --> B
    G --> C
    G --> H[Container smoke test]
```

**Stack:** Python 3.12 · Docker · Docker Compose · Kubernetes · kind · GitHub Actions

## What this demonstrates

- A JSON HTTP service with independent health, readiness and status endpoints.
- Automated tests and a CI workflow that builds and checks the container.
- Non-root container execution and a read-only filesystem.
- Kubernetes deployment with two replicas, liveness/readiness probes and resource limits.

## Run locally

You only need Python 3.10+ for this step (no pip dependencies).

```bash
python app.py
```

In a separate terminal:

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/status
```

On Windows, use `curl.exe` if PowerShell aliases `curl`.

Expected health response: `{"status":"healthy"}`

Expected status response: `{"service":"container-health-api","version":"1.0.0","status":"running"}`

| Route | Description |
| --- | --- |
| `GET /` | Available endpoints |
| `GET /health` | Process health |
| `GET /ready` | Readiness (always ready for this stateless lab) |
| `GET /status` | Service version and status |

Unknown paths return HTTP 404. Stop the service with Ctrl+C.

### Test

```bash
python -m unittest discover -s tests -v
```

Expected: eight passing tests covering HTTP responses, errors, headers and readiness.

## Docker Compose

Start the container on your local Docker installation:

```bash
docker compose up --build -d
docker compose ps
curl http://127.0.0.1:8080/health
docker compose logs api
docker compose down
```

Stop any local Python server first so port 8080 is available. The Compose service binds only to localhost.

## Kubernetes using kind

Requires Docker, kind and kubectl. Use a dedicated local cluster; no AWS account or paid cloud services are needed.

```bash
kind create cluster --name devops-lab
docker build -t container-health-api:1.0 .
kind load docker-image container-health-api:1.0 --name devops-lab
kubectl --context kind-devops-lab apply -f k8s/
kubectl --context kind-devops-lab rollout status deployment/container-health-api --timeout=120s
kubectl --context kind-devops-lab get pods
kubectl --context kind-devops-lab port-forward service/container-health-api 8080:8080
```

In a second terminal, run `curl http://127.0.0.1:8080/health`. Two pods should become Ready and the endpoint should return the same JSON shown above.

Stop port forwarding with Ctrl+C and remove the lab cluster when finished:

```bash
kind delete cluster --name devops-lab
```

## Troubleshooting

| Issue | First check |
| --- | --- |
| Port 8080 is in use | Stop the Python process, Compose service or port-forward using it. Alternatively set `PORT` to another local port for Python. |
| HTTP 404 | Confirm the endpoint path is one of the routes listed above. |
| Docker container unhealthy | Run `docker compose logs api` and `docker compose ps`. |
| Kubernetes image not found | Build and load the exact image tag into the named kind cluster before applying the manifest. |
| Kubernetes rollout stalls | Use `kubectl --context kind-devops-lab describe pods -l app=container-health-api` and inspect container logs. |

## Notes

- This is a lightweight stateless demo. Readiness checks in a real service should also consider dependencies the service needs to handle requests.
- The built-in Python HTTP server is suitable for this learning lab, not internet-facing production deployments.
- CI configuration is included. Any GitHub Actions run or container/Kubernetes result should be verified after the project is set up; no passing remote build is claimed.
