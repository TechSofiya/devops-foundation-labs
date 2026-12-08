"""Exercise the scenario against an explicitly selected disposable local kind cluster."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


ASSETS = Path(__file__).resolve().parents[1] / "assets"
NAMESPACE = "dispatch-pilot"
NAME = "dispatch-worker"
ROLE = "dispatch-queue-reader"
CONFIG = {
    "DISPATCH_QUEUE": ("configMapKeyRef", "dispatch-settings", "queue"),
    "DISPATCH_TOKEN": ("secretKeyRef", "dispatch-credentials", "token"),
}
SECURITY = {
    "runAsUser": 10001, "runAsGroup": 10001, "runAsNonRoot": True,
    "allowPrivilegeEscalation": False, "seccompProfile": {"type": "RuntimeDefault"},
    "capabilities": {"drop": ["ALL"], "add": ["NET_BIND_SERVICE"]},
}


def run(*args, input_text=None, timeout=60, env=None):
    return subprocess.run(args, text=True, capture_output=True, input=input_text, timeout=timeout, env=env)


def k(*args, input_text=None, timeout=60):
    result = run("kubectl", "--request-timeout=12s", "-n", NAMESPACE, *args,
                 input_text=input_text, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"kubectl {args[:3]}: {result.stderr.strip()}")
    return result.stdout


def patch_container(**fields):
    data = {"spec": {"template": {"spec": {"containers": [{"name": "worker", **fields}]}}}}
    k("patch", "deployment", NAME, "--type=strategic", "-p", json.dumps(data))


def wait_rollout():
    k("rollout", "status", f"deployment/{NAME}", "--timeout=65s", timeout=70)
    # The Deployment may become available just before its status replica count converges.
    wait_until(lambda: deployment()["status"].get("replicas") == 1, "one current replica")


def wait_until(predicate, evidence):
    deadline = time.monotonic() + 55
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(1)
    raise RuntimeError(f"Timed out waiting for {evidence}")


def deployment():
    return json.loads(k("get", "deployment", NAME, "-o", "json"))


def uid():
    return deployment()["metadata"]["uid"]


def config_error():
    pods = json.loads(k("get", "pods", "-l", f"app={NAME}", "-o", "json"))["items"]
    return any(
        status.get("state", {}).get("waiting", {}).get("reason") == "CreateContainerConfigError"
        for pod in pods if not pod["metadata"].get("deletionTimestamp")
        for status in pod.get("status", {}).get("containerStatuses", [])
    )


def apply(*objects):
    k("apply", "-f", "-", input_text=json.dumps({"apiVersion": "v1", "kind": "List", "items": objects}))


def namespaced(kind, name, **fields):
    group = "rbac.authorization.k8s.io/" if kind in {"Role", "RoleBinding"} else ""
    return {"apiVersion": group + "v1", "kind": kind,
            "metadata": {"name": name, "namespace": NAMESPACE}, **fields}


def rollout_settings():
    return [{"name": name, "valueFrom": {ref: {"name": source, "key": key}}}
            for name, (ref, source, key) in CONFIG.items()]


def diagnosis(path):
    path.write_text(
        f"identity=system:serviceaccount:{NAMESPACE}:default\nverb=get\n"
        f"resource=configmaps\ntarget={NAMESPACE}/dispatch-queue\n"
    )


def lab(label, *args, expected=0, contains="", env=None):
    started = time.monotonic()
    result = run(sys.executable, str(ASSETS / "dispatch-check.py"), *args,
                 timeout=36 if args[0] == "check" else 145, env=env)
    output = (result.stdout + result.stderr).strip()
    if result.returncode != expected or contains not in output:
        raise RuntimeError(f"{label}: expected {expected} and {contains!r}, got {result.returncode}: {output}")
    print(f"{label} [{time.monotonic() - started:.2f}s]: {output}", flush=True)


def run_cases(temp):
    aset = dict(os.environ, DISPATCH_LAB_STATE=str(temp / "state-a"))
    report = temp / "dispatch-diagnosis.txt"
    lab("A1. Seed first session", "setup", env=aset)
    original = uid()
    wait_until(config_error, "the seeded CreateContainerConfigError")
    lab("A2. Intentionally broken", "check", "1", expected=1, contains="Wire DISPATCH_QUEUE", env=aset)

    k("create", "configmap", "dispatch-settings", "--from-literal=queue=dispatch-queue")
    patch_container(env=rollout_settings())
    wait_until(config_error, "a still-missing credential")
    lab("A3. Incomplete configuration", "check", "1", expected=1, contains="not ready", env=aset)

    k("create", "secret", "generic", "dispatch-credentials", "--from-literal=token=incorrect-fixture")
    wait_until(lambda: "configuration does not match" in
               run("kubectl", "-n", NAMESPACE, "logs", f"deployment/{NAME}", timeout=5).stdout,
               "the worker's invalid configuration log")
    lab("A4. Wrong configuration", "check", "1", expected=1, env=aset)

    apply(namespaced("Secret", "dispatch-credentials", stringData={"token": "training-dispatch-token"}))
    k("rollout", "restart", f"deployment/{NAME}")
    wait_rollout()
    lab("A5. Configuration corrected by CLI and patch", "check", "1", env=aset)
    report.write_text("identity=incorrect\n")
    lab("A6. Wrong diagnosis", "check", "2", expected=1, contains="identity", env=aset)
    diagnosis(report)
    lab("A7. Real 403 and diagnosis", "check", "2", env=aset)

    k("create", "serviceaccount", NAME)
    k("set", "serviceaccount", "deployment", NAME, NAME)
    wait_rollout()
    lab("A8. Unbound worker account", "check", "3", expected=1, contains="cannot read", env=aset)

    k("create", "role", ROLE, "--verb=get,list", "--resource=configmaps")
    k("create", "rolebinding", ROLE, f"--role={ROLE}", f"--serviceaccount={NAMESPACE}:{NAME}")
    lab("A9. Overprivileged working Role", "check", "3", expected=1, contains="denied request", env=aset)
    k("patch", "role", ROLE, "--type=merge", "-p", json.dumps({"rules": [{
        "apiGroups": [""], "resources": ["configmaps"], "resourceNames": ["dispatch-queue"], "verbs": ["get"],
    }]}))
    lab("A10. Narrow CLI solution", "check", "3", env=aset)

    k("create", "role", "excess-dispatch", "--verb=create", "--resource=pods")
    k("create", "rolebinding", "excess-dispatch", "--role=excess-dispatch",
      f"--serviceaccount={NAMESPACE}:{NAME}")
    lab("A11. Extra access through a second binding", "check", "3", expected=1, contains="Additional RBAC binding", env=aset)
    k("delete", "rolebinding", "excess-dispatch")
    k("delete", "role", "excess-dispatch")
    lab("A12. Root worker rejected", "check", "4", expected=1, contains="UID/GID", env=aset)
    patch_container(securityContext=SECURITY)
    wait_rollout()
    lab("A13. Hardened CLI solution and live UID/capabilities", "check", "4", env=aset)
    lab("A14. Early correct repair still permits diagnosis", "check", "2", env=aset)
    lab("A15. Repeat setup preserves progress", "setup", contains="already ready", env=aset)
    lab("A16. Check retained state and UID", "check", "4", env=aset)

    patch_container(env=[{"name": "DISPATCH_QUEUE", "valueFrom": {"configMapKeyRef": {"name": "mistake"}}}])
    lab("A17. Accidental bad reference", "check", "1", expected=1, env=aset)
    lab("A18. Restore the broken template in place", "recover-worker", env=aset)
    wait_until(config_error, "restored broken initial state")
    if uid() != original:
        raise RuntimeError("Worker recovery replaced the Deployment")
    for resource in ("configmap/dispatch-settings", "secret/dispatch-credentials", f"rolebinding/{ROLE}"):
        k("get", resource)
    patch_container(env=rollout_settings(), securityContext=SECURITY)
    k("set", "serviceaccount", "deployment", NAME, NAME)
    wait_rollout()
    lab("A19. End-to-end recovery without replacing Deployment", "check", "4", env=aset)

    shim = temp / "timeout-shim"
    shim.mkdir()
    binary = shim / "kubectl"
    binary.write_text("#!/bin/sh\nexec sleep 90\n")
    binary.chmod(0o700)
    slow = dict(aset, PATH=f"{shim}:{aset['PATH']}")
    lab("A20. Hung kubectl call", "check", "4", expected=1, contains="timed out", env=slow)

    k("delete", "deployment", NAME)
    k("apply", "-f", str(ASSETS / "dispatch-deployment.yaml"))
    lab("A21. Replaced Deployment rejected", "check", "1", expected=1, contains="UID is gone", env=aset)
    lab("A22. Recovery refuses replaced Deployment", "recover-worker", expected=1, contains="UID is gone", env=aset)
    k("delete", "namespace", NAMESPACE, "--wait=true", "--timeout=45s")

    bset = dict(os.environ, DISPATCH_LAB_STATE=str(temp / "state-b"))
    lab("B1. Seed second session", "setup", env=bset)
    original = uid()
    wait_until(config_error, "the second session's initial config error")
    fixed = json.loads(k("create", "--dry-run=client", "-f", str(ASSETS / "dispatch-deployment.yaml"), "-o", "json"))
    spec = fixed["spec"]["template"]["spec"]
    worker = spec["containers"][0]
    worker["env"] = rollout_settings()
    apply(namespaced("ConfigMap", "dispatch-settings", data={"queue": "dispatch-queue"}),
          namespaced("Secret", "dispatch-credentials", stringData={"token": "training-dispatch-token"}), fixed)
    wait_rollout()
    lab("B2. Declarative configuration", "check", "1", env=bset)
    lab("B3. Real 403 after declarative repair", "check", "2", env=bset)
    spec["serviceAccountName"] = NAME
    worker["securityContext"] = SECURITY
    apply(
        namespaced("ServiceAccount", NAME),
        namespaced("Role", ROLE, rules=[{"apiGroups": [""], "resources": ["configmaps"],
                                         "resourceNames": ["dispatch-queue"], "verbs": ["get"]}]),
        namespaced("RoleBinding", ROLE,
                   roleRef={"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": ROLE},
                   subjects=[{"kind": "ServiceAccount", "name": NAME, "namespace": NAMESPACE}]),
        fixed,
    )
    wait_rollout()
    lab("B4. Declarative least privilege", "check", "3", env=bset)
    lab("B5. Declarative hardened worker", "check", "4", env=bset)
    if uid() != original:
        raise RuntimeError("Declarative remediation replaced the Deployment")


def main():
    context = k("config", "current-context").strip()
    server = k("config", "view", "--minify", "-o", "jsonpath={.clusters[0].cluster.server}")
    if context != "kind-ckad-dispatch-pilot" or not server.startswith("https://127.0.0.1:"):
        raise SystemExit("Set KUBECONFIG to the disposable local kind-ckad-dispatch-pilot cluster.")
    if k("get", "namespace", NAMESPACE, "--ignore-not-found", "-o", "name").strip():
        raise SystemExit(f"Use a fresh local kind cluster. Namespace {NAMESPACE} already exists.")
    versions = json.loads(k("version", "-o", "json"))
    print(f"Client {versions['clientVersion']['gitVersion']}, server {versions['serverVersion']['gitVersion']}", flush=True)
    with tempfile.TemporaryDirectory(prefix="dispatch-pilot-") as temp:
        run_cases(Path(temp))


if __name__ == "__main__":
    main()
