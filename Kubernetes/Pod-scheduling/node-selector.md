# Kubernetes NodeSelector

## 1. Introduction

`nodeSelector` is the simplest way to schedule a Pod onto a specific set of Kubernetes nodes.

It uses node labels to determine where a Pod should run.

The scheduler schedules a Pod only on a node that matches **all the labels** specified in `nodeSelector`.

## 2. Architecture

```text
              Kubernetes Cluster
                      |
              +---------------+
              | Control Plane |
              +---------------+
                      |
          +-----------+-----------+
          |                       |
   +-------------+         +-------------+
   | Worker Node |         | Worker Node |
   |             |         |             |
   | node-type=  |         | node-type=  |
   | general     |         | high-perf   |
   +-------------+         +-------------+
          |                       |
          |                       |
     General Pod             High-Performance Pod
```

## 3. Label Nodes

First, check the available nodes:

```powershell
kubectl get nodes
```

Add labels:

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

## 4. Create a Pod using NodeSelector

Create `nginx-node-selector.yaml`.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: nginx-node-selector
spec:
  nodeSelector:
    node-type: high-performance
  containers:
    - name: nginx
      image: nginx
      ports:
        - containerPort: 80
```

## 5. Deploy the Pod

```powershell
kubectl apply -f nginx-node-selector.yaml
```

## 6. Verify Pod Placement

```powershell
kubectl get pods -o wide
```

The Pod should be scheduled on the node labelled:

```text
node-type=high-performance
```

## 7. Test an Invalid NodeSelector

Change the selector to:

```yaml
nodeSelector:
  node-type: gpu
```

Apply the updated manifest:

```powershell
kubectl apply -f nginx-node-selector.yaml
```

Check:

```powershell
kubectl get pods
```

The Pod should remain Pending if no eligible node has the `node-type=gpu` label.

Describe the Pod:

```powershell
kubectl describe pod nginx-node-selector
```

Check the Events section for scheduling errors.

## 8. Remove Node Labels

```powershell
kubectl label nodes sai-cluster-worker node-type-
```

```powershell
kubectl label nodes sai-cluster-worker2 node-type-
```

## 9. Important Notes

- NodeSelector uses exact key-value matching.
- All specified labels must match.
- It is a hard scheduling constraint.
- If no node matches, the Pod remains Pending.
- NodeSelector is simple but less expressive than Node Affinity.

## References

- [Assign Pods to Nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)