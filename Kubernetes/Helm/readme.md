# Helm

---

## 1. What is Helm?

Helm is a package manager for Kubernetes. It helps you define, package, install, upgrade, share, and roll back Kubernetes applications.

Without Helm, you may maintain separate YAML files for Deployments, Services, ConfigMaps, Secrets, Ingresses, and other resources. Helm groups related manifests into a **chart** and uses templates and values to make them reusable.

### Important terminology

| Term | Meaning |
|---|---|
| Helm client / CLI | The `helm` command-line tool used to manage charts and releases. |
| Chart | A package containing templates, default values, metadata, and optional dependencies. |
| Release | A deployed instance of a chart in a Kubernetes cluster. |
| Repository | A location from which packaged charts can be discovered and downloaded. |
| `Chart.yaml` | Chart metadata, including its name and version. |
| `values.yaml` | Default configuration values consumed by chart templates. |
| Template | A Kubernetes manifest containing Go-template expressions and Helm functions. |
| OCI registry | A container/artifact registry that can store Helm charts, such as GHCR, ACR, ECR, or Harbor. |
| Revision | A release's deployment-history version, incremented by upgrades. |

### How Helm works

```text
Chart source
    |
    | helm lint / helm template
    v
Chart templates + values
    |
    | helm install / helm upgrade
    v
Kubernetes API
    |
    v
Kubernetes resources
    |
    | helm list / status / history / rollback
    v
Release management
```

Helm renders the chart templates using the selected values and submits the resulting Kubernetes resources to the Kubernetes API. Helm records release information so that you can inspect revisions and perform upgrades or rollbacks.

---

## 2. Prerequisites

You need:

- A Kubernetes cluster (`kind`, Minikube, Docker Desktop Kubernetes, or a managed cluster).
- `kubectl` installed and configured.
- Helm installed.
- A GitHub account if you plan to publish charts to GitHub Container Registry (GHCR).

Check the cluster:

```powershell
kubectl version
kubectl get nodes
kubectl config current-context
```

**Explanation**

- `kubectl version` checks client/server version information.
- `kubectl get nodes` verifies that the cluster is reachable.
- `kubectl config current-context` identifies the cluster your commands target.

> Always verify the Kubernetes context before installing or upgrading a release. A correct Helm command against the wrong cluster can still cause an outage.

---

## 3. Install Helm

### Windows — WinGet

```powershell
winget install Helm.Helm
```

### Windows — Chocolatey

```powershell
choco install kubernetes-helm
```

### macOS — Homebrew

```bash
brew install helm
```

### Linux — package manager or official installation instructions

Use the installation method recommended for your Linux distribution, or follow the official Helm installation guide:
https://helm.sh/docs/intro/install/

### Verify the installation

```powershell
helm version
helm help
helm env
```

| Command | Explanation |
|---|---|
| `helm version` | Displays the installed Helm version and build information. |
| `helm help` | Displays top-level command help. |
| `helm env` | Displays Helm-related environment variables and configuration paths. |

Get help for a particular command:

```powershell
helm install --help
helm upgrade --help
helm repo --help
helm registry --help
```

---

## 4. Connect Helm to a Kubernetes cluster

Helm normally uses the Kubernetes context configured for `kubectl`.

```powershell
kubectl config get-contexts
kubectl config current-context
kubectl config use-context kind-dev
kubectl get nodes
```

- `get-contexts` lists available contexts.
- `current-context` shows the active context.
- `use-context` switches the active context.
- `get nodes` verifies access to the selected cluster.

For a `kind` cluster, the context commonly looks like `kind-<cluster-name>`. Use the exact context displayed by `kubectl config get-contexts`.

---

## 5. Install a chart from a public chart repository

This section uses the Bitnami chart repository as an example. Repository URLs and chart availability can change; check the chart publisher's current documentation if a repository is unavailable.

### Add a repository

```powershell
helm repo add bitnami https://charts.bitnami.com/bitnami
```

This registers the repository locally under the alias `bitnami`. It does not install anything into Kubernetes.

### List configured repositories

```powershell
helm repo list
```

### Update repository indexes

```powershell
helm repo update
```

This refreshes the local metadata used to search for charts and versions.

### Search for a chart

```powershell
helm search repo nginx
helm search repo bitnami/nginx --versions
```

- The first command searches configured repositories for charts matching `nginx`.
- `--versions` lists available chart versions.

### Inspect a chart before installing

```powershell
helm show chart bitnami/nginx
helm show values bitnami/nginx
helm show readme bitnami/nginx
helm show all bitnami/nginx
```

These commands display chart metadata, default values, README content, or all available chart information.

### Install a release

```powershell
helm install web bitnami/nginx --namespace web --create-namespace
```

Explanation:

- `install` creates a Helm release.
- `web` is the release name.
- `bitnami/nginx` is the chart reference.
- `--namespace web` targets the `web` namespace.
- `--create-namespace` creates the namespace if it does not exist.

### Verify the installation

```powershell
helm list --all-namespaces
helm status web --namespace web
kubectl get all -n web
kubectl get pods -n web
```

### Uninstall the release

```powershell
helm uninstall web --namespace web
```

This removes the Kubernetes resources managed by the release and normally removes its release history. Use `--keep-history` if you need to retain the release record.

---

## 6. Create your own Helm chart

Create a working directory and scaffold a chart:

```powershell
mkdir helm-lab
cd helm-lab
helm create demo-app
```

Helm creates a chart directory with a starter structure.

### Typical chart structure

```text
demo-app/
├── .helmignore
├── Chart.yaml
├── values.yaml
├── charts/
├── templates/
│   ├── NOTES.txt
│   ├── _helpers.tpl
│   ├── deployment.yaml
│   ├── hpa.yaml
│   ├── ingress.yaml
│   ├── service.yaml
│   ├── serviceaccount.yaml
│   └── tests/
└── README.md
```

| File / directory | Purpose |
|---|---|
| `Chart.yaml` | Chart name, description, chart version, app version, and dependencies. |
| `values.yaml` | Default values used by templates. |
| `templates/` | Kubernetes resource templates rendered by Helm. |
| `_helpers.tpl` | Reusable named template definitions. |
| `charts/` | Downloaded or packaged chart dependencies. |
| `.helmignore` | Files to exclude when packaging the chart. |
| `templates/NOTES.txt` | Instructions displayed after installation. |

### Inspect chart metadata

```powershell
Get-Content .\demo-app\Chart.yaml
```

Example `Chart.yaml`:

```yaml
apiVersion: v2
name: demo-app
description: A sample application chart
type: application
version: 0.1.0
appVersion: "1.0.0"
```

- `apiVersion: v2` identifies the Helm chart format.
- `name` is the chart name.
- `type` is usually `application`; `library` is used for reusable helper charts.
- `version` is the chart package version. Increase it when publishing a changed chart.
- `appVersion` identifies the application version and is informational to Helm unless templates use it.

### Simplify the starter chart for a learning lab

You can keep the scaffolded chart, or replace its `values.yaml` and templates with a smaller example. The following files are a minimal Deployment and Service example.

`demo-app/values.yaml`:

```yaml
replicaCount: 2

image:
  repository: nginx
  tag: "1.27"
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: 80

resources:
  requests:
    cpu: 100m
    memory: 64Mi
  limits:
    cpu: 500m
    memory: 256Mi
```

`demo-app/templates/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-demo
  labels:
    app.kubernetes.io/name: demo-app
    app.kubernetes.io/instance: {{ .Release.Name }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app.kubernetes.io/instance: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/instance: {{ .Release.Name }}
    spec:
      containers:
        - name: nginx
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          imagePullPolicy: {{ .Values.image.pullPolicy }}
          ports:
            - name: http
              containerPort: 80
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
```

`demo-app/templates/service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-demo
spec:
  type: {{ .Values.service.type }}
  selector:
    app.kubernetes.io/instance: {{ .Release.Name }}
  ports:
    - name: http
      port: {{ .Values.service.port }}
      targetPort: http
      protocol: TCP
```

**Template concepts**

- `.Release.Name` is the release name supplied at install time.
- `.Values.*` reads configuration from `values.yaml` or supplied values files.
- `toYaml` converts a value to YAML.
- `nindent` indents the generated YAML and adds a newline.
- `{{ ... }}` marks a Helm template expression.

> These templates are a learning example. For production charts, add security context, probes, resource configuration, service-account controls, and other settings appropriate to your application.

---

## 7. Validate and render a chart locally

Run these checks before installing or publishing:

```powershell
helm lint .\demo-app
helm template demo .\demo-app
helm template demo .\demo-app --namespace demo
```

| Command | Explanation |
|---|---|
| `helm lint` | Checks the chart for common structural and formatting issues. |
| `helm template` | Renders Kubernetes YAML locally without installing it. |
| `--namespace` | Sets the namespace value used while rendering templates. |

Save rendered manifests for inspection:

```powershell
helm template demo .\demo-app --namespace demo | Out-File -Encoding utf8 .\rendered.yaml
```

Inspect the output:

```powershell
Get-Content .\rendered.yaml
```

Validate rendered manifests against the cluster API:

```powershell
kubectl apply --dry-run=server -f .\rendered.yaml
```

Server-side dry-run asks the API server to validate the resources without persisting them. It requires cluster access and may be affected by admission policies.

---

## 8. Install your local chart

From the directory containing `demo-app`:

```powershell
helm install demo .\demo-app --namespace demo --create-namespace
```

Check the release and resources:

```powershell
helm list -n demo
helm status demo -n demo
helm get values demo -n demo
helm get manifest demo -n demo
kubectl get deploy,svc,pods -n demo
```

### Override values during installation

Using a values file:

```powershell
helm install demo .\demo-app -n demo -f .\demo-app\values.yaml
```

Using command-line values:

```powershell
helm install demo .\demo-app -n demo --set replicaCount=3
```

Using a different image:

```powershell
helm install demo .\demo-app -n demo --set image.repository=nginx --set image.tag=1.27
```

Prefer a version-controlled values file for repeatable environments. Use `--set` for quick tests or small overrides.

### Use environment-specific values files

Example files:

```text
demo-app/
├── values.yaml
├── values-dev.yaml
├── values-test.yaml
└── values-prod.yaml
```

Install with development values:

```powershell
helm install demo .\demo-app -n demo -f .\demo-app\values-dev.yaml
```

Use multiple values files when needed. Later files override earlier files for matching keys:

```powershell
helm install demo .\demo-app -n demo -f .\demo-app\values.yaml -f .\demo-app\values-prod.yaml
```

---

## 9. Upgrade, history, rollback, and uninstall

Change a value or template, then upgrade the existing release:

```powershell
helm upgrade demo .\demo-app --namespace demo --set replicaCount=3
```

Install if it does not already exist:

```powershell
helm upgrade --install demo .\demo-app --namespace demo --create-namespace
```

This is useful in automation because the same command can create or update the release.

### Check release history

```powershell
helm history demo -n demo
```

Each successful upgrade normally creates a new revision.

### Inspect a release

```powershell
helm status demo -n demo
helm get values demo -n demo
helm get values demo -n demo --all
helm get manifest demo -n demo
helm get notes demo -n demo
```

- `helm get values` shows user-supplied values.
- `--all` includes computed values.
- `helm get manifest` shows the rendered resources stored for the release.
- `helm get notes` shows the chart's post-install notes.

### Roll back to an earlier revision

```powershell
helm rollback demo 1 -n demo
```

Replace `1` with the revision shown by `helm history`.

### Uninstall

```powershell
helm uninstall demo -n demo
```

Check whether the namespace still contains resources:

```powershell
kubectl get all -n demo
```

A Helm uninstall does not necessarily delete every resource a chart may have caused to exist. For example, resources deliberately retained with Helm resource policies, some externally managed resources, and persistent data may need separate handling. Review the chart before uninstalling production releases.

---

## 10. Traditional Helm chart repositories (HTTP repositories)

A traditional Helm chart repository is an HTTP server that hosts packaged chart archives (`.tgz`) and an `index.yaml` file.

Typical layout:

```text
helm-repository/
├── index.yaml
├── demo-app-0.1.0.tgz
└── demo-app-0.2.0.tgz
```

### Important distinction

A chart repository is not the same thing as a Git repository:

- A **Git repository** stores source files and history.
- A **Helm chart repository** serves packaged charts and an `index.yaml` over HTTP/HTTPS.
- An **OCI registry** stores chart artifacts using the OCI distribution protocol.

A GitHub repository containing chart source does not automatically become a traditional Helm repository. It needs to publish the packaged charts and a valid `index.yaml` at a reachable URL, for example through GitHub Pages or another static web host.

### Package a chart

From the directory containing `demo-app`:

```powershell
helm lint .\demo-app
helm package .\demo-app
```

This creates an archive such as `demo-app-0.1.0.tgz`.

### Create or update the repository index

```powershell
helm repo index . --url https://YOUR-ORG.github.io/YOUR-CHART-REPO/
```

This creates `index.yaml` for the packaged charts in the current directory. Replace the URL with the actual public URL where the chart files will be hosted.

For a repository containing previous releases, preserve the existing index when generating a new one:

```powershell
helm repo index . --url https://YOUR-ORG.github.io/YOUR-CHART-REPO/ --merge .\index.yaml
```

Do not overwrite your only copy of the existing index before merging it.

### Add and use your hosted repository

```powershell
helm repo add my-charts https://YOUR-ORG.github.io/YOUR-CHART-REPO/
helm repo update
helm search repo my-charts
helm install demo my-charts/demo-app -n demo --create-namespace
```

### Pull a chart archive from a traditional repository

```powershell
helm pull my-charts/demo-app --version 0.1.0
```

Extract the archive:

```powershell
tar -xzf .\demo-app-0.1.0.tgz
```

Pull and extract in one step:

```powershell
helm pull my-charts/demo-app --version 0.1.0 --untar
```

### Remove a repository from the local Helm configuration

```powershell
helm repo remove my-charts
```

This removes the local repository entry; it does not delete the remote repository or its charts.

---

## 11. OCI registries: push and pull Helm charts

OCI registries are commonly used to store both container images and Helm chart artifacts. Examples include:

- GitHub Container Registry (GHCR)
- Azure Container Registry (ACR)
- Amazon Elastic Container Registry (ECR)
- Google Artifact Registry
- Harbor
- Docker Hub (where OCI Helm artifacts are supported)

Unlike traditional HTTP chart repositories, OCI usage does not require `helm repo add` or a repository `index.yaml`.

### OCI naming convention

For example:

```text
oci://ghcr.io/YOUR-ORG/helm-charts/demo-app
```

When pulling or installing, include the chart name at the end of the OCI reference.

When pushing, provide the registry/repository path **without** the chart name or version tag. Helm infers the chart name from `Chart.yaml` and the tag from the chart version.

### Package the chart

```powershell
helm lint .\demo-app
helm package .\demo-app
```

Confirm the generated archive exists:

```powershell
Get-ChildItem .\demo-app-*.tgz
```

### Log in to GHCR

Create a GitHub Personal Access Token (classic) or use an appropriate GitHub Actions token with the permissions required by your organization. For local publishing, the token generally needs package write access; pulling private packages requires package read access.

Do not commit tokens or passwords to Git.

PowerShell login example:

```powershell
$env:CR_PAT = Read-Host "Enter GitHub token"
$env:CR_PAT | helm registry login ghcr.io --username YOUR-GITHUB-USERNAME --password-stdin
Remove-Item Env:CR_PAT
```

Replace `YOUR-GITHUB-USERNAME`. The registry login host is `ghcr.io` only; do not include `https://` or a repository path.

### Push a chart to GHCR

```powershell
helm push .\demo-app-0.1.0.tgz oci://ghcr.io/YOUR-ORG/helm-charts
```

For a chart named `demo-app` with chart version `0.1.0`, Helm publishes a reference similar to:

```text
ghcr.io/YOUR-ORG/helm-charts/demo-app:0.1.0
```

The push destination deliberately omits `/demo-app` and `:0.1.0`; Helm infers both from the packaged chart.

### Pull a chart from GHCR

```powershell
helm pull oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0
```

Pull and extract:

```powershell
helm pull oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0 --untar
```

### Inspect a chart in GHCR

```powershell
helm show chart oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0
helm show values oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0
```

### Install directly from GHCR

```powershell
helm install demo oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0 -n demo --create-namespace
```

### Upgrade from a newer chart version

```powershell
helm upgrade demo oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.2.0 -n demo
```

### Log out

```powershell
helm registry logout ghcr.io
```

### OCI command summary

| Task | Command |
|---|---|
| Log in | `helm registry login ghcr.io` |
| Package | `helm package ./demo-app` |
| Push | `helm push demo-app-0.1.0.tgz oci://ghcr.io/ORG/helm-charts` |
| Pull | `helm pull oci://ghcr.io/ORG/helm-charts/demo-app --version 0.1.0` |
| Show chart | `helm show chart oci://ghcr.io/ORG/helm-charts/demo-app --version 0.1.0` |
| Install | `helm install demo oci://ghcr.io/ORG/helm-charts/demo-app --version 0.1.0` |
| Upgrade | `helm upgrade demo oci://ghcr.io/ORG/helm-charts/demo-app --version 0.2.0` |
| Log out | `helm registry logout ghcr.io` |

> OCI chart support is built into modern Helm releases. You do not need to enable the old experimental OCI environment variable on supported versions.

---

## 12. GitHub: source repository versus chart artifact repository

A practical GitHub workflow can use one repository for chart source and a registry for published chart packages.

Example source repository:

```text
helm-demo/
├── charts/
│   └── demo-app/
│       ├── Chart.yaml
│       ├── values.yaml
│       └── templates/
├── .github/
│   └── workflows/
│       └── publish-helm-chart.yml
└── README.md
```

Recommended separation:

| Location | What it stores |
|---|---|
| GitHub repository | Chart source, templates, values, documentation, workflow files. |
| GHCR | Versioned packaged Helm chart artifacts. |
| Kubernetes cluster | Installed Helm releases and the Kubernetes resources they manage. |

### Clone the source repository

```powershell
git clone https://github.com/YOUR-ORG/helm-demo.git
cd helm-demo
```

### Commit and push chart source

```powershell
git status
git add .
git commit -m "Add demo Helm chart"
git push origin main
```

### Pull the latest source changes

```powershell
git pull origin main
```

These are Git operations on the source repository. They are not the same as `helm pull` and `helm push`, which transfer chart packages to and from a chart repository or OCI registry.

### Publish with GitHub Actions

Create `.github/workflows/publish-helm-chart.yml`:

```yaml
name: Publish Helm chart

on:
  push:
    branches:
      - main
    paths:
      - "charts/demo-app/**"
      - ".github/workflows/publish-helm-chart.yml"
  workflow_dispatch:

permissions:
  contents: read
  packages: write

jobs:
  publish:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout source
        uses: actions/checkout@v4

      - name: Set up Helm
        uses: azure/setup-helm@v4

      - name: Lint chart
        run: helm lint ./charts/demo-app

      - name: Package chart
        run: helm package ./charts/demo-app --destination ./dist

      - name: Log in to GHCR
        run: |
          echo "${{ secrets.GITHUB_TOKEN }}" | helm registry login ghcr.io \
            --username "${{ github.actor }}" \
            --password-stdin

      - name: Push chart
        run: |
          helm push ./dist/*.tgz oci://ghcr.io/${{ github.repository_owner }}/helm-charts
```

**How this workflow works**

1. A push to `main` that changes the chart directory, or a manual workflow dispatch, starts the workflow.
2. GitHub Actions checks out the source repository.
3. Helm is installed on the runner.
4. `helm lint` validates the chart.
5. `helm package` creates a versioned `.tgz` archive.
6. The workflow authenticates to GHCR using the short-lived `GITHUB_TOKEN`.
7. `helm push` publishes the package to the organization's `helm-charts` OCI path.

**Important publishing notes**

- `Chart.yaml` must contain the version you intend to publish.
- Increment `version` for each new chart package. Do not try to reuse a version for changed chart content.
- `GITHUB_TOKEN` is provided by GitHub Actions; do not create a plaintext token in the workflow.
- The workflow's `packages: write` permission is required to publish packages.
- Organization policies may restrict package creation or access. Confirm the package visibility and permissions after the first run.
- For production, consider pinning third-party Actions to reviewed commit SHAs and adding chart tests and security checks.

### Consume the chart from another machine or pipeline

Authenticate if the package is private, then:

```powershell
helm registry login ghcr.io --username YOUR-GITHUB-USERNAME
helm pull oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0
```

Or install directly:

```powershell
helm install demo oci://ghcr.io/YOUR-ORG/helm-charts/demo-app --version 0.1.0 -n demo --create-namespace
```

---

## 13. Chart dependencies

A chart can depend on other charts. Dependencies are declared in `Chart.yaml`.

Example:

```yaml
apiVersion: v2
name: parent-app
description: Example chart with a dependency
type: application
version: 0.1.0
appVersion: "1.0.0"

dependencies:
  - name: redis
    version: "20.6.0"
    repository: "https://charts.bitnami.com/bitnami"
```

Download dependencies:

```powershell
helm dependency update .\parent-app
```

Build dependencies from the lock file:

```powershell
helm dependency build .\parent-app
```

List dependency information:

```powershell
helm dependency list .\parent-app
```

Package the parent chart after dependencies are resolved:

```powershell
helm package .\parent-app
```

For OCI-hosted dependencies, the dependency repository is an OCI reference without the chart basename. Check the dependency publisher's current version and repository instructions before pinning it.

---

## 14. Useful Helm commands reference

### General

```powershell
helm version
helm help
helm env
helm list --all-namespaces
helm list -A
```

### Repository management (traditional HTTP repositories)

```powershell
helm repo add REPO_NAME REPO_URL
helm repo list
helm repo update
helm repo remove REPO_NAME
helm search repo KEYWORD
helm search repo CHART --versions
```

### Chart development

```powershell
helm create CHART_NAME
helm lint PATH_TO_CHART
helm template RELEASE_NAME PATH_TO_CHART
helm show chart CHART_REFERENCE
helm show values CHART_REFERENCE
helm package PATH_TO_CHART
helm dependency update PATH_TO_CHART
helm dependency build PATH_TO_CHART
helm dependency list PATH_TO_CHART
```

### Release management

```powershell
helm install RELEASE_NAME CHART
helm upgrade RELEASE_NAME CHART
helm upgrade --install RELEASE_NAME CHART
helm list -n NAMESPACE
helm status RELEASE_NAME -n NAMESPACE
helm history RELEASE_NAME -n NAMESPACE
helm get values RELEASE_NAME -n NAMESPACE
helm get manifest RELEASE_NAME -n NAMESPACE
helm rollback RELEASE_NAME REVISION -n NAMESPACE
helm uninstall RELEASE_NAME -n NAMESPACE
```

### OCI registry

```powershell
helm registry login REGISTRY_HOST
helm registry logout REGISTRY_HOST
helm push CHART_ARCHIVE.tgz oci://REGISTRY_HOST/REPOSITORY_PATH
helm pull oci://REGISTRY_HOST/REPOSITORY_PATH/CHART_NAME --version CHART_VERSION
helm show all oci://REGISTRY_HOST/REPOSITORY_PATH/CHART_NAME --version CHART_VERSION
```

Replace uppercase placeholders with actual values. For OCI `push`, omit the chart name and version from the destination path; for `pull`, `show`, `install`, and `upgrade`, include the chart name.

---

## 15. Troubleshooting

### Error: `helm` is not recognized

Check installation and PATH:

```powershell
Get-Command helm
helm version
```

If the executable is not found, reopen the terminal after installation or repair the PATH configuration.

### Error: Kubernetes cluster is unreachable

```powershell
kubectl config current-context
kubectl get nodes
helm list -A
```

Confirm that the cluster is running and that your current Kubernetes context is correct.

### Error: release name already exists

```powershell
helm list -A
helm status RELEASE_NAME -n NAMESPACE
```

Use `helm upgrade` for an existing release, or choose a different release name. Do not uninstall a release blindly in a shared or production cluster.

### Error: chart not found

For traditional repositories:

```powershell
helm repo list
helm repo update
helm search repo CHART_NAME
```

Check the repository URL, alias, chart name, and chart version.

For OCI charts, check the registry path, package visibility, authentication, and version:

```powershell
helm registry login ghcr.io
helm show chart oci://ghcr.io/ORG/helm-charts/CHART_NAME --version CHART_VERSION
```

### Error: unauthorized when pushing or pulling from GHCR

Check:

- You logged in to `ghcr.io`, not a URL containing a scheme or path.
- The token or workflow identity has the required package permissions.
- The package exists and its visibility/access policy permits the operation.
- GitHub Actions has `packages: write` for publishing.
- The organization allows the workflow to publish packages.

### Error: chart version already exists

Increase `version` in `Chart.yaml`, lint and package again, then push the new archive. Treat published chart versions as immutable.

### Error: YAML parsing or template error

```powershell
helm lint .\demo-app
helm template demo .\demo-app --debug
```

Inspect indentation, quotes, template expressions, and values. Render locally before applying changes to a cluster.

---

## 16. Recommended workflow for real projects

Use this sequence for each chart change:

```text
1. Edit Chart.yaml, values.yaml, and templates
2. helm lint ./charts/demo-app
3. helm template demo ./charts/demo-app
4. Validate rendered manifests
5. Test install/upgrade in a development cluster
6. Run application and Kubernetes tests
7. Increment Chart.yaml version
8. Commit and push chart source to GitHub
9. Package and publish chart to OCI registry
10. Pull/install the exact published version in a test environment
11. Promote the same version to staging/production
```

Example local validation and test commands:

```powershell
helm lint .\charts\demo-app
helm template demo .\charts\demo-app -n demo | Out-File -Encoding utf8 .\rendered.yaml
kubectl apply --dry-run=server -f .\rendered.yaml
helm upgrade --install demo .\charts\demo-app -n demo --create-namespace
helm status demo -n demo
kubectl get pods,svc,deploy -n demo
```

For a production pipeline, add automated chart tests, security scanning, image-signature verification where appropriate, environment approvals, and a controlled promotion strategy.

---

## 17. Helm vs Git vs OCI: remember the difference

| Operation | Tool | What moves |
|---|---|---|
| Clone source | `git clone` | Git repository to local machine |
| Get source updates | `git pull` | New Git commits into local source |
| Send source changes | `git push` | Local Git commits to remote Git repository |
| Package chart | `helm package` | Chart directory into `.tgz` archive |
| Publish chart | `helm push` | Packaged chart to OCI registry |
| Download chart | `helm pull` | Chart package from repository/registry |
| Deploy chart | `helm install` | Chart rendered into Kubernetes resources |
| Update deployment | `helm upgrade` | New release revision/resources |
| Restore deployment | `helm rollback` | Earlier release revision |

**Key point:** `git push` does not publish a Helm chart to GHCR. `helm push` does not push your source code to GitHub. They serve different purposes.

---

## 18. Official documentation

- Helm documentation: https://helm.sh/docs/
- Helm installation: https://helm.sh/docs/intro/install/
- Helm quickstart: https://helm.sh/docs/intro/quickstart/
- Helm chart structure: https://helm.sh/docs/topics/charts/
- Helm chart repositories: https://helm.sh/docs/topics/chart_repository/
- OCI registries: https://helm.sh/docs/topics/registries/
- Helm command reference: https://helm.sh/docs/helm/

---

**goal:** maintain Helm chart source in GitHub, validate and package it, publish immutable chart versions to an OCI registry, and deploy a selected version to Kubernetes.
