# CKAD Practical Academy

The academy starts with guided labs, then moves to independent practice with optional hints and finally to timed CKAD mock exams. Lab 01 is the first guided lab. Pair it with a mental-model lesson or revisit it on its own.

Each lab introduction gives its number, title, difficulty, time estimate, prerequisites, numbered outline, and learning objectives. Keep the introduction and completion page separate from the instructional steps. Begin each instructional page with `Step N of M — Topic`, number the learner actions and requirements, and show the previous and next topics where applicable.

## Foundational sequence

1. [Lab 01 — Kubernetes Fundamentals & Your First Pod](lab-01-kubernetes-fundamentals/intro.md)
2. [Lab 02 — YAML, Deployments & ReplicaSets](lab-02-yaml-deployments-replicasets/intro.md)
3. [Lab 03 — Services & Basic Networking](lab-03-services-basic-networking/intro.md)
4. [Lab 04 — Environment Variables, ConfigMaps & Secrets](lab-04-environment-configmaps-secrets/intro.md)

Each lab starts on a fresh cluster. Earlier labs supply knowledge. Estimated learner times are 35–40 minutes for Lab 02, 35–42 for Lab 03, and 42–48 for Lab 04. Lab 04's estimate includes time to observe the projected ConfigMap refresh.

## Batch 02 competency map

The PDF numbers refer to the study exercises identified in the prior discovery. The labs use original resources, prompts, and synthetic values. [Official CKAD domains and competencies](https://training.linuxfoundation.org/certification/certified-kubernetes-application-developer-ckad/)

| Study exercise | Underlying competency and batch coverage |
| --- | --- |
| 3 | **Fully addressed at this level.** Lab 02 Steps 4–5 change a Pod-template label and scale a Deployment. Lab 03 Steps 2–6 expose the application and make an HTTP request to a real node address and allocated NodePort. |
| 12 | **Fully addressed at this level.** Lab 04 Steps 1, 4 and 7 create a Secret and move an inline environment value to `secretKeyRef` while preserving the existing Deployment. |
| 18 | **Fully addressed at this level.** Lab 04 Step 4 creates a Secret and proves the required key reaches a standalone Pod's process environment. |
| 19 | **Fully addressed at this level.** Lab 02 Steps 1–2 and 5 cover the manifest, image, declared container port, and replica count. Lab 04 Step 1 applies a Deployment with a literal variable and verifies the value in the container. Lab 03 separates declaring a container port from exposing an application. |
| 7, 8, 13, 16 | **Partially addressed.** The batch introduces readiness observations, rollout status after template changes, and Service-side diagnosis. Writing probes, rollout strategy and undo, Ingress troubleshooting, and paused-rollout troubleshooting are deferred. |
| 1–2, 4–6, 9–11, 14–15, 17 | **Deferred.** ServiceAccounts and RBAC, Job and CronJob configuration, SecurityContext, API migration, resource and namespace limits, Ingress authoring, OCI builds, NetworkPolicy, and canary traffic distribution belong in later work. |

The batch expands the CKAD **Design and Build** workload selection, **Deployment** reconciliation, **Observability and Maintenance** application inspection, **Environment, Configuration and Security** ConfigMap and Secret use, and **Services and Networking** Service troubleshooting competencies. Mounted ConfigMap files introduce projection. Persistent storage, multiple-container patterns, Helm, Kustomize, and operators remain outside this batch.

Lab 01's hosted introduction displays the Killercoda scenario title alongside the authored Markdown title. The Markdown title keeps the source lesson self-contained. Lab 01's source and scenario path remain unchanged.
