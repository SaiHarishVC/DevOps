
# Gateway API demo application

A small Flask backend designed for the Gateway API YAML examples in this repository.

![alt text](image.png)

## Endpoints

- `/` — identifies the backend service, version, pod and namespace.
- `/get` — source path used by the URL rewrite example.
- `/replace` — destination path; a request sent to `/get` should arrive here after the `URLRewrite` filter.
- `/health` — simple health endpoint.

## Installation
Intall Gateway API CRDs and ENVOY Gateway
helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.6.1 -n envoy-gateway-system --create-namespace


Check the status
kubectl wait --timeout=5m -n envoy-gateway-system deployment/envoy-gateway --for=condition=Available

## Build images

Run these commands from this directory:

```bash
docker build -t gateway-demo-backend:v1 .
docker tag gateway-demo-backend:v1 gateway-demo-backend:v2
```

For a local kind cluster, load both tags:

```bash
kind load docker-image gateway-demo-backend:v1 gateway-demo-backend:v2
```

For Minikube, build directly in Minikube's Docker daemon (PowerShell):

```powershell
minikube docker-env --shell powershell | Invoke-Expression
docker build -t gateway-demo-backend:v1 .
docker tag gateway-demo-backend:v1 gateway-demo-backend:v2
```

If using a remote cluster, push the images to a registry the cluster can access and update the image names in the Deployments.

## Connect it to the Gateway API manifests

Use the image `gateway-demo-backend:v1` in `01-basic-deploy/deploy.yaml`.
For the second backend, use `gateway-demo-backend:v2` in
`03-traffic-spiltting/backend-2/deploy.yaml`.

Set these environment variables in each container:

```yaml
env:
  - name: APP_NAME
    value: backend
  - name: APP_VERSION
    value: v1
  - name: POD_NAME
    valueFrom:
      fieldRef:
        fieldPath: metadata.name
  - name: NAMESPACE
    valueFrom:
      fieldRef:
        fieldPath: metadata.namespace
```

For backend-2, use `APP_NAME=backend-2` and `APP_VERSION=v2`.

Keep the existing container port and Service target port at `3000`. Set
`imagePullPolicy: IfNotPresent` for locally loaded images.

## Test

After applying the manifests and exposing the Gateway, send requests with the
host header matching the HTTPRoute, for example:

```bash
curl -H "Host: www.example.com" http://GATEWAY_ADDRESS/
curl -H "Host: path.rewrite.example" http://GATEWAY_ADDRESS/get
curl -H "Host: backends.example" http://GATEWAY_ADDRESS/
```

The weighted route configured with weights 8 and 2 should send approximately
80% of requests to `backend` and 20% to `backend-2` over many requests.
