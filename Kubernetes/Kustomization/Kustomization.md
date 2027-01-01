# Kubernetes Kustomize – Complete Hands-on Guide

## 1. Introduction

**Kustomize** is a Kubernetes configuration management tool that allows us to customize Kubernetes YAML manifests without modifying the original files.

It is integrated into `kubectl`, allowing us to manage Kubernetes configurations using a declarative approach.

Kustomize is particularly useful when managing multiple Kubernetes environments such as:

- Development (dev)
- Staging (stage)
- Production (prod)

Instead of maintaining separate YAML files for every environment, Kustomize allows us to maintain a common base configuration and apply environment-specific modifications using overlays.

### Why Kustomize?

Without Kustomize:
- Duplicate YAML files across environments.
- Difficult to maintain configurations.
- Changes must be manually replicated.
- Increased chances of configuration inconsistencies.

With Kustomize:
- Reuse common Kubernetes manifests.
- Maintain environment-specific configurations.
- Avoid duplicating YAML files.
- Customize resources using patches.
- Generate ConfigMaps and Secrets.
- Manage configurations declaratively.

## 2. Kustomize vs Helm

Both Kustomize and Helm help manage Kubernetes configurations, but they follow different approaches.

| Feature | Kustomize | Helm |
|---|---|---|
| Configuration | YAML overlays and patches | Templates and values |
| Templating | No traditional templating | Go templates |
| Built into kubectl | Yes | No |
| Package management | No | Yes |
| Reusability | Base and overlays | Charts |
| Complexity | Relatively simple | More features and complexity |
| Best suited for | Customizing Kubernetes manifests | Packaging and distributing applications |

Both tools can also be used together depending on the requirements.

## 3. Installation and Prerequisites

Kustomize functionality is built into compatible versions of `kubectl`. Therefore, a separate Kustomize installation is not required for the hands-on implementation.

### A. Prerequisites

| Tool | Purpose |
|---|---|
| kubectl | Kubernetes command-line tool |
| Docker Desktop | Container runtime |
| kind | Run local Kubernetes clusters |
| Git | Version control |
| VS Code | Edit Kubernetes YAML files |

### B. Verify kubectl Installation

Check the installed version:

```powershell
kubectl version --client
```

Example:

```text
Client Version: v1.xx.x
Kustomize Version: v5.x.x
```

The displayed Kustomize version indicates the version embedded in kubectl.

### C. Install Standalone Kustomize (Optional)

Standalone Kustomize is optional.

If you want to use the standalone CLI, follow the official installation instructions:

https://kubectl.docs.kubernetes.io/installation/kustomize/

Verify the installation:

```powershell
kustomize version
```

You can now use either:

```powershell
kubectl kustomize .
```

Or:

```powershell
kustomize build .
```

Both commands build a Kustomize configuration.

### D. Install Docker Desktop

Docker is required for the kind-based practical implementation.

Download:

https://www.docker.com/products/docker-desktop/

Start Docker Desktop and verify:

```powershell
docker version
```

### E. Install kind

Install kind using WinGet:

```powershell
winget install Kubernetes.kind
```

Verify:

```powershell
kind version
```

### F. Create a Kubernetes Cluster Using kind

Create a cluster:

```powershell
kind create cluster --name kustomize-lab
```

Verify the cluster:

```powershell
kubectl cluster-info --context kind-kustomize-lab
```

Check the nodes:

```powershell
kubectl get nodes
```

Expected output:

```text
NAME                        STATUS   ROLES
kustomize-lab-control-plane  Ready    control-plane
```

### G. Verify Kustomize Functionality

Create a test directory:

```powershell
mkdir kustomize-test
cd kustomize-test
```

Create a `deployment.yaml` file:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx
spec:
  replicas: 1
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - containerPort: 80
```

Create `kustomization.yaml`:

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - deployment.yaml
```

Build the configuration:

```powershell
kubectl kustomize .
```

If the final Deployment YAML is displayed without errors, Kustomize is working correctly.

Apply it:

```powershell
kubectl apply -k .
```

Verify:

```powershell
kubectl get deployments
kubectl get pods
```

Clean up:

```powershell
kubectl delete -k .
```

The test cluster can be deleted when no longer required:

```powershell
kind delete cluster --name kustomize-lab
```

## 4. Kustomize Architecture

Kustomize primarily uses two concepts:

### A. Base

A base contains common Kubernetes resource definitions shared across environments.

Examples:
- Deployment
- Service
- ConfigMap
- Namespace

### B. Overlays

Overlays customize the base configuration for specific environments.

For example:

| Environment | Replicas | Image version |
|---|---:|---|
| Dev | 1 | nginx:1.27 |
| Stage | 2 | nginx:1.27 |
| Prod | 3 | nginx:1.28 |

Each overlay references the same base and applies its own modifications.

### Architecture diagram

```text
                     Kustomize
                         |
             +-----------+-----------+
             |                       |
            Base                  Overlays
             |                       |
      deployment.yaml         +------+------+
      service.yaml            |      |      |
      kustomization.yaml     Dev   Stage   Prod
                              |      |      |
                            Patch  Patch  Patch
                              |      |      |
                              +------+------+
                                     |
                          Final Kubernetes YAML
                                     |
                              Kubernetes Cluster
```

## 5. Project Directory Structure

Create the following directory structure:

```text
Kustomization/
│
├── Kustomization.md
│
├── base-kustomization/
│   ├── deployment.yaml
│   ├── service.yaml
│   └── kustomization.yaml
│
└── overlays/
    ├── dev/
    │   ├── kustomization.yaml
    │   └── deployment-patch.yaml
    │
    ├── stage/
    │   ├── kustomization.yaml
    │   └── deployment-patch.yaml
    │
    └── prod/
        ├── kustomization.yaml
        └── deployment-patch.yaml
```

**Important:** Every Kustomize directory must contain a file named `kustomization.yaml`, `kustomization.yml`, or `Kustomization`.

We will use `kustomization.yaml` throughout this implementation.

## 6. Base Configuration

The base contains the common configuration shared across all environments.

### A. deployment.yaml

Create a Deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  labels:
    app: nginx
spec:
  replicas: 1
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - containerPort: 80
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 500m
              memory: 256Mi
```

Explanation:

- `replicas`: Number of application pods.
- `selector`: Identifies the pods managed by the Deployment.
- `image`: Container image.
- `containerPort`: Port exposed by the container.
- `resources.requests`: Minimum requested CPU and memory.
- `resources.limits`: Maximum permitted CPU and memory.

### B. service.yaml

Expose the Deployment using a Kubernetes Service:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-service
spec:
  type: ClusterIP
  selector:
    app: nginx
  ports:
    - port: 80
      targetPort: 80
      protocol: TCP
```

Explanation:

- `ClusterIP`: Exposes the application internally within the cluster.
- `port`: Service port.
- `targetPort`: Container port.
- `selector`: Routes traffic to pods with the matching label.

### C. kustomization.yaml

This file identifies the resources belonging to the base.

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - deployment.yaml
  - service.yaml
```

## 7. Development Overlay

The development environment requires fewer replicas.

### A. deployment-patch.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 1
```

### B. kustomization.yaml

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - ../../base-kustomization

namePrefix: dev-

namespace: development

labels:
  - pairs:
      environment: dev
    includeSelectors: false
    includeTemplates: true

patches:
  - path: deployment-patch.yaml
```

Explanation:

- `resources`: References the base configuration.
- `namePrefix`: Adds `dev-` to resource names.
- `namespace`: Assigns resources to the development namespace.
- `labels`: Adds environment labels to resources and pod templates.
- `patches`: Applies development-specific Deployment modifications.

## 8. Staging Overlay

Staging can use two replicas for testing before production.

### A. deployment-patch.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 2
```

### B. kustomization.yaml

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - ../../base-kustomization

namePrefix: stage-

namespace: staging

labels:
  - pairs:
      environment: stage
    includeSelectors: false
    includeTemplates: true

patches:
  - path: deployment-patch.yaml
```

## 9. Production Overlay

Production uses three replicas and a newer container image.

### A. deployment-patch.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 3
```

### B. kustomization.yaml

```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - ../../base-kustomization

namePrefix: prod-

namespace: production

labels:
  - pairs:
      environment: prod
    includeSelectors: false
    includeTemplates: true

images:
  - name: nginx
    newTag: "1.28"

patches:
  - path: deployment-patch.yaml
```

## 10. Important Kustomize Features

### A. namePrefix

Adds a prefix to Kubernetes resource names.

```yaml
namePrefix: dev-
```

Example:

```text
nginx-deployment
       |
       v
dev-nginx-deployment
```

### B. nameSuffix

Adds a suffix to resource names.

```yaml
nameSuffix: -v1
```

Example:

```text
nginx-deployment-v1
```

### C. labels

Adds common labels to resources.

```yaml
labels:
  - pairs:
      environment: dev
      managed-by: kustomize
    includeSelectors: false
    includeTemplates: true
```

`includeSelectors` controls whether labels are also added to selectors. Be careful when changing selector labels on existing workloads because Kubernetes selectors are generally immutable.

### D. commonAnnotations

Adds common annotations to resources.

```yaml
commonAnnotations:
  owner: devops-team
  project: nginx
```

### E. images

Change container image versions without modifying the original Deployment.

```yaml
images:
  - name: nginx
    newName: nginx
    newTag: "1.28"
```

This updates matching image references in the rendered resources.

### F. replicas

Override replica counts without creating a separate patch file.

```yaml
replicas:
  - name: nginx-deployment
    count: 3
```

### G. configMapGenerator

Generate a ConfigMap from literal values.

```yaml
configMapGenerator:
  - name: app-config
    literals:
      - APP_ENV=development
      - LOG_LEVEL=debug
```

Kustomize automatically generates a content-based suffix for generated ConfigMaps by default.

When the ConfigMap content changes, its generated name changes, and supported references are updated accordingly.

### H. secretGenerator

Generate a Secret from literal values.

```yaml
secretGenerator:
  - name: app-secret
    literals:
      - username=admin
      - password=change-me
```

### I. patches

Modify specific fields of existing Kubernetes resources.

Example using a JSON 6902 patch:

```yaml
patches:
  - target:
      version: v1
      kind: Service
      name: nginx-service
    patch: |-
      - op: replace
        path: /spec/type
        value: NodePort
```

This changes the Service type from `ClusterIP` to `NodePort`.

### J. replacements

Copy a value from one resource into another.

Example:

```yaml
replacements:
  - source:
      kind: Service
      name: nginx-service
      fieldPath: metadata.name
    targets:
      - select:
          kind: Deployment
          name: nginx-deployment
        fieldPaths:
          - metadata.annotations.[service-name]
```

This copies the Service name into the Deployment annotation.

## 11. Build and Validate Configurations

Before applying anything to the cluster, build each overlay.

### Development

```powershell
kubectl kustomize overlays/dev/
```

### Staging

```powershell
kubectl kustomize overlays/stage/
```

### Production

```powershell
kubectl kustomize overlays/prod/
```

These commands render the final Kubernetes YAML without applying it.

You can also save the generated output:

```powershell
kubectl kustomize overlays/dev/ > dev-output.yaml
kubectl kustomize overlays/stage/ > stage-output.yaml
kubectl kustomize overlays/prod/ > prod-output.yaml
```

## 12. Deploy to Kubernetes

### A. Create Namespaces

Create the namespaces before deployment:

```powershell
kubectl create namespace development
kubectl create namespace staging
kubectl create namespace production
```

Alternatively, use `kubectl apply --create-namespace` when deploying.

### B. Apply Development Configuration

```powershell
kubectl apply -k overlays/dev/
```

### C. Apply Staging Configuration

```powershell
kubectl apply -k overlays/stage/
```

### D. Apply Production Configuration

```powershell
kubectl apply -k overlays/prod/
```

## 13. Verify Deployments

Check deployments across all namespaces:

```powershell
kubectl get deployments -A
```

Check pods:

```powershell
kubectl get pods -A
```

Check services:

```powershell
kubectl get services -A
```

Check individual environments:

```powershell
kubectl get all -n development
kubectl get all -n staging
kubectl get all -n production
```

Expected replica configuration:

| Environment | Deployment name | Replicas |
|---|---|---:|
| Dev | dev-nginx-deployment | 1 |
| Stage | stage-nginx-deployment | 2 |
| Prod | prod-nginx-deployment | 3 |

Inspect a specific Deployment:

```powershell
kubectl describe deployment dev-nginx-deployment -n development
```

Check the generated image:

```powershell
kubectl get deployment prod-nginx-deployment -n production -o jsonpath="{.spec.template.spec.containers[0].image}"
```

Expected:

```text
nginx:1.28
```

## 14. Update Configurations

One of the major benefits of Kustomize is that you can modify the base or overlay without duplicating the entire Kubernetes manifest.

For example, change the production replica count:

```yaml
spec:
  replicas: 5
```

Preview the changes:

```powershell
kubectl diff -k overlays/prod/
```

Apply the changes:

```powershell
kubectl apply -k overlays/prod/
```

Verify:

```powershell
kubectl get deployments -n production
```

## 15. Delete Resources

Delete the development resources:

```powershell
kubectl delete -k overlays/dev/
```

Delete staging:

```powershell
kubectl delete -k overlays/stage/
```

Delete production:

```powershell
kubectl delete -k overlays/prod/
```

If you want to delete the entire practice cluster:

```powershell
kind delete cluster --name kustomize-lab
```

## 16. Troubleshooting

### Issue 1: Incorrect Relative Path

Error:

```text
accumulating resources:
evalsymlink failure
The system cannot find the file specified
```

Cause:

The overlay references a directory that does not exist at the specified relative path.

Incorrect:

```yaml
resources:
  - ../base-kustomization
```

Correct:

```yaml
resources:
  - ../../base-kustomization
```

Explanation:

```text
Kustomization/
│
├── base-kustomization/
│
└── overlays/
    └── dev/
        └── kustomization.yaml
```

From `dev`, move two directories up to reach the project root, then access `base-kustomization`.

### Issue 2: Missing kustomization.yaml

Error:

```text
no kustomization file found
```

Cause:

The directory does not contain a valid Kustomize configuration file.

Solution:

Create a file named exactly:

```text
kustomization.yaml
```

### Issue 3: Namespace Does Not Exist

Error:

```text
namespaces "development" not found
```

Solution:

```powershell
kubectl create namespace development
```

Alternatively:

```powershell
kubectl apply --create-namespace -k overlays/dev/
```

### Issue 4: Resource Name Mismatch in Patch

Cause:

The patch references a resource name that does not match the resource in the base.

Solution:

Ensure the patch metadata name matches the original resource name:

```yaml
metadata:
  name: nginx-deployment
```

Kustomize applies the name prefix after resolving the base resource and its patches.

### Issue 5: YAML Indentation Errors

Cause:

Incorrect indentation or invalid YAML syntax.

Solution:

Build the configuration to identify errors:

```powershell
kubectl kustomize overlays/dev/
```

Correct the YAML structure and rebuild.

### Issue 6: ImagePullBackOff

Cause:

Kubernetes cannot pull the requested container image.

Possible reasons:
- Invalid image name.
- Incorrect image tag.
- Registry authentication issues.
- Network connectivity problems.

Troubleshoot:

```powershell
kubectl describe pods -n development
```

Check the image:

```powershell
kubectl get deployments -n development -o wide
```

## 17. Useful Kustomize Commands

| Command | Purpose |
|---|---|
| `kubectl kustomize .` | Build current directory |
| `kubectl kustomize overlays/dev/` | Build dev overlay |
| `kubectl apply -k overlays/dev/` | Apply dev configuration |
| `kubectl delete -k overlays/dev/` | Delete dev resources |
| `kubectl diff -k overlays/dev/` | Compare desired and live resources |
| `kubectl get all -n development` | Check development resources |
| `kubectl describe deployment dev-nginx-deployment -n development` | Inspect Deployment |
| `kubectl version --client` | Check client and embedded Kustomize versions |

## 18. Kustomize with Argo CD

Kustomize can be integrated with Argo CD to implement GitOps-based deployments.

Argo CD detects the `kustomization.yaml` file and automatically builds the Kustomize configuration.

Example Argo CD Application:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: nginx-dev
  namespace: argocd
spec:
  project: default

  source:
    repoURL: https://github.com/USERNAME/REPOSITORY.git
    targetRevision: main
    path: kubernetes/Kustomization/overlays/dev

  destination:
    server: https://kubernetes.default.svc
    namespace: development

  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

Replace the repository URL and path with your actual GitHub repository details.

### Explanation

- `repoURL`: GitHub repository containing the Kubernetes manifests.
- `targetRevision`: Git branch, tag, or commit.
- `path`: Location of the Kustomize overlay.
- `destination.server`: Kubernetes API server.
- `destination.namespace`: Target namespace.
- `prune`: Removes resources deleted from Git.
- `selfHeal`: Reconciles manual cluster changes with Git.
- `CreateNamespace`: Automatically creates the destination namespace if it does not exist.

### GitOps Workflow

```text
Developer
    |
    v
Modify Kubernetes YAML
    |
    v
Push Changes to GitHub
    |
    v
Argo CD Detects Changes
    |
    v
Kustomize Builds Manifests
    |
    v
Argo CD Synchronizes Resources
    |
    v
Kubernetes Cluster
```

## 19. Best Practices

1. Keep common configurations in the base directory.
2. Use overlays for environment-specific customizations.
3. Avoid duplicating Kubernetes YAML manifests.
4. Use meaningful resource names and labels.
5. Keep production configurations separate from development.
6. Use specific container image tags instead of relying on `latest`.
7. Never commit real secrets to Git.
8. Run `kubectl kustomize` before applying changes.
9. Use `kubectl diff -k` to review changes before deployment.
10. Use patches for environment-specific modifications.
11. Keep your base configuration as environment-independent as possible.
12. Integrate Kustomize with GitOps tools such as Argo CD or Flux.
13. Store your Kubernetes manifests in Git for version control and auditability.

## 20. Key Takeaways

- Kustomize customizes Kubernetes YAML without traditional templating.
- Base contains shared Kubernetes resources.
- Overlays provide environment-specific configurations.
- Patches modify existing resources.
- Generators create ConfigMaps and Secrets.
- Image transformations allow environment-specific image versions.
- `kubectl apply -k` deploys Kustomize configurations.
- Kustomize works well with GitOps tools such as Argo CD.

**Final takeaway:** Kustomize helps maintain clean, reusable, and environment-specific Kubernetes configurations while keeping the original manifests intact.

---

## Official Documentation and References

- [Kubernetes Kustomize Documentation](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Kustomize GitHub Repository](https://github.com/kubernetes-sigs/kustomize)
- [Kustomize Installation](https://kubectl.docs.kubernetes.io/installation/kustomize/)
- [kind Documentation](https://kind.sigs.k8s.io/)
- [Argo CD Documentation](https://argo-cd.readthedocs.io/en/stable/user-guide/kustomize/)