# CKAD Practical Academy

The pilot is [Repair the Dispatch Worker](repair-dispatch-worker/intro.md). It uses the free single-node Kubernetes backend.

| Checkpoint | CKAD coverage |
| --- | --- |
| Restore configuration | ConfigMaps, Secrets, required environment references, Pod events and in-place Deployment updates |
| Diagnose the denied API request | Workload identity, authentication versus authorization, container logs and debugging |
| Grant only the required access | ServiceAccounts, namespaced RBAC, least privilege and runtime request verification |
| Harden the running worker | Pod and container security settings, Linux identities, privilege escalation, seccomp and capabilities |

See the [pilot acceptance notes](repair-dispatch-worker/tests/validation.md) for local test instructions and the Killercoda approval boundary.
