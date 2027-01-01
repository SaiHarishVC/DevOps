# Kubernetes RBAC with Border0

## 1. Introduction

[Border0](https://www.border0.com/) is a Zero Trust access platform that provides secure, identity-aware access to infrastructure, including Kubernetes clusters.

It allows administrators to control who can access Kubernetes resources, what actions they can perform, and under what conditions.

Instead of giving every engineer direct access to the Kubernetes API server, Border0 provides an access layer using authentication, policies, and audit visibility.

### What we will implement

- Deploy a Border0 Connector inside a Kubernetes cluster.
- Connect the Kubernetes cluster to Border0.
- Create a Kubernetes socket.
- Configure access policies for users and groups.
- Restrict access to specific Kubernetes resources and actions.
- Connect using the Border0 client and `kubectl`.
- Verify access restrictions.

## 2. Understanding the architecture

```text
        Kubernetes Administrator
                  |
                  v
          Border0 Admin Portal
                  |
          Configure Connector
          Create Kubernetes Socket
          Define Access Policies
                  |
                  v
          Border0 Connector
                  |
                  v
           Kubernetes API
                  |
          Kubernetes RBAC
                  |
                  v
       Kubernetes Resources
       --------------------
       Namespaces
       Pods
       Deployments
       Services
       ConfigMaps
```

### Components

| Component | Purpose |
|---|---|
| Border0 Admin Portal | Manage connectors, users, groups, sockets and policies |
| Border0 Connector | Establishes secure connectivity to the Kubernetes API |
| Kubernetes Socket | Exposes Kubernetes API access through Border0 |
| Border0 Policies | Define which users can access which Kubernetes resources and actions |
| Kubernetes RBAC | Controls permissions assigned to Kubernetes identities |
| Border0 Client | Authenticates users and configures access to the socket |
| kubectl | Used to interact with the cluster |

## 3. Border0 RBAC vs Kubernetes RBAC

These are two different authorization layers.

### Border0 RBAC

Controls administrative permissions within the Border0 organization.

Border0 provides the following roles:

| Role | Permissions |
|---|---|
| Administrator | Full organization administration |
| Member | Manage resources but not organization access |
| Service Manager | Manage sockets |
| Policy Manager | Manage policies |
| Read Only | Read-only organization access |
| Client Access Only | Connect to permitted sockets |

### Kubernetes RBAC

Controls permissions inside the Kubernetes cluster.

Kubernetes provides four main RBAC objects:

- Role
- ClusterRole
- RoleBinding
- ClusterRoleBinding

### Border0 Policies

Border0 policies control which users or groups can connect to a Kubernetes socket and what Kubernetes operations they can perform.

Policy rules can restrict:

- API groups
- Namespaces
- Resources
- Verbs
- Resource names

For example, a policy can allow an engineer to list Pods in the `default` namespace while preventing them from deleting Deployments.

**Important:** Border0 policies and Kubernetes RBAC are not interchangeable. The Kubernetes identity used by the Border0 Connector makes requests to the upstream API. Border0 policies provide the user-specific authorization layer.

## 4. Prerequisites

Make sure you have:

- Docker Desktop
- Kind
- kubectl
- A running Kubernetes cluster
- A Border0 account
- Access to the Border0 Admin Portal
- Border0 client installed on your workstation

Verify your Kubernetes environment:

```powershell
kind get clusters
kubectl cluster-info
kubectl get nodes
kubectl get pods -A
```

Official documentation:

- [Border0 Documentation](https://docs.border0.com/)
- [Access a Kubernetes Cluster](https://docs.border0.com/docs/kubernetes-api-sockets)
- [Kubernetes RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)

## 5. Create a Border0 Connector

The connector provides connectivity between Border0 and your Kubernetes cluster.

### Step 1: Create a Connector

1. Log in to the Border0 Admin Portal.
2. Navigate to **Connectors**.
3. Select **Add New Connector**.
4. Create a connector.
5. Generate a connector token.
6. Download the official Kubernetes connector YAML example.

### Step 2: Configure the connector

Use the official example manifest provided by Border0.

Replace its token placeholder with your generated connector token.

**Security:** Never commit the connector token to GitHub. Store it securely and avoid exposing it in command output or logs.

### Step 3: Deploy the connector

Apply the downloaded manifest:

```powershell
kubectl apply -f connector.yaml
```

Verify the deployment:

```powershell
kubectl get pods -A
kubectl get deployments -A
```

Check the connector logs:

```powershell
kubectl logs deployment/<connector-deployment-name> -n <namespace>
```

The connector should become online in the Border0 Admin Portal.

## 6. Configure Kubernetes RBAC for the Connector

The permissions required depend on the type of Kubernetes socket you want to expose.

### Option A: Kubernetes API Socket

For a Kubernetes API socket, Border0 documents a connector identity with unrestricted Kubernetes permissions. This allows the connector to forward API operations while Border0 policies enforce individual user permissions.

Example:

**border0-clusterrole.yaml**

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: border0-connector
rules:
  - apiGroups: ["*"]
    resources: ["*"]
    verbs: ["*"]
```

Bind the role to the connector's Kubernetes ServiceAccount:

**border0-clusterrolebinding.yaml**

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: border0-connector
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: border0-connector
subjects:
  - kind: ServiceAccount
    name: border0-connector
    namespace: default
```

> **Security warning:** This grants the connector unrestricted cluster access. Use only when this trust model is understood and the Border0 policy layer is correctly configured. Do not assume this is least-privilege Kubernetes RBAC. Evaluate a narrower design for production.

Apply:

```powershell
kubectl apply -f border0-clusterrole.yaml
kubectl apply -f border0-clusterrolebinding.yaml
```

Verify:

```powershell
kubectl get clusterrole border0-connector
kubectl get clusterrolebinding border0-connector
```

Ensure the ServiceAccount name and namespace match the actual connector Deployment.

### Option B: Kubernetes Pod Exec Socket

If your requirement is only to provide shell access to Pods, Border0 documents a narrower set of Kubernetes permissions.

**border0-exec-rbac.yaml**

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: border0-connector
rules:
  - apiGroups: [""]
    resources:
      - namespaces
      - services
      - pods
    verbs:
      - list

  - apiGroups: [""]
    resources:
      - pods
    verbs:
      - get

  - apiGroups: [""]
    resources:
      - pods/exec
    verbs:
      - create
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: border0-connector
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: border0-connector
subjects:
  - kind: ServiceAccount
    name: border0-connector
    namespace: default
```

This grants the connector the ability to discover Pods and create exec sessions.

Use this option for a Pod-exec-only setup, not as a substitute for the permissions needed by a full Kubernetes API socket.

## 7. Create a Kubernetes Socket in Border0

After the connector is online:

1. Open the Border0 Admin Portal.
2. Navigate to **Sockets**.
3. Select **Add New Socket**.
4. Choose **Kubernetes**.
5. Select **Kubernetes API Access**.
6. Give the socket a name, for example:

   `kind-cluster-access`

7. Configure the Kubernetes connection settings.
8. Select the appropriate connector.
9. Create the socket.

For an in-cluster connector, Border0 documents using the system kubeconfig with the current context and Kubernetes context for target selection and authentication.

Refer to the official [Kubernetes API Socket guide](https://docs.border0.com/docs/kubernetes-api-sockets) for the exact configuration options.

## 8. Configure Border0 Access Policies

This is where we define what individual engineers can do.

Navigate to **Policies** in the Border0 Admin Portal.

Create a policy and attach it to the Kubernetes socket.

Add the users or groups that should receive access.

Enable Kubernetes permissions.

### Example: Read-only Pod access

Suppose we want to allow an engineer to list and view Pods in the `default` namespace.

Configure a policy rule with:

| Field | Value |
|---|---|
| API Group | Core API group (`""`) |
| Namespace | `default` |
| Resource | `pods` |
| Verbs | `get`, `list` |

### Example: Deployment management

Suppose a DevOps engineer should be allowed to manage Deployments in the `default` namespace.

| Field | Value |
|---|---|
| API Group | `apps` |
| Namespace | `default` |
| Resource | `deployments` |
| Verbs | `get`, `list`, `watch`, `create`, `update`, `patch` |

Do not grant `delete` unless it is required.

### Example: Pod shell access

| Field | Value |
|---|---|
| API Group | Core API group (`""`) |
| Namespace | `default` |
| Resource | `pods/exec` |
| Verbs | `create` |

**Important:** Once Border0 policy rules are enabled, actions are denied by default unless explicitly allowed. Configure the required rules carefully.

## 9. Connect using the Border0 Client

Install the Border0 client according to its official installation guide.

Authenticate:

```powershell
border0 client login
```

Configure the Kubernetes context:

```powershell
border0 client kubeconfig set
```

Check the current context:

```powershell
kubectl config current-context
```

Test access:

```powershell
kubectl get pods
```

You can now use standard Kubernetes commands through the Border0 connection.

For kubectl versions 1.30 and later, Border0 documents this compatibility setting for exec operations:

```powershell
$env:KUBECTL_REMOTE_COMMAND_WEBSOCKETS="false"
```

## 10. Practical RBAC Testing

We will verify that Border0 policies enforce the intended access restrictions.

### Test 1: List Pods

```powershell
kubectl get pods -n default
```

Expected: Allowed when the policy permits `list` on Pods.

### Test 2: Get a specific Pod

```powershell
kubectl get pod <pod-name> -n default
```

Expected: Allowed when the policy permits `get` on Pods.

### Test 3: List Deployments

```powershell
kubectl get deployments -n default
```

Expected: Denied if the policy does not allow listing Deployments.

### Test 4: Delete a Pod

```powershell
kubectl delete pod <pod-name> -n default
```

Expected: Denied when the policy does not allow the `delete` verb.

### Test 5: Access another namespace

```powershell
kubectl get pods -n kube-system
```

Expected: Denied when the policy only permits access to the `default` namespace.

**Note:** These are policy test cases. Actual results depend on the socket configuration and the rules you create. Test with a non-administrative Border0 user, not an administrator who may have additional access.

## 11. Troubleshooting

| Problem | Possible reason | What to check |
|---|---|---|
| Connector offline | Invalid token or connectivity issue | Connector logs and token |
| Cannot access socket | User missing from policy | Border0 policy membership |
| Forbidden error | Action not permitted | Border0 policy rules and Kubernetes RBAC |
| Cannot list Pods | Missing list permission | Connector ClusterRole |
| Cannot execute into Pod | Missing pods/exec permission | Connector RBAC and socket type |
| Wrong Kubernetes context | Incorrect kubeconfig configuration | `kubectl config get-contexts` |
| Socket unavailable | Connector or socket configuration issue | Border0 Portal |

Useful commands:

```powershell
kubectl get pods -A
kubectl get serviceaccounts -A
kubectl get clusterroles
kubectl get clusterrolebindings
kubectl describe clusterrole border0-connector
kubectl describe clusterrolebinding border0-connector
kubectl auth can-i list pods --as=system:serviceaccount:default:border0-connector
```

The final command tests Kubernetes RBAC for the example ServiceAccount; it does not test Border0 user policies.

## 12. Security Best Practices

- Use SSO or supported identity providers for user authentication.
- Assign users only the Border0 administrative role they require.
- Use Border0 policies to restrict access by user, group, namespace, resource and verb.
- Prefer narrowly scoped Kubernetes permissions wherever possible.
- Avoid `system:masters` and unrestricted cluster permissions unless the architecture explicitly requires them.
- Never commit connector tokens, credentials or kubeconfig secrets to GitHub.
- Use separate policies for developers, DevOps engineers and administrators.
- Test denied operations as well as allowed operations.
- Review Border0 access logs and session records.
- Periodically review users, groups, policies and connector permissions.

## 13. References

### Border0

- [Official Website](https://www.border0.com/)
- [Border0 Documentation](https://docs.border0.com/)
- [Access a Kubernetes Cluster](https://docs.border0.com/docs/kubernetes-api-sockets)
- [Border0 RBAC](https://docs.border0.com/docs/role-based-access-control-rbac)
- [Managing Access in Border0](https://docs.border0.com/docs/managing-access-in-border0)
- [Kubernetes with Border0](https://docs.border0.com/docs/containers-on-kubernetes-incl-aws-eks)
- [Installing the Border0 Connector](https://docs.border0.com/docs/installing-the-connector)

### Kubernetes

- [Kubernetes RBAC Documentation](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Service Accounts](https://kubernetes.io/docs/concepts/security/service-accounts/)
- [Authorization Overview](https://kubernetes.io/docs/reference/access-authn-authz/authorization/)

---