# Dispatch Worker validation

## Static checks

- All 15 paths in the scenario index resolve. The four checkpoints each have two collapsed hints, a collapsed solution, an engineering takeaway, and an executable verifier.
- The scenario's JSON, two YAML fixtures, three Python files, and five shell files parse.
- All five Stage 3 scenario paths and indexes match the base commit. The academy grouping adds no root discovery override.

## Run the local test

Create a disposable, single-node kind cluster named `ckad-dispatch-pilot` with Kubernetes v1.37 and a separate kubeconfig. From the repository root, run:

```bash
KUBECONFIG=/path/to/disposable-kubeconfig \
  python3 ckad-practical-academy/repair-dispatch-worker/tests/runtime.py
```

The runner requires the expected kind context, a loopback endpoint, and an unused lab namespace. It creates and replaces disposable fixtures inside this cluster. Delete the test cluster after the run.

It tests the Python entry points used by the Killercoda hooks. It exercises the Kubernetes API, projected ServiceAccount credentials, workload rollouts, and Linux process security on a real single-node cluster. Hosted asset transfer, Bash hook invocation, the browser disclosures, and the Killercoda session clock need a hosted acceptance run.

The hosted backend needs Python 3.9 or newer, Bash, a working `kubectl` with the lab cluster's administrative context, and access to the pinned official Python image. The worker itself uses its projected ServiceAccount credentials and the cluster CA.

## Local runtime results

On December 8, 2026, all 27 cases matched their expected outcomes on a single-node kind v0.33.0 cluster running Kubernetes v1.37.0, with kubectl v1.37.1. The CLI-and-patch and declarative paths used fresh namespace state in the same cluster.

| Coverage | Result |
| --- | --- |
| Initially broken, incomplete and incorrect work | The Pod reported `CreateContainerConfigError`. The checker rejected the wrong reference, missing credential, wrong credential, incorrect diagnosis and unbound ServiceAccount. |
| Least privilege | The projected worker token read the named ConfigMap and received HTTP 403 at the tested boundaries. A working but broad Role and an additional RoleBinding were rejected. |
| Both solution paths | Both paths passed end to end. The hardened PID 1 reported the required effective UID/GID, no-new-privileges, seccomp and capability bounds. The original Deployment UID was retained. |
| Initialization, timeouts and recovery | Repeated setup preserved completed work. In-place recovery kept the Deployment UID and the learner's other objects. Recreating the Deployment caused verification and recovery to fail as intended. A deliberately hung kubectl process aborted in about 6 seconds. The slowest checker call in the final suite finished in 12.3 seconds. |

## Hosted acceptance

1. Sign in to the existing Killercoda creator account. In [Creator Repository](https://killercoda.com/creator/repository), confirm the repository and selected sync branch. In [Creator Scenarios](https://killercoda.com/creator/scenarios), record the five current Stage 3 URLs.
2. Approve publishing the reviewed pilot to the existing sync branch. Keep Stage 3 paths and the current integration. The pilot is in a new subdirectory and adds no root `structure.json`. Once the webhook runs, compare the five old URLs and open the new scenario from Creator Scenarios.
3. For Codex runtime testing, open the pilot as the creator. In its terminal menu, select **Share with my AI agent** and hand the generated session instructions to Codex while the scenario is open. Killercoda documents this for creators' own scenarios without requiring a paid tier. [Creator instructions](https://killercoda.com/creators/get-started)
4. For personal acceptance, open a fresh free session. Confirm the intro initializes automatically, validate all four CHECK outcomes and the disclosure behavior, and measure from opening to the final successful CHECK. Record setup time, working time, grading time, and the Kubernetes version. The design target is 47 minutes. Repeat from a second fresh session.
5. If the existing integration is missing or points elsewhere, confirm the repository and branch before changing the deploy key, webhook, or creator settings. Keep those credentials in their native settings.
