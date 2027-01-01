# Minikube Ingress Troubleshooting on Windows (Docker Driver)

## 1. Problem Statement

I deployed a Flask application on Kubernetes using Minikube with the Docker driver.

I configured an NGINX Ingress resource with the hostname:

```text
http://sai.bar.com
```

The application was accessible from inside the Minikube environment, but Windows could not directly access the Minikube node IP:

```text
192.168.49.2
```

The objective was to access the application through the hostname without using `kubectl port-forward`.

## 2. Environment

| Component | Configuration |
|---|---|
| OS | Windows |
| Container Runtime | Docker |
| Kubernetes | Minikube |
| Minikube Driver | Docker |
| Kubernetes Runtime | containerd |
| Application | Flask |
| Application Port | 5000 |
| Service Port | 80 |
| Ingress Controller | NGINX |
| Ingress Hostname | sai.bar.com |

## 3. Initial Troubleshooting

### Step 1: Verify Minikube status

```powershell
minikube status
```

Confirm that the host, kubelet, and API server are running.

### Step 2: Check the Minikube IP

```powershell
minikube ip
```

Output:

```text
192.168.49.2
```

### Step 3: Inspect Docker networking

```powershell
docker inspect minikube --format '{{json .NetworkSettings.Networks}}'
```

Observed configuration:

```text
Container IP: 192.168.49.2
Gateway:      192.168.49.1
Subnet:       192.168.49.0/24
```

This IP belongs to the Minikube Docker network.

### Step 4: Check Windows routing table

```powershell
Get-NetRoute -DestinationPrefix "192.168.49.0/24"
```

No matching route was returned.

Also inspect the routing table:

```powershell
route print
```

**Observation:** Windows did not have a route to the Minikube Docker subnet.

### Step 5: Verify Kubernetes services

```powershell
kubectl get svc -A
```

Check the application service:

```powershell
kubectl get svc flask-service
```

Check the Ingress controller:

```powershell
kubectl get svc -n ingress-nginx
```

Initially, the Ingress controller was exposed using NodePort.

### Step 6: Verify application endpoints

```powershell
kubectl get endpoints flask-service
```

Confirm that the Flask pod IP addresses and target port are listed.

### Step 7: Test Ingress from inside Minikube

```powershell
minikube ssh -- "curl -I -H 'Host: sai.bar.com' http://127.0.0.1:30610"
```

Expected result:

```text
HTTP/1.1 200 OK
```

This confirmed that NGINX Ingress could route requests to the Flask application.

### Step 8: Test connectivity from Windows

```powershell
Test-NetConnection 192.168.49.2 -Port 30610
```

Observed:

```text
TcpTestSucceeded : False
```

This confirmed that Windows could not establish a TCP connection to the Minikube NodePort through the node IP.

## 4. Root Cause

The Minikube Docker driver uses a Docker-managed network.

The node IP:

```text
192.168.49.2
```

is assigned within that network and is not automatically directly reachable from the Windows host.

This is a networking limitation, not an application failure or Kubernetes Service failure.

Adding a DNS/hosts entry does not create network connectivity. Similarly, adding a static route alone will not solve the problem unless Windows has a reachable next-hop gateway.

## 5. Solution: Use Minikube Tunnel

### Step 1: Change the Ingress controller service type

```powershell
kubectl edit svc ingress-nginx-controller -n ingress-nginx
```

Change:

```yaml
spec:
  type: NodePort
```

To:

```yaml
spec:
  type: LoadBalancer
```

Save the changes.

### Step 2: Verify the service

```powershell
kubectl get svc -n ingress-nginx
```

### Step 3: Start Minikube tunnel

Open a separate PowerShell terminal as Administrator:

```powershell
minikube tunnel
```

Keep this terminal running.

### Step 4: Verify the external IP

```powershell
kubectl get svc -n ingress-nginx
```

Observed:

```text
TYPE           EXTERNAL-IP
LoadBalancer   127.0.0.1
```

### Step 5: Update the Windows hosts file

Open Notepad as Administrator:

```powershell
notepad C:\Windows\System32\drivers\etc\hosts
```

Add or update:

```text
127.0.0.1 sai.bar.com
```

Remove the previous mapping:

```text
192.168.49.2 sai.bar.com
```

### Step 6: Flush DNS cache

Run PowerShell as Administrator:

```powershell
ipconfig /flushdns
```

Verify hostname resolution:

```powershell
ping sai.bar.com
```

Expected resolved address:

```text
127.0.0.1
```

### Step 7: Test the application

```powershell
curl.exe -v http://sai.bar.com
```

Expected response:

```text
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
```

Open the application in a browser:

http://sai.bar.com

## 6. Additional Diagnostic Command

If hostname resolution is not updated, bypass DNS and test the tunnel directly:

```powershell
curl.exe -v --resolve sai.bar.com:80:127.0.0.1 http://sai.bar.com
```

If this returns HTTP 200, the Ingress and tunnel are working, and the remaining issue is hostname resolution.

## 7. Final Network Architecture

```text
Windows Browser
      |
      | http://sai.bar.com
      |
      v
Windows Hosts File
127.0.0.1
      |
      v
Minikube Tunnel
      |
      v
NGINX Ingress Controller
      |
      v
Kubernetes Service
      |
      v
Flask Application Pod
Port 5000
```

## 8. Key Learnings

1. A Kubernetes Pod IP, Service IP, Node IP, and host IP serve different purposes.
2. Docker driver networking on Windows can prevent direct access to the Minikube node IP.
3. DNS resolution and network reachability are two separate things.
4. Adding a hosts-file entry does not create a network route.
5. A static route requires a reachable next-hop gateway.
6. Kubernetes Ingress routes HTTP requests based on hostname and path.
7. Minikube Tunnel can expose LoadBalancer services to the local host.
8. `curl.exe` is useful on Windows because PowerShell's `curl` command can be an alias.

## 9. Cleanup and Verification

Check the running resources:

```powershell
kubectl get pods -A
kubectl get svc -A
kubectl get ingress -A
```

Remember to keep `minikube tunnel` running while using the application.

---

**Result:** Successfully accessed the Flask application using `http://sai.bar.com` from Windows without using `kubectl port-forward`.