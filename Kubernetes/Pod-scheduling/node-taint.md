# Taints and Tolerations in Kubernetes
# Taints and tolerations work together to ensure that pods are not scheduled onto inappropriate nodes. 
# Taints are applied to nodes, and tolerations are applied to pods. A pod can only be scheduled onto a node if it has a toleration that matches the node's taint.

1. NoSchedule
Strict restriction
Kubernetes will not schedule new Pods on the tainted node unless they have a matching toleration.

Example:
kubectl taint nodes sai04-worker3 app=nginx:NoSchedule


Pod	Result
Pod without toleration	Blocked
Pod with matching toleration	Allowed
Existing Pod	Remains running

2. PreferNoSchedule
Soft restriction
Kubernetes tries to avoid scheduling new Pods on the tainted node, but it can still schedule them there if necessary.

Example:
kubectl taint nodes sai04-worker3 app=nginx:PreferNoSchedule


Pod	Result
Pod without toleration	Can be scheduled, but Kubernetes prefers another node
Pod with matching toleration	Allowed
Existing Pod	Remains running
Think of it as Kubernetes saying: "Please try another node if possible."

3. NoExecute
Strict restriction + eviction
This is different from the other two.
- Prevents new Pods without matching tolerations from scheduling.
- Evicts existing Pods that don't have matching tolerations.
- Pods with matching tolerations can remain.
Example:
kubectl taint nodes sai04-worker3 app=nginx:NoExecute


Pod	Result
New Pod without toleration	Blocked
Existing Pod without toleration	Evicted
Pod with matching toleration	Allowed to remain