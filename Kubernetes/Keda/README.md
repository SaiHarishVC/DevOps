# KEDA + RabbitMQ: Event-Driven Autoscaling on Kubernetes

A hands-on project demonstrating **Kubernetes Event-Driven Autoscaling (KEDA)** with **KIND**, **Helm**, **RabbitMQ**, a Python message publisher, and a Python message consumer.

The goal is to publish order messages to RabbitMQ, let KEDA monitor the `orders` queue, automatically scale the consumer Deployment, and return it to zero replicas after the queue drains.

> **Lab environment:** Windows PowerShell, Docker Desktop, KIND cluster `demo`, KEDA namespace `demo`, and application resources in the `default` namespace. If you use different names, update the commands and manifests consistently.

---

## Contents

- [What you will build](#what-you-will-build)
- [Architecture](#architecture)
- [How KEDA works](#how-keda-works)
- [Project files](#project-files)
- [Prerequisites](#prerequisites)
- [1. Verify tools](#1-verify-tools)
- [2. Create or verify the KIND cluster](#2-create-or-verify-the-kind-cluster)
- [3. Install KEDA with Helm](#3-install-keda-with-helm)
- [4. Create RabbitMQ credentials](#4-create-rabbitmq-credentials)
- [5. Deploy RabbitMQ](#5-deploy-rabbitmq)
- [6. Build and load the consumer image](#6-build-and-load-the-consumer-image)
- [7. Configure KEDA authentication and scaling](#7-configure-keda-authentication-and-scaling)
- [8. Build and load the publisher image](#8-build-and-load-the-publisher-image)
- [9. Run the publisher Job](#9-run-the-publisher-job)
- [10. Observe queue depth and autoscaling](#10-observe-queue-depth-and-autoscaling)
- [11. Verify scale-to-zero](#11-verify-scale-to-zero)
- [12. Run another publishing test](#12-run-another-publishing-test)
- [Optional: inspect RabbitMQ through its Management API](#optional-inspect-rabbitmq-through-its-management-api)
- [Troubleshooting](#troubleshooting)
- [Cleanup](#cleanup)
- [Useful commands](#useful-commands)
- [Security and production considerations](#security-and-production-considerations)
- [Official documentation](#official-documentation)

---

## What you will build

The lab contains these components:

| Component | Responsibility |
|---|---|
| KIND | Runs a local Kubernetes cluster |
| KEDA | Monitors RabbitMQ and activates/scales the consumer |
| Kubernetes HPA | Adjusts active consumer replicas using KEDA metrics |
| RabbitMQ | Stores order messages in the `orders` queue |
| Publisher Python app | Publishes messages to RabbitMQ |
| Publisher Kubernetes Job | Runs the publisher as a one-time task |
| Consumer Python app | Reads and processes order messages |
| Consumer Deployment | Runs consumer pods; KEDA controls its replica count |
| Kubernetes Secret | Stores RabbitMQ username, password, and scaler connection string |
| TriggerAuthentication | Makes Secret values available to the RabbitMQ scaler |
| ScaledObject | Connects KEDA to the consumer Deployment and RabbitMQ queue |

## Architecture

```text
                 kubectl apply publisher-job.yaml
                              |
                              v
                  Publisher Kubernetes Job
                              |
                       publisher.py
                              |
                              v
                    RabbitMQ Service
                         port 5672
                              |
                              v
                    RabbitMQ "orders" queue
                              |
                 KEDA RabbitMQ scaler polls queue
                              |
                              v
                       KEDA Operator
                              |
                   External metrics / HPA
                              |
                              v
                  order-consumer Deployment
                              |
                     Consumer Pod(s)
                              |
                    Process and acknowledge
                       order messages
                              |
                              v
                    Queue depth decreases
                              |
                    Cooldown period expires
                              |
                              v
                    Consumer scales to zero
```

## How KEDA works

KEDA is an event-driven autoscaler for Kubernetes. It connects workloads to external event sources such as message queues, databases, streams, and schedules.

### KEDA and HPA responsibilities

- **KEDA Operator:** polls the configured event source and handles activation/deactivation, including scaling from zero.
- **Scaler:** contains the integration logic for a particular event source. This project uses the RabbitMQ scaler.
- **Kubernetes HPA:** manages normal replica scaling while the workload is active, using metrics exposed by KEDA.
- **ScaledObject:** describes the target Deployment and the event trigger.
- **TriggerAuthentication:** references credentials stored in a Kubernetes Secret.

KEDA does not replace the HPA. KEDA handles event-source integration and scale-to-zero activation; the HPA manages active scaling.

### Important scaling settings

The RabbitMQ ScaledObject in this lab uses:

| Setting | Value | Meaning |
|---|---:|---|
| `minReplicaCount` | `0` | Allows the consumer to scale to zero |
| `maxReplicaCount` | `10` | Maximum consumer replicas |
| `pollingInterval` | `5` seconds | KEDA polling interval while inactive |
| `cooldownPeriod` | `30` seconds | Delay before KEDA scales an inactive workload to zero |
| `queueName` | `orders` | Queue monitored by KEDA |
| `mode` | `QueueLength` | Uses queue length as the scaling metric |
| `value` | `5` | Target queue length per replica for HPA metric calculations |

The value `5` is a scaling target, not a guarantee that exactly one pod will appear for every five messages. Actual replica counts and timing depend on HPA reconciliation, polling, maximum replicas, message processing speed, and scheduling.

---

## Project files

The RabbitMQ lab directory should contain the following files. Keep the Python source, Dockerfiles, and Kubernetes manifests as separate files.

```text
rabbitmq/
├── README.md
├── rabbitmq.yaml
├── rabbitmq-secret.example.yaml
├── rabbitmq-secret.yaml          # local only; do not commit
├── consumer.py
├── Dockerfile                    # consumer image
├── con-deploy.yaml                # consumer Deployment
├── publisher.py
├── Dockerfile.publisher
├── publisher-job.yaml
└── scaled-object.yaml             # TriggerAuthentication + ScaledObject
```

If your consumer Deployment manifest is named `consumer-deployment.yaml` instead of `con-deploy.yaml`, use your actual filename in the commands below.

Add the generated Secret file to `.gitignore`:

```gitignore
rabbitmq-secret.yaml
```

Never commit real passwords or generated Secret manifests containing credentials.

---

## Prerequisites

Install these tools:

- Docker Desktop
- `kubectl`
- KIND
- Helm

Official installation guides:

- [Docker Desktop](https://docs.docker.com/get-started/get-docker/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- [KIND](https://kind.sigs.k8s.io/docs/user/quick-start/)
- [Helm](https://helm.sh/docs/intro/install/)

The commands below are written for **Windows PowerShell** unless otherwise stated.

## 1. Verify tools

Run:

```powershell
docker version
kubectl version --client
kind version
helm version
```

Make sure Docker Desktop is running before creating or using KIND.

## 2. Create or verify the KIND cluster

If you already have the `demo` cluster, do not create another one. Verify it:

```powershell
kind get clusters
kubectl config current-context
kubectl cluster-info
kubectl get nodes -o wide
```

The expected KIND context is:

```text
kind-demo
```

If the cluster does not exist, create it:

```powershell
kind create cluster --name demo
kubectl cluster-info --context kind-demo
kubectl get nodes
```

Wait until the node is `Ready`.

## 3. Install KEDA with Helm

Add the official KEDA Helm repository and update it:

```powershell
helm repo add kedacore https://kedacore.github.io/charts
helm repo update
```

Install KEDA into the `demo` namespace:

```powershell
helm install keda kedacore/keda --namespace demo --create-namespace
```

If KEDA is already installed, inspect it rather than installing a second release:

```powershell
helm status keda -n demo
kubectl get pods -n demo
kubectl get deployments -n demo
kubectl get crds | Select-String keda
```

Wait for KEDA components to become ready:

```powershell
kubectl wait --for=condition=Available deployment --all -n demo --timeout=180s
```

The exact component count can vary by KEDA version and chart configuration.

## 4. Create RabbitMQ credentials

This lab uses a dedicated RabbitMQ user named `orderuser`, not the built-in `guest` user. RabbitMQ normally restricts the `guest` account to localhost connections.

Create or edit `rabbitmq-secret.yaml` locally. It must contain the following keys:

- `username`
- `password`
- `host`

The `host` value must be an AMQP URI for the RabbitMQ Service. For this project it should resolve to:

```text
amqp://rabbitmq.default.svc.cluster.local:5672/
```

The username and password must match the user configured in the RabbitMQ deployment. Use your own password; do not copy a real password into this README.

Apply the Secret:

```powershell
kubectl apply -f rabbitmq-secret.yaml
kubectl get secret rabbitmq-credentials
```

The Secret is expected to be named `rabbitmq-credentials` in the `default` namespace. The `host` key is used by KEDA's TriggerAuthentication; the username and password are also used by the publisher and consumer.

> Do not print Secret values in terminal output or commit the local Secret manifest.

## 5. Deploy RabbitMQ

Apply the RabbitMQ manifest:

```powershell
kubectl apply -f rabbitmq.yaml
```

Wait for RabbitMQ:

```powershell
kubectl rollout status deployment/rabbitmq --timeout=180s
kubectl get pods -l app=rabbitmq
kubectl get service rabbitmq
```

The RabbitMQ Service exposes these ports inside the cluster:

| Port | Purpose |
|---:|---|
| `5672` | AMQP messaging |
| `15672` | RabbitMQ Management UI/API |

The publisher and consumer connect to the service DNS name `rabbitmq` on port `5672`.

## 6. Build and load the consumer image

Build the consumer image from the directory containing the consumer `Dockerfile` and `consumer.py`:

```powershell
docker build -t rabbitmq-consumer:latest -f Dockerfile .
```

Use the image name configured in your consumer Deployment. In this example, the Deployment may use `rabbitmq-consumer:latest`; if it uses `rabbitmq-consumer` or `order-consumer:latest`, keep the build tag and manifest image identical.

Load the image into the KIND cluster:

```powershell
kind load docker-image rabbitmq-consumer:latest --name demo
```

Apply the consumer Deployment manifest. For the current project file:

```powershell
kubectl apply -f con-deploy.yaml
```

Inspect it:

```powershell
kubectl get deployment order-consumer
kubectl get pods -l app=order-consumer
```

The Deployment should initially have zero replicas if KEDA is managing scale-to-zero. The consumer configuration should use:

- `RABBITMQ_HOST=rabbitmq`
- `RABBITMQ_PORT=5672`
- `QUEUE_NAME=orders`
- username and password from `rabbitmq-credentials`
- the same queue name that the ScaledObject monitors

The consumer processes messages and acknowledges them after successful processing. In this demonstration it waits three seconds per message to make scaling easier to observe.

## 7. Configure KEDA authentication and scaling

The `scaled-object.yaml` file should define both:

1. `TriggerAuthentication` named `rabbitmq-trigger-auth`
2. `ScaledObject` named `order-consumer-scaled-object`

The TriggerAuthentication should reference the Secret `rabbitmq-credentials` and its `host`, `username`, and `password` keys.

The ScaledObject should target:

```yaml
scaleTargetRef:
  name: order-consumer
```

Its RabbitMQ trigger should monitor queue `orders`, use `QueueLength` mode, and use a target value of `"5"`.

Apply the manifest:

```powershell
kubectl apply -f scaled-object.yaml
```

Inspect the resources:

```powershell
kubectl get triggerauthentication
kubectl get scaledobject
kubectl describe scaledobject order-consumer-scaled-object
kubectl get hpa
```

Check that the ScaledObject reports `READY=True`. If it does not, inspect its conditions and the KEDA operator logs:

```powershell
kubectl logs -n demo deployment/keda-operator
```

When the queue is empty, the ScaledObject may report `ACTIVE=False`; this is expected.

## 8. Build and load the publisher image

The publisher is a separate Python application. It sends messages to RabbitMQ; it does not consume them.

The project contains:

- `publisher.py` — Python code that connects to RabbitMQ and publishes messages.
- `Dockerfile.publisher` — builds the publisher container image.
- `publisher-job.yaml` — runs the publisher image as a Kubernetes Job.

Build the image from the RabbitMQ project directory:

```powershell
docker build -t order-publisher:latest -f Dockerfile.publisher .
```

Load it into the correct KIND cluster:

```powershell
kind load docker-image order-publisher:latest --name demo
```

Verify the local image:

```powershell
docker images order-publisher
```

### Why is the publisher a Kubernetes Job?

A publisher batch is a finite task: start, publish a chosen number of messages, and exit. A Kubernetes Job is appropriate for this one-time operation. The consumer, by contrast, is a long-running process and belongs in a Deployment.

## 9. Run the publisher Job

Before applying the Job, check these important settings in `publisher-job.yaml`:

- Image is `order-publisher:latest`.
- `imagePullPolicy` is `IfNotPresent`.
- `RABBITMQ_HOST` is `rabbitmq`.
- `RABBITMQ_PORT` is explicitly set to `"5672"`.
- RabbitMQ username and password come from `rabbitmq-credentials`.
- `QUEUE_NAME` is `orders`.
- `enableServiceLinks: false` is set under `spec.template.spec`.
- `args` contains the message count, for example `["50"]`.

### Important: prevent the Kubernetes Service environment-variable collision

Kubernetes can automatically inject environment variables for Services into Pods. Since the Service is named `rabbitmq`, it can inject a variable named `RABBITMQ_PORT` with a value similar to:

```text
tcp://10.96.101.206:5672
```

The publisher Python code converts `RABBITMQ_PORT` to an integer. That injected URL causes a `ValueError`.

Prevent this by setting both:

```yaml
spec:
  template:
    spec:
      enableServiceLinks: false
      containers:
        - name: publisher
          env:
            - name: RABBITMQ_PORT
              value: "5672"
```

The same protection is used in the consumer Pod configuration.

### Apply and wait for the Job

If a previous Job with the same name exists, delete it first. Job pod templates are immutable, so delete and recreate the Job when changing its template.

```powershell
kubectl delete job order-publisher --ignore-not-found
kubectl apply -f publisher-job.yaml
```

Wait for completion:

```powershell
kubectl wait --for=condition=complete job/order-publisher --timeout=120s
```

Read the logs:

```powershell
kubectl logs job/order-publisher
```

Expected log messages include:

```text
Published Order-1
Published Order-2
Published Order-3
...
Published 50 messages to queue 'orders'
```

The publisher uses durable message delivery (`delivery_mode=2`) and declares the `orders` queue as durable.

If the wait command times out, do not assume the Job succeeded. Inspect the Job and its Pods:

```powershell
kubectl get job order-publisher
kubectl get pods -l app=order-publisher
kubectl describe job order-publisher
kubectl logs job/order-publisher
```

## 10. Observe queue depth and autoscaling

Open separate PowerShell terminals so you can watch the workload while messages are being published.

**Terminal 1 — consumer Deployment:**

```powershell
kubectl get deployment order-consumer -w
```

**Terminal 2 — consumer Pods:**

```powershell
kubectl get pods -l app=order-consumer -w
```

**Terminal 3 — HPA:**

```powershell
kubectl get hpa -w
```

You can also inspect KEDA resources:

```powershell
kubectl get scaledobject order-consumer-scaled-object
kubectl describe scaledobject order-consumer-scaled-object
```

Expected flow:

1. Publisher Job connects to RabbitMQ.
2. Publisher sends messages to `orders`.
3. KEDA detects that the queue has messages.
4. KEDA activates the consumer Deployment.
5. HPA adjusts the number of consumer replicas based on the external queue metric.
6. Consumer Pods process and acknowledge messages.
7. Queue depth falls as messages are processed.

The exact replica count depends on queue depth, the configured target, HPA reconciliation, maximum replicas, and how quickly messages are consumed. A fast consumer may drain the queue before you can observe the peak replica count.

## 11. Verify scale-to-zero

First check the consumer Deployment:

```powershell
kubectl get deployment order-consumer
```

If the queue is empty and all messages have been acknowledged, wait longer than the configured cooldown period. This lab uses 30 seconds; allow additional time for KEDA and HPA reconciliation.

Watch the Deployment:

```powershell
kubectl get deployment order-consumer -w
```

Expected final state:

```text
order-consumer   0/0
```

Check the ScaledObject and HPA:

```powershell
kubectl get scaledobject order-consumer-scaled-object
kubectl get hpa
```

The ScaledObject's `minReplicaCount: 0` is the scale-to-zero configuration. The HPA may display a minimum of one because KEDA manages the transition between zero and one.

## 12. Run another publishing test

A Kubernetes Job with the same name cannot be created again while the previous Job still exists. Delete it before the next batch:

```powershell
kubectl delete job order-publisher --ignore-not-found
kubectl apply -f publisher-job.yaml
kubectl wait --for=condition=complete job/order-publisher --timeout=120s
kubectl logs job/order-publisher
```

To change the number of messages, edit the `args` value in `publisher-job.yaml`. For example:

```yaml
args: ["100"]
```

Delete and recreate the Job after changing the manifest.

For a clean test, wait until the queue has drained and the consumer has returned to zero before publishing another batch.

---

## Optional: inspect RabbitMQ through its Management API

The publisher Job is the recommended repeatable way to generate messages. The RabbitMQ Management API is useful for manually inspecting queue state or publishing a small test batch.

Start a port-forward in one terminal and leave it running:

```powershell
kubectl port-forward svc/rabbitmq 15672:15672
```

In another PowerShell terminal, create an authorization header using your RabbitMQ credentials. Do not paste the password into a committed script or README:

```powershell
$secretUser = "orderuser"
$secretPassword = Read-Host "RabbitMQ password" -AsSecureString
$plainPassword = [System.Net.NetworkCredential]::new("", $secretPassword).Password
$pair = "$secretUser`:$plainPassword"
$bytes = [Text.Encoding]::UTF8.GetBytes($pair)
$base64 = [Convert]::ToBase64String($bytes)
$headers = @{ Authorization = "Basic $base64" }
```

Inspect the `orders` queue:

```powershell
Invoke-RestMethod `
  -Uri "http://localhost:15672/api/queues/%2F/orders" `
  -Headers $headers |
  Select-Object name, messages, messages_ready, messages_unacknowledged, consumers
```

Field meanings:

- `messages`: total ready plus unacknowledged messages.
- `messages_ready`: messages waiting to be delivered.
- `messages_unacknowledged`: messages delivered to consumers but not yet acknowledged.
- `consumers`: active consumers attached to the queue.

A queue can show zero ready messages while unacknowledged messages are still being processed. For a fully drained queue, check that both ready and unacknowledged counts are zero.

---

## Troubleshooting

| Symptom | Likely cause | What to check or do |
|---|---|---|
| `failed to read dockerfile` | Command executed from the wrong directory or wrong Dockerfile name | `Get-ChildItem`; `cd` into the directory containing the Dockerfile |
| `job ... unchanged` | A Job with that name already exists | Inspect it; delete and recreate it if you need a fresh run |
| Job wait times out | Job Pod failed, cannot connect, or is still running | `kubectl describe job order-publisher`; `kubectl get pods -l app=order-publisher`; inspect logs |
| `RABBITMQ_PORT` contains `tcp://...` | Kubernetes Service environment-variable injection | Set `enableServiceLinks: false` and explicitly set `RABBITMQ_PORT: "5672"` |
| `ValueError` converting port to integer | Application received a non-numeric port value | Inspect Pod environment configuration and use port `5672` |
| `Name or service not known` | Wrong RabbitMQ Service hostname | Use `RABBITMQ_HOST=rabbitmq` |
| `ACCESS_REFUSED` | Incorrect username/password or permissions | Check Secret keys, RabbitMQ user, and permissions |
| KEDA ScaledObject is not ready | Scaler cannot authenticate or reach RabbitMQ | `kubectl describe scaledobject`; inspect TriggerAuthentication and operator logs |
| Consumer does not scale | Queue is empty, wrong queue name, or scaler is unhealthy | Verify queue name `orders`, ScaledObject conditions, and KEDA logs |
| `ImagePullBackOff` | Image not available in the KIND node or image name mismatch | Rebuild, `kind load docker-image ... --name demo`, and compare manifest image name |
| Queue has unacknowledged messages | Consumer is processing messages or failed before acknowledging | Inspect consumer logs and queue fields |
| Deployment does not return to zero | Queue still active or cooldown/reconciliation not finished | Check ready/unacknowledged counts, ScaledObject, and cooldown |

### Useful diagnostic commands

```powershell
# Cluster and namespaces
kubectl config current-context
kubectl get nodes
kubectl get pods -A

# RabbitMQ
kubectl get deployment rabbitmq
kubectl get pods -l app=rabbitmq
kubectl get service rabbitmq
kubectl logs deployment/rabbitmq

# Publisher Job
kubectl get jobs
kubectl get pods -l app=order-publisher
kubectl describe job order-publisher
kubectl logs job/order-publisher

# Consumer
kubectl get deployment order-consumer
kubectl get pods -l app=order-consumer
kubectl logs deployment/order-consumer

# KEDA
kubectl get pods -n demo
kubectl get scaledobjects -A
kubectl get triggerauthentications -A
kubectl get hpa -A
kubectl describe scaledobject order-consumer-scaled-object
kubectl logs -n demo deployment/keda-operator

# Events
kubectl get events --sort-by=.lastTimestamp
```

---

## Cleanup

Delete the application resources before removing KEDA or the cluster.

```powershell
# Delete the publisher Job
kubectl delete job order-publisher --ignore-not-found

# Delete KEDA scaling resources
kubectl delete -f scaled-object.yaml --ignore-not-found

# Delete the consumer Deployment
kubectl delete -f con-deploy.yaml --ignore-not-found

# Delete RabbitMQ
kubectl delete -f rabbitmq.yaml --ignore-not-found

# Delete the local lab Secret from the cluster
kubectl delete secret rabbitmq-credentials --ignore-not-found
```

If you no longer need KEDA:

```powershell
helm uninstall keda -n demo
kubectl delete namespace demo
```

Only delete the KIND cluster if you no longer need any workloads or resources in it:

```powershell
kind delete cluster --name demo
```

## Security and production considerations

This project is a local learning lab, not a production deployment. For production:

- Use a managed secret solution or an external secrets operator.
- Enable TLS for RabbitMQ connections.
- Do not store plaintext credentials in Git.
- Use persistent storage and an appropriate RabbitMQ availability design.
- Configure resource requests and limits based on measurements.
- Add monitoring, alerting, and centralized logs.
- Consider message retry, dead-letter queues, idempotency, and graceful shutdown behavior.
- Review RabbitMQ permissions and grant only the access the application requires.

## Official documentation

- [KEDA documentation](https://keda.sh/docs/)
- [KEDA installation](https://keda.sh/docs/latest/deploy/)
- [KEDA ScaledObject specification](https://keda.sh/docs/latest/reference/scaledobject-spec/)
- [KEDA RabbitMQ scaler](https://keda.sh/docs/latest/scalers/rabbitmq/)
- [KEDA authentication](https://keda.sh/docs/latest/concepts/authentication/)
- [Kubernetes Horizontal Pod Autoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
- [KIND quick start](https://kind.sigs.k8s.io/docs/user/quick-start/)
- [Helm documentation](https://helm.sh/docs/)
- [RabbitMQ documentation](https://www.rabbitmq.com/docs)

---