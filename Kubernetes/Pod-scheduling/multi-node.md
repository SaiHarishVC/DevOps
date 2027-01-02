# Kubernetes Multi-Node Cluster using kind

## 1. Introduction

A multi-node Kubernetes cluster allows workloads to run across multiple worker nodes.

Using **kind (Kubernetes IN Docker)**, we can create a local Kubernetes cluster with one control-plane node and multiple worker nodes.

This is useful for practicing:

- Node scheduling
- NodeSelector
- Node Affinity
- Taints and Tolerations
- Pod distribution
- Workload placement

## 2. Architecture

We will create a cluster containing:

- 1 Control Plane
- 2 Worker Nodes

```text
              Kubernetes Cluster
                      |
             +------------------+
             |  Control Plane   |
             |                  |
             |  API Server      |
             |  Scheduler      |
             |  Controller     |
             +------------------+
                      |
          +-----------+-----------+
          |                       |
   +-------------+         +-------------+
   | Worker Node |         | Worker Node |
   |             |         |             |
   | Applications|         | Applications|
   | Pods        |         | Pods        |
   +-------------+         +-------------+
```

## 3. Create Cluster Configuration

Create a file named `kind-config.yaml`.

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
  - role: worker
  - role: worker
```

## 4. Create the Cluster

```powershell
kind create cluster --name sai-cluster --config kind-config.yaml
```

## 5. Verify Cluster Nodes

```powershell
kubectl get nodes
```

Expected output will contain:

```text
NAME                       STATUS   ROLES
sai-cluster-control-plane  Ready    control-plane
sai-cluster-worker         Ready    <none>
sai-cluster-worker2        Ready    <none>
```

Node names may vary depending on the cluster name and kind configuration.

## 6. Verify Cluster Information

```powershell
kubectl cluster-info
```

```powershell
kubectl get nodes -o wide
```

## 7. Label Worker Nodes

We can assign custom labels to worker nodes.

```powershell
kubectl label nodes sai-cluster-worker node-type=general
```

```powershell
kubectl label nodes sai-cluster-worker2 node-type=high-performance
```

Verify:

```powershell
kubectl get nodes --show-labels
```

## 8. Delete the Cluster

```powershell
kind delete cluster --name sai-cluster
```

## 9. Important Notes

- The control-plane node manages the Kubernetes cluster.
- Worker nodes are where application workloads normally run.
- kind creates Kubernetes nodes as Docker containers.
- Node labels help the scheduler identify suitable nodes.
- Node names can be used with `nodeName`, but labels and scheduling constraints are generally more flexible.

## References

- [kind Documentation](https://kind.sigs.k8s.io/)
- [kind Configuration](https://kind.sigs.k8s.io/docs/user/configuration/)
- [Kubernetes Nodes](https://kubernetes.io/docs/concepts/architecture/nodes/)