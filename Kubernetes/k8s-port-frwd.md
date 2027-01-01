# Argo CD Installation on Kubernetes

## Overview

Argo CD is a declarative, GitOps continuous delivery tool for Kubernetes. It continuously monitors Git repositories and synchronizes the desired application state with the actual state of the Kubernetes cluster.

This guide covers the installation, verification, initial admin credentials, and an example of accessing the Argo CD dashboard using port forwarding.

## Prerequisites

Ensure the following tools are installed and configured:

- Kubernetes cluster (Minikube / Kind / AKS)
- `kubectl`
- Active Kubernetes cluster context

Verify cluster connectivity:

```powershell
kubectl cluster-info
kubectl get nodes
```

## 1. Create Argo CD Namespace

Create a dedicated namespace for Argo CD components.

```powershell
kubectl create namespace argocd
```

Verify:

```powershell
kubectl get namespaces
```

## 2. Install Argo CD

Deploy Argo CD using the official installation manifest.

```powershell
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
```

This deploys Argo CD components and their required Kubernetes resources.

## 3. Verify Installation

Check the deployed pods:

```powershell
kubectl get pods -n argocd
```

Check deployments:

```powershell
kubectl get deployments -n argocd
```

Check services:

```powershell
kubectl get services -n argocd
```

Wait until the required pods are running and their containers are ready.

## 4. Retrieve Initial Admin Password

Argo CD generates an initial admin password during installation.

Retrieve it using PowerShell:

```powershell
$ARGO_PASSWORD = kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}"

[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($ARGO_PASSWORD))
```

**Default username:** `admin`

Keep the retrieved password secure. Do not commit it to GitHub.

## 5. Access Argo CD Dashboard

Argo CD exposes its API server through the `argocd-server` Kubernetes Service.

There are multiple ways to access the dashboard, depending on your cluster environment and networking configuration.

### Example: Access using Kubernetes Port Forwarding

For local development environments such as Minikube or Kind, port forwarding provides temporary access without exposing the service externally.

```powershell
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

Open the following URL:

```text
https://localhost:8080
```

Log in using:

| Field | Value |
|---|---|
| Username | `admin` |
| Password | Initial admin password retrieved in Step 4 |

**Note:** A browser certificate warning may appear because the default Argo CD installation uses a self-signed TLS certificate.

Keep the port-forwarding terminal running while accessing the dashboard. Press `CTRL + C` to stop the session.

## 6. Change Initial Admin Password

After logging in to the Argo CD dashboard:

1. Navigate to **User Info**.
2. Select **Update Password**.
3. Enter your current password.
4. Enter and confirm your new password.
5. Save the changes.

Log out and log back in to verify the new password.

## 7. Troubleshooting

### Issue 1: Argo CD pods are not running

Check pod status:

```powershell
kubectl get pods -n argocd
```

Inspect a problematic pod:

```powershell
kubectl describe pod <pod-name> -n argocd
```

Check logs:

```powershell
kubectl logs <pod-name> -n argocd
```

### Issue 2: Unable to access the dashboard

Verify the Argo CD server service:

```powershell
kubectl get svc argocd-server -n argocd
```

Verify that the port-forwarding process is running and that local port 8080 is available.

### Issue 3: Port forwarding stops working

Port forwarding is temporary and remains active only while the command is running.

Restart the port-forwarding command whenever dashboard access is required.

## 8. Useful Verification Commands

| Purpose | Command |
|---|---|
| Check namespace | `kubectl get ns argocd` |
| Check pods | `kubectl get pods -n argocd` |
| Check deployments | `kubectl get deployments -n argocd` |
| Check services | `kubectl get svc -n argocd` |
| Check all resources | `kubectl get all -n argocd` |
| Check cluster context | `kubectl config current-context` |

## Important Notes

- Argo CD runs in a dedicated `argocd` namespace.
- Port forwarding is one way to access the dashboard in local environments.
- Port forwarding does not expose Argo CD publicly.
- Do not commit admin passwords or other credentials to GitHub.
- The installation manifest uses the `stable` release channel. For reproducible environments, consider pinning a specific Argo CD release.

## References

- [Official Argo CD Documentation](https://argo-cd.readthedocs.io/en/stable/)
- [Argo CD Installation Guide](https://argo-cd.readthedocs.io/en/stable/operator-manual/installation/)
- [Argo CD Getting Started](https://argo-cd.readthedocs.io/en/stable/getting_started/)