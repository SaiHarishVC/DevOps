# Kyverno – Kubernetes Policy Management & Security

## 1. Introduction

[Kyverno](https://kyverno.io/) is a Kubernetes-native policy engine used to enforce security, governance, and operational best practices across Kubernetes clusters.

It allows platform and DevOps teams to define policies that control how Kubernetes resources are created, modified, validated, and deleted.

Kyverno helps organizations implement **Policy as Code** by managing Kubernetes policies through YAML manifests stored in Git repositories.

### Why Kyverno?

- Enforce Kubernetes security standards.
- Prevent misconfigured workloads from being deployed.
- Automatically apply required labels and security settings.
- Generate supporting resources such as NetworkPolicies and ResourceQuotas.
- Verify container image signatures.
- Enforce organization-wide governance.
- Integrate with GitOps and CI/CD pipelines.

---

## 2. Kyverno Policy Types

Kyverno provides several policy types for managing Kubernetes resources.

| Policy Type | Purpose |
|---|---|
| ValidatingPolicy | Validates resources against defined rules. |
| MutatingPolicy | Automatically modifies resources. |
| GeneratingPolicy | Creates additional Kubernetes resources. |
| ImageValidatingPolicy | Verifies container image signatures and attestations. |
| DeletingPolicy | Deletes resources based on defined conditions. |
| PolicyException | Allows approved exceptions to existing policies. |

> Note: This guide uses Kyverno's newer CEL-based policy APIs (`policies.kyverno.io/v1`).

---

## 3. ValidatingPolicy

### Purpose

ValidatingPolicy checks whether Kubernetes resources comply with predefined rules.

It can reject resources that violate organizational standards.

### Enterprise Use Cases

- Prevent privileged containers.
- Require CPU and memory requests and limits.
- Enforce non-root containers.
- Restrict container images to approved registries.
- Require mandatory labels.
- Prevent workloads from using the host network.

### Example: Require a Team Label

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: require-team-label
spec:
  validationActions:
    - Deny
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]
  validations:
    - expression: >-
        has(object.metadata.labels) &&
        'team' in object.metadata.labels &&
        object.metadata.labels['team'] != ''
      message: "Every Pod must have a team label."
```

### Expected Behavior

A Pod without the required `team` label will be rejected.

A Pod containing the required label will be allowed, provided it passes the other admission checks.

### Audit and Deny

| Mode | Behavior |
|---|---|
| Audit | Reports policy violations without blocking deployment. |
| Deny | Rejects resources that violate the policy. |

**Enterprise recommendation:** Start with Audit mode, review existing workloads, resolve violations, and then enforce Deny.

---

## 4. MutatingPolicy

### Purpose

MutatingPolicy automatically modifies Kubernetes resources during admission.

Instead of asking developers to manually configure every required field, Kyverno can apply standard configurations.

### Enterprise Use Cases

- Automatically add organizational labels.
- Add environment information.
- Apply default annotations.
- Set default security configurations.
- Apply standard values to workloads.

### Example: Automatically Add Labels

```yaml
apiVersion: policies.kyverno.io/v1
kind: MutatingPolicy
metadata:
  name: add-standard-labels
spec:
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE"]
        resources: ["pods"]
  mutations:
    - patchType: ApplyConfiguration
      applyConfiguration:
        expression: >-
          Object{
            metadata: Object.metadata{
              labels: {
                "managed-by": "kyverno",
                "company": "example-company"
              }
            }
          }
```

### Expected Behavior

When a Pod is created, Kyverno automatically adds the configured labels.

**Important:** Mutation does not replace validation. Use ValidatingPolicy to prevent unsafe configurations that should never be allowed.

---

## 5. GeneratingPolicy

### Purpose

GeneratingPolicy automatically creates additional Kubernetes resources when matching conditions are met.

This helps platform teams provide standard configurations whenever new namespaces or workloads are created.

### Enterprise Use Cases

- Automatically create NetworkPolicies.
- Generate ResourceQuotas.
- Create LimitRanges.
- Provision standard ConfigMaps.
- Apply baseline namespace configurations.

### Example Enterprise Scenario

Whenever a new application namespace is created, the platform team wants to ensure it receives:

- A default-deny NetworkPolicy.
- A ResourceQuota.
- A LimitRange.

Kyverno can generate these resources based on the namespace creation event.

### Example ResourceQuota

A generated ResourceQuota could look like this:

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: namespace-quota
spec:
  hard:
    requests.cpu: "4"
    requests.memory: 8Gi
    limits.cpu: "8"
    limits.memory: 16Gi
    pods: "20"
```

**Note:** The YAML above is the resource to be generated, not a complete GeneratingPolicy. The actual policy must define the trigger, generation rules, and synchronization behavior.

---

## 6. ImageValidatingPolicy

### Purpose

ImageValidatingPolicy verifies container image signatures and attestations.

This helps ensure that only images produced and signed by trusted build pipelines are deployed.

### Enterprise Use Cases

- Allow images from approved registries.
- Verify image signatures.
- Verify trusted CI/CD identities.
- Enforce software supply-chain security.
- Validate image attestations.

### Example Enterprise Workflow

1. Developer pushes code to GitHub.
2. GitHub Actions builds the Docker image.
3. CI pipeline scans the image.
4. Image is pushed to Azure Container Registry (ACR).
5. Cosign signs the image.
6. Kyverno verifies the signature.
7. Kubernetes accepts or rejects the deployment.

### Tools Used

| Tool | Purpose |
|---|---|
| GitHub Actions | CI/CD automation |
| Azure Container Registry | Container image storage |
| Cosign | Image signing and verification |
| Kyverno | Admission-time image verification |
| Trivy | Container vulnerability scanning |

**Important:** A valid signature proves that an image was signed by an accepted identity. It does not independently prove that the image contains no vulnerabilities.

---

## 7. DeletingPolicy

### Purpose

DeletingPolicy automates the removal of Kubernetes resources based on defined conditions.

### Enterprise Use Cases

- Remove expired temporary namespaces.
- Clean up old test resources.
- Delete opted-in temporary workloads.
- Automate non-production environment cleanup.

### Example Enterprise Scenario

A development team creates temporary testing namespaces.

Each temporary namespace receives an expiration label or timestamp. Kyverno can identify eligible resources and clean them up according to the organization's retention policy.

### Recommended Safeguards

- Use explicit opt-in labels.
- Define expiration rules.
- Exclude production namespaces.
- Maintain audit logs.
- Test cleanup policies before enforcement.

---

## 8. PolicyException

### Purpose

PolicyException allows approved workloads or resources to be excluded from specific policies.

It is useful when a legitimate business requirement conflicts with a general organizational rule.

### Enterprise Example

An organization blocks privileged containers by default.

However, a specific infrastructure monitoring agent may require privileged access.

Instead of disabling the security policy for the entire cluster, an approved exception can be created for the required workload.

### Best Practices

- Restrict exceptions to specific resources.
- Document the business justification.
- Require security-team approval.
- Set an expiry or review date.
- Avoid broad namespace-wide exceptions.

---

## 9. Cluster-Level vs Namespace-Level Policies

Kyverno supports cluster-scoped and namespaced policy variants.

| Scope | Purpose | Example |
|---|---|---|
| Cluster-wide | Enforce organization-wide standards. | Block privileged containers everywhere. |
| Namespace-level | Apply team-specific rules. | Require labels for a particular application team. |

### Enterprise Recommendation

Use cluster-level policies for mandatory security guardrails.

Use namespace-level policies when individual teams require additional controls or customized rules.

---

## 10. Kyverno Policy Reports

Kyverno generates policy reports to show policy evaluation results.

These reports help administrators understand whether Kubernetes resources comply with defined policies.

### Common Results

- Pass – Resource complies with the policy.
- Fail – Resource violates the policy.
- Warn – Policy reports a warning.
- Error – Policy evaluation encountered an error.
- Skip – Evaluation was skipped.

### Enterprise Monitoring

Policy reports can be integrated into operational monitoring and governance processes.

Useful tools include:

- Prometheus
- Grafana
- Kubernetes events
- Centralized logging platforms

**Note:** Policy reports are not a complete audit trail of rejected admission requests. Use Kubernetes audit logs and Kyverno logs for additional visibility.

---

## 11. Kyverno in an Enterprise DevOps Workflow

A typical enterprise implementation combines CI/CD, image security, GitOps, and admission control.

```text
Developer
    |
    v
GitHub Repository
    |
    v
CI Pipeline
    |
    +--> Build Docker Image
    |
    +--> Run Unit Tests
    |
    +--> Scan Image
    |
    +--> Sign Image using Cosign
    |
    v
Container Registry (ACR / GHCR)
    |
    v
CD / GitOps Pipeline
    |
    +--> Argo CD
    |
    +--> Azure DevOps
    |
    v
Kubernetes Cluster
    |
    v
Kyverno Admission Policies
    |
    +--> Validate Resources
    |
    +--> Mutate Resources
    |
    +--> Verify Image Signatures
    |
    +--> Generate Supporting Resources
    |
    v
Deployment Accepted or Rejected
    |
    v
Policy Reports and Monitoring
```

---

## 12. Practical Enterprise Examples

| Requirement | Kyverno Policy |
|---|---|
| Developers must provide CPU and memory limits. | ValidatingPolicy |
| Privileged containers must be blocked. | ValidatingPolicy |
| Every Pod must have team and environment labels. | ValidatingPolicy |
| Standard labels should be automatically added. | MutatingPolicy |
| New namespaces need ResourceQuotas. | GeneratingPolicy |
| New namespaces need NetworkPolicies. | GeneratingPolicy |
| Only signed container images can be deployed. | ImageValidatingPolicy |
| Temporary testing resources must be cleaned up. | DeletingPolicy |
| Approved workloads need a temporary exemption. | PolicyException |

---

## 13. Hands-on Implementation Roadmap

The following stages can be implemented in a local Kubernetes cluster using kind or Minikube.

### Stage 1 – Install Kyverno

- Create a kind cluster.
- Install Helm.
- Add the Kyverno Helm repository.
- Install Kyverno.
- Verify Kyverno Pods and CRDs.

### Stage 2 – Implement Validation Policies

- Require CPU and memory requests.
- Require memory limits.
- Block privileged containers.
- Require mandatory labels.
- Restrict container image registries.

### Stage 3 – Implement Mutation Policies

- Automatically add labels.
- Add standard annotations.
- Apply default security settings.
- Test the resulting Pod specifications.

### Stage 4 – Implement Generation Policies

- Automatically generate ResourceQuotas.
- Generate LimitRanges.
- Generate default NetworkPolicies.
- Test namespace creation.

### Stage 5 – Implement Image Verification

- Install Cosign.
- Build a sample Docker image.
- Sign the image.
- Configure ImageValidatingPolicy.
- Test signed and unsigned images.

### Stage 6 – Implement Governance

- Create PolicyExceptions.
- Configure DeletingPolicy.
- Review PolicyReports.
- Apply least-privilege RBAC.

### Stage 7 – Integrate with GitOps

- Store Kyverno policies in Git.
- Connect the repository to Argo CD.
- Deploy policies through GitOps.
- Test policy changes through pull requests.
- Move policies from Audit to Deny after validation.

---

## 14. Useful Commands

### Check Kyverno Pods

```powershell
kubectl get pods -n kyverno
```

### Check Kyverno Services

```powershell
kubectl get svc -n kyverno
```

### Check Installed CRDs

```powershell
kubectl get crds | Select-String kyverno
```

### List Validating Policies

```powershell
kubectl get validatingpolicies
```

### List Mutating Policies

```powershell
kubectl get mutatingpolicies
```

### List Generating Policies

```powershell
kubectl get generatingpolicies
```

### List Image Validating Policies

```powershell
kubectl get imagevalidatingpolicies
```

### List Deleting Policies

```powershell
kubectl get deletingpolicies
```

### View Policy Reports

```powershell
kubectl get policyreports -A
kubectl get clusterpolicyreports
```

### Describe a Policy

```powershell
kubectl describe validatingpolicy require-team-label
```

### View Kyverno Logs

```powershell
kubectl logs -n kyverno deployment/kyverno-admission-controller
```

---

## 15. Best Practices

1. Start with Audit before enforcing Deny.
2. Test policies in a development cluster.
3. Store policies in Git.
4. Use GitOps to manage policy deployment.
5. Apply least-privilege RBAC.
6. Avoid overly broad PolicyExceptions.
7. Verify container image signatures.
8. Monitor PolicyReports and Kyverno logs.
9. Document policy ownership and exceptions.
10. Test policy changes before production rollout.

---

## 16. Official Documentation and References

- [Kyverno Official Documentation](https://kyverno.io/docs/)
- [Kyverno Installation](https://kyverno.io/docs/installation/)
- [Kyverno Policy Types](https://kyverno.io/docs/policy-types/)
- [ValidatingPolicy](https://kyverno.io/docs/policy-types/validating-policy/)
- [MutatingPolicy](https://kyverno.io/docs/policy-types/mutating-policy/)
- [GeneratingPolicy](https://kyverno.io/docs/policy-types/generating-policy/)
- [ImageValidatingPolicy](https://kyverno.io/docs/policy-types/image-validating-policy/)
- [DeletingPolicy](https://kyverno.io/docs/policy-types/deleting-policy/)
- [PolicyException](https://kyverno.io/docs/exceptions/)
- [Kyverno Policy Library](https://kyverno.io/policies/)
- [Kyverno GitHub Repository](https://github.com/kyverno/kyverno)
- [Cosign Documentation](https://docs.sigstore.dev/cosign/overview/)
- [Trivy Documentation](https://trivy.dev/)

---