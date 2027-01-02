# Helm

A practical guide to Helm on Kubernetes, covering installation, chart
development, values, releases, packaging, GHCR/OCI publishing, GitHub
Actions automation, and traditional HTTP chart repositories.

> **Lab environment:** Windows PowerShell, Git, `kubectl`, Helm, and a
> local Kubernetes cluster such as kind or Minikube.
>
> **Repository:** `SaiHarishVC/DevOps`\
> **Chart source:** `Kubernetes/Helm/demo-app`\
> **OCI chart reference:** `oci://ghcr.io/saiharishvc/demo-app`

Replace these example paths and names if your repository differs.

## Contents

1.  [Helm overview](#1-helm-overview)
2.  [Prerequisites and installation](#2-prerequisites-and-installation)
3.  [Connect to Kubernetes](#3-connect-to-kubernetes)
4.  [Chart repositories](#4-chart-repositories)
5.  [Create a chart](#5-create-a-chart)
6.  [Validate and render](#6-validate-and-render)
7.  [Install and configure releases](#7-install-and-configure-releases)
8.  [Environment-specific values](#8-environment-specific-values)
9.  [Upgrade, history, rollback,
    uninstall](#9-upgrade-history-rollback-uninstall)
10. [Package a chart](#10-package-a-chart)
11. [Publish and consume with
    GHCR/OCI](#11-publish-and-consume-with-ghcroci)
12. [Automate publishing with GitHub
    Actions](#12-automate-publishing-with-github-actions)
13. [Traditional HTTP repository with GitHub
    Pages](#13-traditional-http-repository-with-github-pages)
14. [Chart dependencies](#14-chart-dependencies)
15. [Command reference](#15-command-reference)
16. [Troubleshooting](#16-troubleshooting)
17. [Recommended workflow](#17-recommended-workflow)
18. [Git, Helm, and OCI differences](#18-git-helm-and-oci-differences)
19. [Official documentation](#19-official-documentation)

------------------------------------------------------------------------

## 1. Helm overview

Helm is a package manager for Kubernetes. It helps define, package,
install, upgrade, share, and roll back Kubernetes applications.

  -----------------------------------------------------------------------
  Term                                Meaning
  ----------------------------------- -----------------------------------
  Chart                               Package containing metadata,
                                      default values, templates, and
                                      optional dependencies.

  Release                             An installed instance of a chart.

  Repository                          A location from which packaged
                                      charts can be discovered and
                                      downloaded.

  `Chart.yaml`                        Chart metadata, including name and
                                      version.

  `values.yaml`                       Default configuration values
                                      consumed by templates.

  Template                            Kubernetes manifest containing
                                      Go-template expressions and Helm
                                      functions.

  OCI registry                        Artifact registry that can store
                                      Helm charts, such as GHCR, ACR,
                                      ECR, or Harbor.

  Revision                            A release-history version,
                                      incremented by upgrades and
                                      rollbacks.
  -----------------------------------------------------------------------

Helm renders templates using values and submits the resulting Kubernetes
resources to the Kubernetes API. It records release information so that
revisions can be inspected and rolled back.

## 2. Prerequisites and installation

You need: - A Kubernetes cluster (kind, Minikube, Docker Desktop
Kubernetes, or managed Kubernetes). - `kubectl` installed and
configured. - Helm installed. - Git installed. - A GitHub account for
GHCR publishing.

Check your cluster:

``` powershell
kubectl version
kubectl get nodes
kubectl config current-context
```

Install Helm on Windows:

``` powershell
winget install Helm.Helm
```

Alternatively:

``` powershell
choco install kubernetes-helm
```

Verify:

``` powershell
helm version
helm help
helm env
```

Official installation guide: https://helm.sh/docs/intro/install/

## 3. Connect to Kubernetes

Helm normally uses the Kubernetes context configured for `kubectl`.

``` powershell
kubectl config get-contexts
kubectl config current-context
kubectl config use-context kind-dev
kubectl get nodes
```

Use the exact context shown by `kubectl config get-contexts`. For kind,
contexts commonly look like `kind-<cluster-name>`.

> Always verify the current context before installing or upgrading a
> release.

## 4. Chart repositories

A traditional chart repository is an HTTP/HTTPS endpoint containing
packaged charts and an `index.yaml`.

Add a repository:

``` powershell
helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo list
helm repo update
```

Search:

``` powershell
helm search repo nginx
helm search repo bitnami/nginx --versions
```

Inspect before installing:

``` powershell
helm show chart bitnami/nginx
helm show values bitnami/nginx
helm show readme bitnami/nginx
helm show all bitnami/nginx
```

Install and verify:

``` powershell
helm install web bitnami/nginx -n web --create-namespace
helm list -A
helm status web -n web
kubectl get all -n web
```

Uninstall:

``` powershell
helm uninstall web -n web
```

Repository aliases are local Helm configuration. `helm repo add` does
not install a chart into Kubernetes.

## 5. Create a chart

From your Helm working directory:

``` powershell
helm create demo-app
```

Your project chart is stored at:

``` text
DevOps/
└── Kubernetes/
    └── Helm/
        └── demo-app/
            ├── Chart.yaml
            ├── values.yaml
            ├── values-dev.yaml
            ├── values-prod.yaml
            ├── charts/
            └── templates/
                ├── NOTES.txt
                ├── _helpers.tpl
                ├── deployment.yaml
                └── service.yaml
```

  -----------------------------------------------------------------------
  File / directory                    Purpose
  ----------------------------------- -----------------------------------
  `Chart.yaml`                        Chart name, description, chart
                                      version, app version, dependencies.

  `values.yaml`                       Default configuration.

  `values-dev.yaml` /                 Environment-specific overrides.
  `values-prod.yaml`                  

  `templates/`                        Kubernetes resource templates.

  `_helpers.tpl`                      Reusable named template
                                      definitions.

  `charts/`                           Chart dependencies.

  `.helmignore`                       Files excluded when packaging.

  `NOTES.txt`                         Post-install instructions displayed
                                      by Helm.
  -----------------------------------------------------------------------

Example `Chart.yaml`:

``` yaml
apiVersion: v2
name: demo-app
description: A sample application chart
type: application
version: 0.1.0
appVersion: "1.0.0"
```

-   `version` is the Helm chart package version. Increase it for each
    changed chart publication.
-   `appVersion` identifies the application version; it does not
    automatically change the chart version.

Example `values.yaml`:

``` yaml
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

Example `templates/deployment.yaml`:

``` yaml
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

Example `templates/service.yaml`:

``` yaml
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

Template concepts: - `.Release.Name` is the release name supplied at
install time. - `.Values.*` reads chart values. - `toYaml` converts a
value to YAML. - `nindent` adds a newline and indentation. - `{{ ... }}`
marks a Helm template expression.

**Starter chart warning:** If you replace the generated `values.yaml`
with a minimal file, inspect all generated templates and `NOTES.txt`.
Remove unused templates or restore the values they expect. Otherwise,
`helm lint` can report nil-pointer errors such as
`.Values.serviceAccount.create` or `.Values.httpRoute.enabled`.

## 6. Validate and render

Run from `Kubernetes/Helm`:

``` powershell
helm lint .\demo-app
helm template demo .\demo-app
helm template demo .\demo-app -n demo
```

Save rendered YAML:

``` powershell
helm template demo .\demo-app -n demo | Out-File -Encoding utf8 .\rendered.yaml
Get-Content .\rendered.yaml
```

Validate against the Kubernetes API without creating resources:

``` powershell
kubectl apply --dry-run=server -f .\rendered.yaml
```

`helm lint` checks common chart issues. `helm template` renders
manifests locally. Server-side dry-run asks the API server to validate
them.

## 7. Install and configure releases

Install the local chart:

``` powershell
helm install demo .\demo-app -n demo --create-namespace
```

Inspect the release and resources:

``` powershell
helm list -n demo
helm status demo -n demo
helm get values demo -n demo
helm get manifest demo -n demo
kubectl get deploy,svc,pods -n demo
```

Override a value:

``` powershell
helm install demo .\demo-app -n demo --set replicaCount=3
```

Use a values file:

``` powershell
helm install demo .\demo-app -n demo -f .\demo-app\values.yaml
```

## 8. Environment-specific values

Creating environment values files does not automatically make Helm use
them. Supply the file with `-f`.

Example `values-dev.yaml`:

``` yaml
replicaCount: 1
image:
  repository: nginx
  tag: "1.27"
  pullPolicy: IfNotPresent
service:
  type: NodePort
  port: 80
```

Example `values-prod.yaml`:

``` yaml
replicaCount: 3
image:
  repository: nginx
  tag: "1.27"
  pullPolicy: IfNotPresent
service:
  type: ClusterIP
  port: 80
```

Install separate releases (run from `Kubernetes/Helm`):

``` powershell
helm install demo-dev .\demo-app -n dev --create-namespace -f .\demo-app\values-dev.yaml
helm install demo-prod .\demo-app -n prod --create-namespace -f .\demo-app\values-prod.yaml
```

Verify:

``` powershell
helm list -A
kubectl get all -n dev
kubectl get all -n prod
helm get values demo-dev -n dev
helm get values demo-prod -n prod
```

Upgrade:

``` powershell
helm upgrade demo-dev .\demo-app -n dev -f .\demo-app\values-dev.yaml
helm upgrade demo-prod .\demo-app -n prod -f .\demo-app\values-prod.yaml
```

### Values precedence

1.  Chart defaults in `values.yaml`.
2.  Values files passed with `-f` (later files override earlier files).
3.  Values passed with `--set` (override matching values from files).

Example:

``` powershell
helm upgrade demo-dev .\demo-app -n dev -f .\demo-app\values-dev.yaml --set replicaCount=2
```

Inspect supplied values and computed values:

``` powershell
helm get values demo-dev -n dev
helm get values demo-dev -n dev --all
```

## 9. Upgrade, history, rollback, uninstall

Upgrade an existing release:

``` powershell
helm upgrade demo .\demo-app -n demo --set replicaCount=3
```

Install if absent, otherwise upgrade:

``` powershell
helm upgrade --install demo .\demo-app -n demo --create-namespace
```

View history:

``` powershell
helm history demo -n demo
```

Inspect:

``` powershell
helm status demo -n demo
helm get values demo -n demo
helm get values demo -n demo --all
helm get manifest demo -n demo
helm get notes demo -n demo
```

Rollback to revision 1 (replace with a revision from your history):

``` powershell
helm rollback demo 1 -n demo
```

A rollback creates a new revision that restores the selected earlier
configuration.

Uninstall:

``` powershell
helm uninstall demo -n demo
kubectl get all -n demo
```

Review chart resource-retention behavior before uninstalling production
releases.

## 10. Package a chart

From `Kubernetes/Helm`:

``` powershell
helm lint .\demo-app
helm package .\demo-app
```

This creates an archive such as `demo-app-0.1.0.tgz`.

Package to a specific directory:

``` powershell
New-Item -ItemType Directory -Force -Path .\dist
helm package .\demo-app --destination .\dist
```

The chart name and version are taken from `Chart.yaml`.

## 11. Publish and consume with GHCR/OCI

OCI registries store Helm chart artifacts. Examples include GHCR, ACR,
ECR, Google Artifact Registry, and Harbor.

OCI charts do not require `helm repo add` or `index.yaml`.

### This lab's GHCR reference

``` text
oci://ghcr.io/saiharishvc/demo-app
```

The OCI push destination omits the chart name and version. Helm infers
those from `Chart.yaml`.

### Create a token for local publishing

For local PowerShell publishing, create a GitHub Personal Access Token
(classic) with: - `write:packages` to publish. - `read:packages` to
download private packages.

Keep the token private. Never commit it or paste it into source files.

### Log in from Windows PowerShell

``` powershell
$secureToken = Read-Host "Enter GitHub token" -AsSecureString
$env:CR_PAT = [System.Net.NetworkCredential]::new("", $secureToken).Password

$env:CR_PAT | helm registry login ghcr.io --username YOUR-GITHUB-USERNAME --password-stdin

Remove-Item Env:CR_PAT
Remove-Variable secureToken
```

Replace `YOUR-GITHUB-USERNAME`. Expected output:

``` text
Login Succeeded
```

### Package and push

``` powershell
helm lint .\demo-app
helm package .\demo-app
helm push .\demo-app-0.1.0.tgz oci://ghcr.io/saiharishvc
```

The resulting package reference is:

``` text
ghcr.io/saiharishvc/demo-app:0.1.0
```

OCI repository names must be lowercase. Do not append `/demo-app` or
`:0.1.0` to the push destination.

### Inspect, pull, and install

``` powershell
helm show chart oci://ghcr.io/saiharishvc/demo-app --version 0.1.0
helm show values oci://ghcr.io/saiharishvc/demo-app --version 0.1.0

helm pull oci://ghcr.io/saiharishvc/demo-app --version 0.1.0
```

Install directly from GHCR:

``` powershell
helm install demo-oci oci://ghcr.io/saiharishvc/demo-app --version 0.1.0 -n ghcr-demo --create-namespace
```

Verify:

``` powershell
helm list -n ghcr-demo
kubectl get all -n ghcr-demo
```

### Publish a new version and upgrade

Increment `version` in `Chart.yaml`, for example from `0.1.0` to
`0.2.0`. Then:

``` powershell
helm package .\demo-app
helm push .\demo-app-0.2.0.tgz oci://ghcr.io/saiharishvc
```

Upgrade:

``` powershell
helm upgrade demo-oci oci://ghcr.io/saiharishvc/demo-app --version 0.2.0 -n ghcr-demo
helm history demo-oci -n ghcr-demo
```

Treat published chart versions as immutable. Publish changed content
under a new version.

Log out:

``` powershell
helm registry logout ghcr.io
```

## 12. Automate publishing with GitHub Actions

GitHub Actions can lint, package, authenticate, and publish your Helm
chart when chart source changes are pushed to `main`.

### Correct repository layout

The workflow must be in `.github/workflows` at the **Git repository
root**, not inside `Kubernetes/Helm`.

``` text
DevOps/
├── .github/
│   └── workflows/
│       └── publish-helm-chart.yml
└── Kubernetes/
    └── Helm/
        └── demo-app/
            ├── Chart.yaml
            ├── values.yaml
            ├── values-dev.yaml
            ├── values-prod.yaml
            └── templates/
```

From `Kubernetes/Helm`, create the correct workflow directory:

``` powershell
New-Item -ItemType Directory -Force -Path ..\..\.github\workflows
```

Confirm the repository root:

``` powershell
git rev-parse --show-toplevel
```

### Workflow file

Create `DevOps/.github/workflows/publish-helm-chart.yml`:

``` yaml
name: Publish Helm Chart

on:
  push:
    branches:
      - main
    paths:
      - "Kubernetes/Helm/demo-app/**"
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
        run: helm lint ./Kubernetes/Helm/demo-app

      - name: Package chart
        run: |
          mkdir -p ./dist
          helm package ./Kubernetes/Helm/demo-app --destination ./dist

      - name: Log in to GHCR
        env:
          CR_PAT: ${{ secrets.GITHUB_TOKEN }}
          GH_USERNAME: ${{ github.actor }}
        run: |
          echo "$CR_PAT" | helm registry login ghcr.io \
            --username "$GH_USERNAME" \
            --password-stdin

      - name: Push chart
        env:
          GH_OWNER: ${{ github.repository_owner }}
        run: |
          OWNER=$(echo "$GH_OWNER" | tr '[:upper:]' '[:lower:]')
          helm push ./dist/*.tgz oci://ghcr.io/$OWNER
```

### What the workflow does

  Section               Purpose
  --------------------- -----------------------------------------------------
  `on.push`             Runs on matching pushes to `main`.
  `paths`               Limits automatic runs to chart or workflow changes.
  `workflow_dispatch`   Allows manual execution from the Actions tab.
  `permissions`         Grants repository read and package write access.
  Checkout              Downloads the source repository onto the runner.
  Set up Helm           Installs Helm on the runner.
  Lint                  Checks chart structure and templates.
  Package               Creates the versioned `.tgz` archive.
  Log in                Authenticates to GHCR using `GITHUB_TOKEN`.
  Push                  Publishes the archive to GHCR.

`GITHUB_TOKEN` is provided by GitHub Actions. A manually created PAT is
not needed for this workflow when repository/package permissions are
correctly configured.

### GHCR package access and 403 errors

If publishing returns `403 Forbidden`, check the package's Actions
access:

1.  Open the GitHub profile's **Packages** section.
2.  Select the `demo-app` package.
3.  Open **Package settings**.
4.  Find **Manage Actions access**.
5.  Add the `SaiHarishVC/DevOps` repository.
6.  Grant **Write** access.
7.  Rerun the failed workflow.

Also verify that the workflow has `packages: write` and that
organization policies allow package publishing.

### Commit and push the workflow

Run from the Git repository root:

``` powershell
git add .github/workflows/publish-helm-chart.yml
git add Kubernetes/Helm/demo-app
git commit -m "Add GitHub Actions workflow for Helm chart publishing"
git push origin main
```

### Run and inspect it

1.  Open the `DevOps` repository on GitHub.
2.  Select **Actions**.
3.  Select **Publish Helm Chart**.
4.  Open the run and inspect each step.
5.  Use **Run workflow** to start it manually when needed.

### Publish future versions

Increment `version` in `Kubernetes/Helm/demo-app/Chart.yaml` before
publishing changed chart content. The workflow publishes the version in
`Chart.yaml`; it does not increment it automatically.

For production: - Pin third-party Actions to reviewed commit SHAs. - Add
chart tests and rendered-manifest validation. - Scan images and chart
dependencies. - Add approvals and controlled promotion.

## 13. Traditional HTTP chart repository with GitHub Pages

This is a different publishing model from GHCR. A traditional Helm
repository serves `.tgz` archives and an `index.yaml` file over
HTTP/HTTPS. GitHub source hosting alone does not automatically create
this repository. GitHub Pages can host the static files.

### GHCR versus HTTP repository

  GHCR / OCI                   Traditional HTTP repository
  ---------------------------- -------------------------------------------
  Stores OCI chart artifacts   Stores `.tgz` archives and `index.yaml`
  Uses `helm push`             Uses `helm package` and `helm repo index`
  Uses an `oci://` reference   Uses `helm repo add`
  Does not need `index.yaml`   Requires `index.yaml`

### Directory layout

For this repository, keep the chart source in `Kubernetes/Helm/demo-app`
and publish repository files from `docs/helm-charts`:

``` text
DevOps/
├── docs/
│   └── helm-charts/
│       ├── demo-app-0.1.0.tgz
│       └── index.yaml
└── Kubernetes/
    └── Helm/
        └── demo-app/
```

From `Kubernetes/Helm`, create the destination:

``` powershell
New-Item -ItemType Directory -Force -Path ..\..\docs\helm-charts
```

Package the chart:

``` powershell
helm lint .\demo-app
helm package .\demo-app --destination ..\..\docs\helm-charts
```

### Generate index.yaml

The GitHub Pages base URL for this example repository is:

``` text
https://saiharishvc.github.io/DevOps/helm-charts/
```

Generate the index:

``` powershell
helm repo index ..\..\docs\helm-charts --url https://saiharishvc.github.io/DevOps/helm-charts/
```

Inspect:

``` powershell
Get-ChildItem ..\..\docs\helm-charts
Get-Content ..\..\docs\helm-charts\index.yaml
```

The directory must contain both the chart archive and `index.yaml`.

### Enable GitHub Pages

1.  Open the `DevOps` repository.
2.  Go to **Settings → Pages**.
3.  Under **Build and deployment**, choose **Deploy from a branch**.
4.  Select branch `main`.
5.  Select folder `/docs`.
6.  Save and wait for the Pages deployment.

The expected index URL is:

https://saiharishvc.github.io/DevOps/helm-charts/index.yaml

If it returns 404, verify the Pages deployment and that
`docs/helm-charts/index.yaml` exists on `main`.

### Commit and push

From `Kubernetes/Helm`:

``` powershell
git add ..\..\docs\helm-charts
git commit -m "Publish traditional Helm chart repository"
git push origin main
```

### Consume the repository

``` powershell
helm repo add my-charts https://saiharishvc.github.io/DevOps/helm-charts/
helm repo update
helm search repo my-charts
helm search repo my-charts --versions
```

Pull:

``` powershell
helm pull my-charts/demo-app --version 0.1.0
```

Install:

``` powershell
helm install demo-http my-charts/demo-app -n http-demo --create-namespace --version 0.1.0
```

Verify:

``` powershell
helm list -n http-demo
kubectl get all -n http-demo
```

### Publish a later version and merge the index

Increment `version` in `Chart.yaml`, for example to `0.2.0`, then
package:

``` powershell
helm package .\demo-app --destination ..\..\docs\helm-charts
```

Merge the existing index so previous versions remain discoverable:

``` powershell
helm repo index ..\..\docs\helm-charts `
  --url https://saiharishvc.github.io/DevOps/helm-charts/ `
  --merge ..\..\docs\helm-charts\index.yaml
```

Commit and push:

``` powershell
git add ..\..\docs\helm-charts
git add .\demo-app\Chart.yaml
git commit -m "Publish Helm chart version 0.2.0"
git push origin main
```

After Pages redeploys:

``` powershell
helm repo update
helm search repo my-charts --versions
helm upgrade demo-http my-charts/demo-app --version 0.2.0 -n http-demo
```

Remove the local repository entry:

``` powershell
helm repo remove my-charts
```

This removes only the local Helm configuration. It does not delete the
hosted repository.

> GitHub Pages is suitable for public chart archives. Do not use it to
> distribute private charts or secrets.

## 14. Chart dependencies

Dependencies are declared in `Chart.yaml`.

Example:

``` yaml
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

Manage dependencies:

``` powershell
helm dependency update .\parent-app
helm dependency build .\parent-app
helm dependency list .\parent-app
helm package .\parent-app
```

Use the dependency publisher's documented repository and version. For
OCI-hosted dependencies, follow its OCI reference format.

## 15. Command reference

### General

``` powershell
helm version
helm help
helm env
helm list -A
```

### Traditional repositories

``` powershell
helm repo add REPO_NAME REPO_URL
helm repo list
helm repo update
helm repo remove REPO_NAME
helm search repo KEYWORD
helm search repo CHART --versions
```

### Chart development

``` powershell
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

``` powershell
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

### OCI

``` powershell
helm registry login REGISTRY_HOST
helm registry logout REGISTRY_HOST
helm push CHART_ARCHIVE.tgz oci://REGISTRY_HOST/REPOSITORY_PATH
helm pull oci://REGISTRY_HOST/REPOSITORY_PATH/CHART_NAME --version CHART_VERSION
helm show all oci://REGISTRY_HOST/REPOSITORY_PATH/CHART_NAME --version CHART_VERSION
```

For OCI push, omit the chart name and version from the destination. For
pull, show, install, and upgrade, include the chart name.

## 16. Troubleshooting

### `helm` is not recognized

``` powershell
Get-Command helm
helm version
```

Reopen the terminal after installation or repair PATH.

### Kubernetes cluster is unreachable

``` powershell
kubectl config current-context
kubectl get nodes
helm list -A
```

Confirm the cluster is running and the correct context is selected.

### Release name already exists

``` powershell
helm list -A
helm status RELEASE_NAME -n NAMESPACE
```

Use `helm upgrade` for an existing release or choose another release
name.

### `helm lint` reports a nil pointer

This often happens when a generated starter template refers to a value
removed from `values.yaml`, for example `.Values.serviceAccount.create`
or `.Values.httpRoute.enabled`.

Either restore the expected values or remove unused generated templates
and update `NOTES.txt`. Then run:

``` powershell
helm lint .\demo-app
helm template demo .\demo-app --debug
```

### Values file not found

If the values file is inside `demo-app`, use the path relative to your
current directory:

``` powershell
helm install demo-dev .\demo-app -n dev --create-namespace -f .\demo-app\values-dev.yaml
```

### GHCR unauthorized or 403

Check: - Login is to `ghcr.io`. - The PAT or workflow identity has
required package permissions. - GitHub Actions has `packages: write`. -
Existing GHCR package grants the `DevOps` repository **Write** access
under **Manage Actions access**. - Organization policies permit package
publishing.

### Invalid OCI reference

OCI repository names must be lowercase. For this lab:

``` powershell
helm push .\demo-app-0.1.0.tgz oci://ghcr.io/saiharishvc
```

Do not append the chart name or version to the push destination.

### Chart version already exists

Increase `version` in `Chart.yaml`, then lint, package, and push the new
version. Treat published chart versions as immutable.

### YAML or template error

``` powershell
helm lint .\demo-app
helm template demo .\demo-app --debug
```

Inspect indentation, quoting, template expressions, and values.

## 17. Recommended workflow

For each chart change:

``` text
1. Edit Chart.yaml, values files, and templates
2. Run helm lint
3. Render with helm template
4. Validate rendered manifests
5. Test in a development Kubernetes cluster
6. Run application and Kubernetes tests
7. Increment Chart.yaml version
8. Commit and push source to GitHub
9. Let GitHub Actions lint, package, and publish
10. Verify the package in GHCR
11. Pull/install the exact published version in a test environment
12. Promote the same version to staging/production
```

Example from the Git repository root:

``` powershell
helm lint .\Kubernetes\Helm\demo-app

helm template demo .\Kubernetes\Helm\demo-app -n demo |
  Out-File -Encoding utf8 .\rendered.yaml

kubectl apply --dry-run=server -f .\rendered.yaml

helm upgrade --install demo .\Kubernetes\Helm\demo-app -n demo --create-namespace

helm status demo -n demo
kubectl get pods,svc,deploy -n demo
```

For production, add chart tests, security scanning, image-signature
verification where appropriate, environment approvals, and controlled
promotion.

## 18. Git, Helm, and OCI differences

  -----------------------------------------------------------------------
  Operation               Tool                    What moves
  ----------------------- ----------------------- -----------------------
  Clone source            `git clone`             Git repository to local
                                                  machine

  Get source updates      `git pull`              New Git commits into
                                                  local source

  Send source changes     `git push`              Local Git commits to
                                                  remote Git repository

  Package chart           `helm package`          Chart directory into
                                                  `.tgz` archive

  Publish chart           `helm push`             Packaged chart to OCI
                                                  registry

  Download chart          `helm pull`             Chart package from
                                                  repository/registry

  Deploy chart            `helm install`          Chart rendered into
                                                  Kubernetes resources

  Update deployment       `helm upgrade`          New release
                                                  revision/resources

  Restore deployment      `helm rollback`         Earlier release
                                                  configuration
  -----------------------------------------------------------------------

**Key point:** `git push` does not publish a Helm chart to GHCR.
`helm push` does not push source code to GitHub.

## 19. Official documentation

-   Helm documentation: https://helm.sh/docs/
-   Helm installation: https://helm.sh/docs/intro/install/
-   Helm quickstart: https://helm.sh/docs/intro/quickstart/
-   Helm chart structure: https://helm.sh/docs/topics/charts/
-   Helm chart repositories:
    https://helm.sh/docs/topics/chart_repository/
-   OCI registries: https://helm.sh/docs/topics/registries/
-   Helm command reference: https://helm.sh/docs/helm/
-   GitHub Actions: https://docs.github.com/actions
-   GitHub Packages: https://docs.github.com/packages
-   GitHub Pages: https://docs.github.com/pages

