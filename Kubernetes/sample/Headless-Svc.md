# Kubernetes Headless Service

## 1. Introduction

A **Headless Service** in Kubernetes is a Service that does not receive a ClusterIP address. Instead of providing a single virtual IP for accessing Pods, it allows clients to discover individual Pod IP addresses through DNS.

Headless Services are particularly useful for:
- StatefulSets.
- MySQL and PostgreSQL database clusters.
- Database replication.
- Distributed applications.
- Applications requiring direct Pod-to-Pod communication.
- Service discovery.

Unlike a normal Kubernetes Service, a Headless Service does not perform Service-level load balancing.

---

## 2. Normal Service vs Headless Service

| Feature | Normal Service | Headless Service |
|---|---|---|
| ClusterIP | Assigned automatically | None |
| Load balancing | Yes | No Service-level load balancing |
| DNS resolution | Returns Service ClusterIP | Returns backing Pod IP addresses |
| Pod discovery | Through Service IP | Through DNS records |
| Common use case | Stateless applications | Stateful applications |
| StatefulSet integration | Supported | Commonly used |

### Normal Service

```yaml
spec:
  selector:
    app: mysql
  ports:
    - port: 3306
      targetPort: 3306
```

Kubernetes assigns a ClusterIP to the Service.

### Headless Service

```yaml
spec:
  clusterIP: None
  selector:
    app: mysql
  ports:
    - port: 3306
      targetPort: 3306
```

Setting `clusterIP: None` tells Kubernetes not to allocate a ClusterIP.

---

## 3. Architecture

### Normal Service Architecture

```text
              Client
                |
                v
        Kubernetes Service
           (ClusterIP)
                |
        +-------+-------+
        |       |       |
        v       v       v
      Pod 1   Pod 2   Pod 3
```

The Service provides a stable virtual IP and distributes connections across eligible backend Pods.

### Headless Service Architecture

```text
              Client
                |
                v
         Headless Service
          (clusterIP: None)
                |
                v
           Kubernetes DNS
                |
        +-------+-------+
        |       |       |
        v       v       v
      Pod 1   Pod 2   Pod 3
       IP       IP      IP
```

DNS returns the IP addresses of the selected Pods instead of a Service ClusterIP.

---

## 4. Create a Headless Service

Create a file named `headless-svc.yaml`.

### headless-svc.yaml

```yaml
apiVersion: v1
kind: Service

metadata:
  name: headless-service

spec:
  clusterIP: None

  selector:
    app: mysql

  ports:
    - port: 3306
      targetPort: 3306
      protocol: TCP
```

### Explanation

| Field | Description |
|---|---|
| `apiVersion` | Kubernetes API version |
| `kind` | Defines the resource type as Service |
| `metadata.name` | Name of the Service |
| `clusterIP: None` | Creates a Headless Service |
| `selector` | Selects Pods matching the specified labels |
| `app: mysql` | Matches Pods with the label `app=mysql` |
| `port` | Port exposed by the Service |
| `targetPort` | Port on the target container |
| `protocol` | Communication protocol |

**Important:** The `ports` field must be a YAML list. Always use `-` before the port definition.

---

## 5. Deploy the Headless Service

Apply the configuration:

```bash
kubectl apply -f headless-svc.yaml
```

Expected output:

```text
service/headless-service created
```

Verify the Service:

```bash
kubectl get svc
```

Example output:

```text
NAME               TYPE        CLUSTER-IP   PORT(S)
headless-service   ClusterIP   None         3306/TCP
```

Notice that the ClusterIP is displayed as `None`.

Get detailed information:

```bash
kubectl describe svc headless-service
```

---

## 6. Deploy MySQL Pods

To test the Headless Service, deploy MySQL Pods with matching labels.

Create `mysql-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment

metadata:
  name: mysql-deployment

spec:
  replicas: 2

  selector:
    matchLabels:
      app: mysql

  template:
    metadata:
      labels:
        app: mysql

    spec:
      containers:
        - name: mysql
          image: mysql:8.0

          ports:
            - containerPort: 3306

          env:
            - name: MYSQL_ROOT_PASSWORD
              value: "example-password"
```

**Note:** This Deployment is intended for a basic DNS discovery demonstration. It is not a production-ready MySQL replication or clustered database architecture. Both replicas are independent MySQL instances.

Apply:

```bash
kubectl apply -f mysql-deployment.yaml
```

Check Pods:

```bash
kubectl get pods -l app=mysql -o wide
```

Check Service endpoints:

```bash
kubectl get endpoints headless-service
```

Or:

```bash
kubectl get endpointslices \
  -l kubernetes.io/service-name=headless-service
```

The endpoint addresses should correspond to the selected MySQL Pods.

---

## 7. Test DNS Resolution

Kubernetes DNS allows applications to discover Services and their backing Pods.

### Service DNS

The general DNS format is:

```text
<service-name>.<namespace>.svc.cluster.local
```

For this example:

```text
headless-service.default.svc.cluster.local
```

### Pod DNS

For a Headless Service backed by a StatefulSet, individual Pods can be discovered using:

```text
<pod-name>.<service-name>.<namespace>.svc.cluster.local
```

Example:

```text
mysql-0.headless-service.default.svc.cluster.local
mysql-1.headless-service.default.svc.cluster.local
```

**Important:** The individual Pod DNS names above assume a StatefulSet with a Headless Service configured as its `serviceName`. A Deployment does not automatically provide these stable Pod DNS identities.

### Test using nslookup

Start a temporary DNS utility Pod:

```bash
kubectl run dns-test \
  --image=busybox:1.36 \
  --restart=Never \
  --command -- sleep 3600
```

Execute DNS lookup:

```bash
kubectl exec dns-test -- nslookup headless-service.default.svc.cluster.local
```

Expected output should contain the IP addresses of the matching Pods.

Clean up:

```bash
kubectl delete pod dns-test
```

---

## 8. Headless Service with StatefulSet

Headless Services are particularly useful with StatefulSets because they provide stable network identities for individual Pods.

Example:

```yaml
apiVersion: apps/v1
kind: StatefulSet

metadata:
  name: mysql

spec:
  serviceName: headless-service
  replicas: 3

  selector:
    matchLabels:
      app: mysql

  template:
    metadata:
      labels:
        app: mysql

    spec:
      containers:
        - name: mysql
          image: mysql:8.0

          ports:
            - containerPort: 3306
              name: mysql

          env:
            - name: MYSQL_ROOT_PASSWORD
              value: "example-password"
```

The StatefulSet creates Pods with predictable names:

```text
mysql-0
mysql-1
mysql-2
```

Their DNS identities follow this pattern:

```text
mysql-0.headless-service.default.svc.cluster.local
mysql-1.headless-service.default.svc.cluster.local
mysql-2.headless-service.default.svc.cluster.local
```

For this architecture, the Headless Service should be applied before creating the StatefulSet.

**Production consideration:** A real MySQL StatefulSet requires persistent storage, secure credential management, appropriate readiness probes, and a database replication or clustering strategy. Simply increasing StatefulSet replicas does not configure MySQL replication.

---

## 9. Troubleshooting

### Issue 1: Service does not have any endpoints

Check:

```bash
kubectl get pods --show-labels
kubectl describe svc headless-service
kubectl get endpoints headless-service
```

**Possible cause:** The Service selector does not match the Pod labels.

Ensure both use:

```yaml
app: mysql
```

### Issue 2: DNS lookup fails

Check CoreDNS:

```bash
kubectl get pods -n kube-system
```

Check the Service:

```bash
kubectl get svc headless-service
```

Check the endpoints:

```bash
kubectl get endpoints headless-service
```

### Issue 3: YAML validation error

Incorrect:

```yaml
ports:
  port: 3306
  targetPort: 3306
```

Correct:

```yaml
ports:
  - port: 3306
    targetPort: 3306
```

The `ports` field expects a list of ServicePort objects.

---

## 10. Useful Commands

| Command | Purpose |
|---|---|
| `kubectl apply -f headless-svc.yaml` | Create or update Service |
| `kubectl get svc` | List Services |
| `kubectl describe svc headless-service` | Inspect Service |
| `kubectl get endpoints headless-service` | Check backend endpoints |
| `kubectl get pods -o wide` | Display Pod IP addresses |
| `kubectl get endpointslices` | List EndpointSlices |
| `kubectl get svc -o yaml` | View Service YAML |
| `kubectl delete -f headless-svc.yaml` | Delete Service |

---

## 11. Best Practices

1. Use Headless Services when applications need direct Pod discovery.
2. Use StatefulSets for workloads requiring stable Pod identities.
3. Configure persistent volumes for stateful database workloads.
4. Ensure Service selectors match the intended Pod labels.
5. Use readiness probes to control which Pods are published as ready endpoints.
6. Use Kubernetes Secrets or an external secret manager instead of hardcoding database passwords.
7. Configure NetworkPolicies where appropriate to restrict database access.
8. Use separate Services when clients need both load-balanced access and individual Pod discovery.

---

## 12. Key Takeaways

- A Headless Service is a Kubernetes Service configured with `clusterIP: None`.
- It does not provide a virtual ClusterIP or Service-level load balancing.
- Kubernetes DNS can return individual backing Pod IP addresses.
- It is commonly used with StatefulSets and distributed applications.
- StatefulSets combined with Headless Services provide stable Pod network identities.
- Headless Services are useful for database discovery, replication architectures, and clustered workloads.

**Remember:**

A normal Service provides a stable virtual IP for accessing Pods, whereas a Headless Service enables discovery of the individual Pods behind it.

---

## References

- [Kubernetes Documentation – Service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Kubernetes Documentation – StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Kubernetes Documentation – DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
