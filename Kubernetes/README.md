# ☸️ Kubernetes — Complete Guide

**Kubernetes (K8s)** is an open-source container orchestration platform that automates deploying, scaling, networking, and managing containerized applications across clusters of machines. While Docker builds and runs individual containers, Kubernetes coordinates hundreds or thousands of them with self-healing, rolling updates, and declarative state management.

## 📑 Table of Contents

* [Key Features](#-key-features)

* [Kubernetes Architecture](#-kubernetes-architecture)

* [Core Objects & Workloads](#-core-objects--workloads)

* [Pod Lifecycle](#-pod-lifecycle)

* [Networking & Services](#-networking--services)

* [Storage & Persistence](#-storage--persistence)

* [Configuration & Secrets](#-configuration--secrets)

* [Sample Manifests (Deployment, Service, Ingress)](#-sample-manifests)

* [Scaling, Probes & Self-Healing](#-scaling-probes--self-healing)

* [Essential `kubectl` Cheat Sheet](#-essential-kubectl-cheat-sheet)

* [Best Practices](#-best-practices)

## ✨ Key Features

* **Automated Scheduling:** Places Pods onto Nodes based on CPU/memory requests, affinity rules, and taints/tolerations.

* **Self-Healing:** Restarts crashed containers, replaces dead Nodes, and reschedules Pods that fail health checks.

* **Zero-Downtime Rollouts & Rollbacks:** Performs rolling updates and instant rollbacks via `Deployment` revision history.

* **Service Discovery & Load Balancing:** Assigns stable virtual IPs and internal DNS names so Pods can communicate dynamically.

* **Horizontal & Cluster Scaling:** Scales replicas via `HPA` (HorizontalPodAutoscaler) and nodes via cluster autoscalers.

* **Declarative Desired State:** Uses YAML manifests (and GitOps tools like Argo CD / Flux) so reality continuously converges to specification.

## 🏗️ Kubernetes Architecture

Kubernetes follows a **Control Plane + Worker Node** architecture:

```
flowchart LR
    subgraph Client["Admin / CI-CD"]
        Kubectl["kubectl / GitOps"]
    end

    subgraph CP["Control Plane"]
        API["kube-apiserver"]
        Etcd[("etcd")]
        Sched["kube-scheduler"]
        CM["kube-controller-manager"]
    end

    subgraph Node1["Worker Node 1"]
        Kubelet1["kubelet"]
        Proxy1["kube-proxy"]
        RT1["Container Runtime (containerd / CRI-O)"]
        Pods1["Pods"]
    end

    subgraph Node2["Worker Node 2"]
        Kubelet2["kubelet"]
        Proxy2["kube-proxy"]
        RT2["Container Runtime"]
        Pods2["Pods"]
    end

    Kubectl --> API
    API <--> Etcd
    API <--> Sched
    API <--> CM
    API <--> Kubelet1
    API <--> Kubelet2
    Kubelet1 --> RT1 --> Pods1
    Kubelet2 --> RT2 --> Pods2
    Proxy1 -. "iptables / IPVS" .-> Pods1
    Proxy2 -. "iptables / IPVS" .-> Pods2

```

| Component | Plane | Role | 
| ----- | ----- | ----- | 
| **`kube-apiserver`** | Control Plane | Exposes the Kubernetes HTTP/REST API; authentication, authorization, and admission gateway. | 
| **`etcd`** | Control Plane | Distributed key-value store holding the entire cluster state and configuration. | 
| **`kube-scheduler`** | Control Plane | Watches for unscheduled Pods and assigns them to eligible Nodes. | 
| **`kube-controller-manager`** | Control Plane | Runs control loops (Node, ReplicaSet, Job, Endpoint controllers) to reconcile state. | 
| **`kubelet`** | Worker Node | Agent that communicates with the API server and ensures Pod containers are running & healthy. | 
| **`kube-proxy`** | Worker Node | Maintains network rules for Service routing and load balancing across Pods. | 
| **Container Runtime** | Worker Node | Pulls images and runs containers via CRI (e.g., `containerd`, `CRI-O`). | 

> Planned image embed (add once limit resets): `![Kubernetes Architecture](images/k8s-architecture.png)`

## 🧠 Core Objects & Workloads

| Object | What It Does | 
| ----- | ----- | 
| **Pod** | Smallest deployable unit; one or more tightly coupled containers sharing network & storage namespaces. | 
| **ReplicaSet** | Ensures a specified number of identical Pod replicas are running at any time. | 
| **Deployment** | Manages stateless workloads, rolling updates, scaling, and rollbacks on top of ReplicaSets. | 
| **StatefulSet** | Manages stateful workloads (databases) with stable network identities and per-Pod persistent storage. | 
| **DaemonSet** | Runs one Pod on every (or matching) Node—ideal for log collectors, monitoring agents, and CNI plugins. | 
| **Job / CronJob** | Runs batch tasks to completion (`Job`) or on a recurring schedule (`CronJob`). | 
| **Namespace** | Logical virtual cluster for isolating teams, environments (`dev`, `staging`, `prod`), and quotas. | 

## 🔄 Pod Lifecycle

```
stateDiagram-v2
    [*] --> Pending: Scheduled / Pulling Image
    Pending --> Running: Containers Started
    Running --> Succeeded: Exit 0 (Jobs)
    Running --> Failed: Exit != 0 / Evicted
    Pending --> Unknown: Node Unreachable
    Running --> Unknown: Node Unreachable
    Succeeded --> [*]
    Failed --> [*]

```

* **Init Containers:** Run and complete before main app containers start (useful for schema checks or waiting on dependencies).

* **Ephemeral vs. Restartable Containers:** Sidecars and debugging shells can be attached without recreating the whole Pod in modern clusters.

> Planned image embed: `![Kubernetes Pod Lifecycle](images/k8s-pod-lifecycle.png)`

## 🌐 Networking & Services

```
flowchart LR
    Internet["External Traffic"] --> Ing["Ingress Controller"]
    Ing --> ClusterIP["ClusterIP Service (api-svc)"]
    ClusterIP --> P1["Pod A"]
    ClusterIP --> P2["Pod B"]
    ClusterIP --> P3["Pod C"]

```

| Service / Concept | Scope | Use Case | 
| ----- | ----- | ----- | 
| **`ClusterIP`** | Internal (default) | Exposes Pods only inside the cluster via a virtual IP + CoreDNS name. | 
| **`NodePort`** | Cluster + Node IP | Exposes a static port (`30000-32767`) on every Node; mostly for local/dev testing. | 
| **`LoadBalancer`** | Cloud provider | Provisions an external cloud load balancer pointing to your Pods. | 
| **`Ingress`** | HTTP/HTTPS L7 | Routes external domains/paths (host & path rules, TLS) through an Ingress Controller. | 
| **`NetworkPolicy`** | Pod-to-Pod firewall | Restricts ingress/egress traffic between Pods using labels. | 

> Planned image embed: `![Kubernetes Networking](images/k8s-networking.png)`

## 💾 Storage & Persistence

| Concept | Purpose | 
| ----- | ----- | 
| **`emptyDir`** | Ephemeral scratch volume created when a Pod lands on a Node; deleted when Pod is removed. | 
| **`PersistentVolume` (PV)** | Cluster-level storage resource backed by CSI drivers (EBS, GCE PD, Ceph, NFS). | 
| **`PersistentVolumeClaim` (PVC)** | A Pod's request for storage (size, access mode like `ReadWriteOnce`). | 
| **`StorageClass`** | Defines dynamic provisioning profiles (e.g., `gp3`, `fast-ssd`, reclaim policy). | 

## 🔐 Configuration & Secrets

* **`ConfigMap`:** Non-sensitive key-value pairs, env vars, or mounted config files.

* **`Secret`:** Sensitive data (tokens, TLS certs, DB passwords). Base64-encoded by default—pair with **etcd encryption at rest**, **External Secrets Operator**, or **Vault** for real security.

## 📄 Sample Manifests

### `deployment.yaml`

```
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-api
  labels:
    app: web-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: web-api
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
  template:
    metadata:
      labels:
        app: web-api
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: ghcr.io/example/web-api:1.4.0
          ports:
            - containerPort: 3000
          envFrom:
            - configMapRef:
                name: web-api-config
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
          readinessProbe:
            httpGet:
              path: /healthz
              port: 3000
            initialDelaySeconds: 5
            periodSeconds: 10
          livenessProbe:
            httpGet:
              path: /livez
              port: 3000
            initialDelaySeconds: 15
            periodSeconds: 20

```

### `service.yaml`

```
apiVersion: v1
kind: Service
metadata:
  name: web-api-svc
spec:
  type: ClusterIP
  selector:
    app: web-api
  ports:
    - port: 80
      targetPort: 3000

```

### `ingress.yaml`

```
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-api-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - api.example.com
      secretName: web-api-tls
  rules:
    - host: api.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web-api-svc
                port:
                  number: 80

```

## 📈 Scaling, Probes & Self-Healing

* **Requests vs. Limits:** `requests` drive scheduling guarantees; `limits` cap CPU (throttled) and memory (OOMKilled).

* **Startup Probe:** Protects slow-starting apps before liveness checks kick in.

* **Readiness Probe:** Removes unready Pods from Service endpoints without restarting them.

* **Liveness Probe:** Restarts deadlocked containers automatically.

* **HPA (`HorizontalPodAutoscaler`):** Scales replicas up/down based on CPU, memory, or custom metrics.

## ⌨️ Essential `kubectl` Cheat Sheet

### Cluster & Context

| Command | Definition & What It Does | 
| ----- | ----- | 
| `kubectl config current-context` | Prints the active cluster/user/namespace context configured in your kubeconfig. | 
| `kubectl get nodes -o wide` | Lists all cluster nodes with extended details such as internal/external IP, OS image, and kernel version. | 
| `kubectl get namespaces` | Displays all namespaces (logical partitions) present in the cluster. | 
| `kubectl api-resources` | Lists all API resource types supported by the cluster along with their short names and namespaced scope. | 

### Apply, Inspect & Debug

| Command | Definition & What It Does | 
| ----- | ----- | 
| `kubectl apply -f deployment.yaml -n app` | Declaratively creates or updates resources defined in `deployment.yaml` inside the `app` namespace. | 
| `kubectl get pods,svc,deploy -n app` | Fetches a compact summary of Pods, Services, and Deployments in the `app` namespace. | 
| `kubectl describe pod <pod-name> -n app` | Shows detailed configuration, status conditions, volume mounts, and recent scheduling/runtime events for a Pod. | 
| `kubectl logs -f <pod-name> -n app --all-containers` | Streams (`-f`) live stdout/stderr logs from every container inside the specified Pod. | 
| `kubectl exec -it <pod-name> -n app -- sh` | Opens an interactive (`-it`) shell session inside a running container for live inspection or troubleshooting. | 

### Rollouts, Scaling & Cleanup

| Command | Definition & What It Does | 
| ----- | ----- | 
| `kubectl rollout status deployment/web-api -n app` | Watches a Deployment rollout until all updated replicas become ready or the rollout fails. | 
| `kubectl rollout undo deployment/web-api -n app` | Reverts a Deployment back to its previous ReplicaSet revision. | 
| `kubectl scale deployment/web-api --replicas=5 -n app` | Adjusts the desired Pod replica count of `web-api` to `5`. | 
| `kubectl top pods -n app` | Displays live CPU and memory consumption for Pods (requires Metrics Server). | 
| `kubectl delete -f deployment.yaml -n app` | Deletes the Kubernetes objects defined in `deployment.yaml` from the `app` namespace. | 

## ✅ Best Practices

1. **Always set `requests` and `limits`** to prevent noisy-neighbor starvation and OOM surprises.

2. **Enforce `runAsNonRoot: true`, read-only root filesystems, and dropped capabilities** via `PodSecurity` / admission policies.

3. **Use `readinessProbe` and `livenessProbe`** on every production workload.

4. **Pin immutable image tags or digests** (`@sha256:...`) instead of `:latest`.

5. **Separate environments with Namespaces + RBAC** (least privilege for service accounts).

6. **Adopt GitOps & Helm/Kustomize** rather than manual `kubectl edit` changes in production.

7. **Define `NetworkPolicy` defaults** to restrict lateral movement inside the cluster.

##