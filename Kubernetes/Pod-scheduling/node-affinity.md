# Kubernetes Node Affinity – Required & Preferred

## 1. Introduction

Node Affinity is a Kubernetes scheduling mechanism that controls where Pods should run based on node labels.

It allows administrators to define:

- **Required Node Affinity:** A hard scheduling requirement. The Pod must run on a matching node.
- **Preferred Node Affinity:** A soft scheduling preference. Kubernetes tries to use a matching node but can select another eligible node.

Node Affinity provides more flexibility than `nodeSelector` because it supports expressions, operators, and scheduling preferences.

---

## 2. Types of Node Affinity

| Type | Behavior | Scheduling |
|---|---|---|
| requiredDuringSchedulingIgnoredDuringExecution | Hard requirement | Matching node is mandatory |
| preferredDuringSchedulingIgnoredDuringExecution | Soft preference | Matching node is preferred |

### Understanding the Naming

| Term | Meaning |
|---|---|
| Required | Node must satisfy the condition. |
| Preferred | Scheduler should try to satisfy the condition. |
| DuringScheduling | Condition is evaluated during scheduling. |
| IgnoredDuringExecution | Changing node labels later does not automatically evict an already-running Pod. |

---

## 3. Required Node Affinity

### Purpose

Required Node Affinity ensures that a Pod is scheduled only on nodes that satisfy the specified conditions.

If no eligible node exists, the Pod remains Pending.

### Step 1 – Label a Worker Node

Check available nodes:

```powershell
kubectl get nodes
```

Add a label:

```powershell
kubectl label nodes sai-cluster-worker2 hardware=arm64
```

Verify:

```powershell
kubectl get nodes --show-labels
```

### Step 2 – Create YAML

Create `required-node-affinity.yaml`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx-required-affinity
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
          - matchExpressions:
              - key: hardware
                operator: In
                values:
                  - arm64
  containers:
    - name: nginx
      image: nginx
      ports:
        - containerPort: 80
```

### Step 3 – Deploy

```powershell
kubectl apply -f required-node-affinity.yaml
```

### Step 4 – Verify Placement

```powershell
kubectl get pods -o wide
```

The Pod should run on the worker node labelled:

```text
hardware=arm64
```

### Step 5 – Test Scheduling Failure

Change the value in the YAML:

```yaml
values:
  - gpu
```

Apply the updated manifest:

```powershell
kubectl apply -f required-node-affinity.yaml
```

Check:

```powershell
kubectl get pods
kubectl describe pod nginx-required-affinity
```

If no node has the required label, the Pod remains Pending.

---

## 4. Preferred Node Affinity

### Purpose

Preferred Node Affinity tells Kubernetes which nodes are preferable for running a Pod.

Unlike required affinity, it does not block scheduling when the preferred condition is not satisfied.

### Step 1 – Label Worker Nodes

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

### Step 2 – Create YAML

Create `preferred-node-affinity.yaml`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx-preferred-affinity
spec:
  affinity:
    nodeAffinity:
      preferredDuringSchedulingIgnoredDuringExecution:
        - weight: 100
          preference:
            matchExpressions:
              - key: node-type
                operator: In
                values:
                  - high-performance
  containers:
    - name: nginx
      image: nginx
      ports:
        - containerPort: 80
```

### Step 3 – Deploy

```powershell
kubectl apply -f preferred-node-affinity.yaml
```

### Step 4 – Verify

```powershell
kubectl get pods -o wide
```

Kubernetes will prefer the worker node labelled:

```text
node-type=high-performance
```

However, the scheduler can select another eligible node depending on other scheduling constraints and scores.

### Step 5 – Test Preferred Scheduling

Remove the preferred label:

```powershell
kubectl label nodes sai-cluster-worker2 node-type-
```

Create another Pod with the preferred affinity configuration and a different Pod name.

Kubernetes can schedule it on another eligible node because the preference is not mandatory.

---

## 5. Combining Required and Preferred Node Affinity

Both types can be configured inside the same Pod specification.

This is useful when an application must run on a particular class of nodes but should prefer one node type over another.

### Enterprise Example

Suppose an organization has these requirements:

1. Application must run only on Linux nodes.
2. Application should prefer high-performance nodes.
3. If no high-performance node is available, another eligible Linux node can be selected.

### Step 1 – Label Worker Nodes

```powershell
kubectl label nodes sai-cluster-worker os=linux
```

```powershell
kubectl label nodes sai-cluster-worker node-type=general
```

```powershell
kubectl label nodes sai-cluster-worker2 os=linux
```

```powershell
kubectl label nodes sai-cluster-worker2 node-type=high-performance
```

Verify:

```powershell
kubectl get nodes --show-labels
```

### Step 2 – Create Combined Affinity YAML

Create `combined-node-affinity.yaml`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx-combined-affinity
spec:
  affinity:
    nodeAffinity:

      # Hard requirement
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
          - matchExpressions:
              - key: os
                operator: In
                values:
                  - linux

      # Soft preference
      preferredDuringSchedulingIgnoredDuringExecution:
        - weight: 100
          preference:
            matchExpressions:
              - key: node-type
                operator: In
                values:
                  - high-performance

  containers:
    - name: nginx
      image: nginx
      ports:
        - containerPort: 80
```

### Step 3 – Deploy

```powershell
kubectl apply -f combined-node-affinity.yaml
```

### Step 4 – Verify

```powershell
kubectl get pods -o wide
```

Expected behavior:

- Pod must run on a node with `os=linux`.
- Kubernetes prefers a node with `node-type=high-performance`.
- If no node matches the preferred condition, another eligible Linux node can be selected.
- If no Linux node is available, the Pod remains Pending.

---

## 6. Node Affinity Operators

Node Affinity supports the following operators:

| Operator | Description |
|---|---|
| In | Label value must match one of the specified values. |
| NotIn | Label value must not match the specified values. |
| Exists | Label key must exist. |
| DoesNotExist | Label key must not exist. |
| Gt | Label value must be greater than the specified value. |
| Lt | Label value must be less than the specified value. |

### Important Logic

- Multiple expressions within one `matchExpressions` list use AND logic.
- Multiple `nodeSelectorTerms` use OR logic.
- Multiple preferred rules contribute weighted scores to the scheduler's node-scoring process.

---

## 7. Required vs Preferred vs NodeSelector

| Feature | NodeSelector | Required Affinity | Preferred Affinity |
|---|---|---|---|
| Uses node labels | Yes | Yes | Yes |
| Hard scheduling constraint | Yes | Yes | No |
| Soft preference | No | No | Yes |
| Supports expressions | No | Yes | Yes |
| Supports operators | No | Yes | Yes |
| Supports weight | No | No | Yes |
| Can schedule on another node if preference fails | Not applicable | No | Yes |

---

## 8. Troubleshooting Commands

### List Nodes

```powershell
kubectl get nodes
```

### Display Node Labels

```powershell
kubectl get nodes --show-labels
```

### Describe a Node

```powershell
kubectl describe node sai-cluster-worker2
```

### Check Pod Placement

```powershell
kubectl get pods -o wide
```

### Inspect Scheduling Events

```powershell
kubectl describe pod nginx-combined-affinity
```

### View Pod Events

```powershell
kubectl get events --sort-by=.metadata.creationTimestamp
```

### Delete Test Pods

```powershell
kubectl delete pod nginx-required-affinity
kubectl delete pod nginx-preferred-affinity
kubectl delete pod nginx-combined-affinity
```

### Remove Node Labels

```powershell
kubectl label nodes sai-cluster-worker os-
kubectl label nodes sai-cluster-worker node-type-
kubectl label nodes sai-cluster-worker2 os-
kubectl label nodes sai-cluster-worker2 node-type-
kubectl label nodes sai-cluster-worker2 hardware-
```

---

## 9. Enterprise Use Cases

| Scenario | Recommended Affinity |
|---|---|
| GPU workloads must run on GPU nodes | Required |
| Database workloads must run on approved hardware | Required |
| Prefer high-memory nodes | Preferred |
| Prefer nodes in a particular availability zone | Preferred |
| Application must run on Linux nodes but prefer SSD nodes | Combined |
| Production workloads must run on dedicated node pools | Required |

---

## 10. Important Notes

1. Node Affinity uses labels, not node names.
2. Use `nodeName` only when you intentionally want to bypass normal scheduler placement.
3. Required affinity does not automatically evict a running Pod when its node labels change.
4. Preferred affinity does not guarantee placement on the preferred node.
5. A node label such as `hardware=arm64` is only a label; it does not change the actual CPU architecture.
6. Node Affinity is evaluated alongside other scheduling constraints, such as taints, resource availability, and topology requirements.

---

## 11. Official Documentation

- [Kubernetes – Assign Pods to Nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Kubernetes – Assign Pods Using Node Affinity](https://kubernetes.io/docs/tasks/configure-pod-container/assign-pods-nodes-using-node-affinity/)
- [Kubernetes – Pod API Reference](https://kubernetes.io/docs/reference/kubernetes-api/workload-resources/pod-v1/)

---