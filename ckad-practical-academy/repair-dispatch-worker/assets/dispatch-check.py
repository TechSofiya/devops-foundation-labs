"""Seed a disposable lab and check progress against the live cluster."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


ASSETS = Path(__file__).resolve().parent
STATE = Path(os.environ.get("DISPATCH_LAB_STATE", str(ASSETS / ".dispatch-worker")))
BASELINE = STATE / "baseline.json"
REPORT = STATE.parent / "dispatch-diagnosis.txt"
NS = "dispatch-pilot"
WORKER = "dispatch-worker"
ROLE = "dispatch-queue-reader"
QUEUE = "dispatch-queue"
CONTAINER = "worker"
IDENTITY = f"system:serviceaccount:{NS}:{WORKER}"
DEFAULT_IDENTITY = f"system:serviceaccount:{NS}:default"
GROUPS = {"system:serviceaccounts", f"system:serviceaccounts:{NS}", "system:authenticated"}


class LabError(Exception):
    pass


def expect(condition, message):
    if not condition:
        raise LabError(message)


def kubectl(*args, input_text=None, timeout=5, failure=None):
    result = subprocess.run(
        ["kubectl", f"--request-timeout={timeout}s", "-n", NS, *args],
        input=input_text, capture_output=True, text=True, timeout=timeout + 1,
    )
    expect(result.returncode == 0, failure or f"kubectl {args[0]} failed. Check the lab cluster and resources in {NS}.")
    return result.stdout


def resource(kind, name, *, missing=False):
    extra = ("--ignore-not-found",) if missing else ()
    output = kubectl("get", kind, name, "-o", "json", *extra,
                     failure=f"Cannot read {kind}/{name} in {NS}. Check its name and namespace.")
    return json.loads(output) if output else None


def container(spec):
    for entry in spec.get("containers", []):
        if entry["name"] == CONTAINER:
            return entry
    raise LabError("Keep the worker container in the dispatch-worker Deployment.")


@contextmanager
def setup_lock():
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "setup.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def setup():
    with setup_lock():
        if BASELINE.exists():
            original_deployment()
            print("Dispatch Worker setup is already ready. Learner changes were preserved.")
            return

        for attempt in range(10):
            try:
                kubectl("get", "--raw=/readyz", timeout=3)
                break
            except (LabError, subprocess.TimeoutExpired):
                if attempt == 9:
                    raise LabError("Kubernetes API did not become ready. Start a fresh lab session.")
                time.sleep(2)

        kubectl("apply", "-f", str(ASSETS / "dispatch-seed.yaml"))
        script_map = kubectl("create", "configmap", "dispatch-worker-code",
                             f"--from-file={ASSETS / 'dispatch-worker.py'}", "--dry-run=client", "-o", "json")
        kubectl("apply", "-f", "-", input_text=script_map)
        kubectl("wait", "--for=create", "serviceaccount/default", "--timeout=20s", timeout=21)

        deployment = resource("deployment", WORKER, missing=True)
        if deployment is None:
            kubectl("apply", "-f", str(ASSETS / "dispatch-deployment.yaml"))
            deployment = resource("deployment", WORKER)
        expect(deployment["metadata"].get("labels", {}).get("app.kubernetes.io/part-of") == "ckad-practical-academy",
               "A Deployment already uses the lab name. Use a new disposable session.")
        baseline = {
            "context": kubectl("config", "current-context").strip(),
            "uid": deployment["metadata"]["uid"],
        }
        pending = BASELINE.with_suffix(".tmp")
        pending.write_text(json.dumps(baseline) + "\n")
        pending.replace(BASELINE)
        print("Dispatch Worker setup is ready. The initial worker Pod should report a configuration error.")


def original_deployment():
    expect(BASELINE.exists(), "Lab setup is pending. Follow the readiness and setup instructions in the introduction.")
    baseline = json.loads(BASELINE.read_text())
    expect(kubectl("config", "current-context").strip() == baseline["context"],
           "The kubeconfig context changed. Switch back to the original lab context.")
    deployment = resource("deployment", WORKER, missing=True)
    expect(deployment is not None and deployment["metadata"]["uid"] == baseline["uid"],
           "The original Deployment UID is gone. Open a fresh session to recover it.")
    return deployment


def recover_worker():
    with setup_lock():
        deployment = original_deployment()
        seed = json.loads(kubectl("create", "--dry-run=client", "-f",
                                  str(ASSETS / "dispatch-deployment.yaml"), "-o", "json"))
        patch = [
            {"op": "test", "path": "/metadata/uid", "value": deployment["metadata"]["uid"]},
            {"op": "replace", "path": "/spec/template", "value": seed["spec"]["template"]},
            {"op": "replace", "path": "/spec/replicas", "value": 1},
            {"op": "add", "path": "/spec/paused", "value": False},
        ]
        kubectl("patch", "deployment", WORKER, "--type=json", "-p", json.dumps(patch))
        print("Restored the broken worker template in place. Configuration objects and RBAC were kept.")


def config_sources(spec):
    env = {item["name"]: item for item in container(spec).get("env", [])}
    sources = [
        ("DISPATCH_QUEUE", "configMapKeyRef", "dispatch-settings", "queue"),
        ("DISPATCH_TOKEN", "secretKeyRef", "dispatch-credentials", "token"),
    ]
    for variable, ref_type, ref_name, data_key in sources:
        source = env.get(variable, {}).get("valueFrom", {}).get(ref_type, {})
        expect(source.get("name") == ref_name and source.get("key") == data_key and not source.get("optional"),
               f"Wire {variable} to {ref_name}, key {data_key}, as a required {ref_type}.")


def ready_worker(deployment):
    status = deployment.get("status", {})
    expect(deployment["spec"].get("replicas") == 1,
           "Restore the Deployment to one replica.")
    expect(status.get("observedGeneration") == deployment["metadata"]["generation"]
           and all(status.get(key) == 1 for key in ("replicas", "updatedReplicas", "readyReplicas")),
           "The current replica is not ready. Check rollout status and the worker Pod events, then retry CHECK.")
    replicasets = json.loads(kubectl("get", "rs", "-l", f"app={WORKER}", "-o", "json"))["items"]
    owned = {
        rs["metadata"]["uid"] for rs in replicasets
        if controlled_by(rs, {deployment["metadata"]["uid"]})
    }
    pods = json.loads(kubectl("get", "pods", "-l", f"app={WORKER}", "-o", "json"))["items"]
    ready = [
        pod for pod in pods if not pod["metadata"].get("deletionTimestamp") and controlled_by(pod, owned)
        and any(c["type"] == "Ready" and c["status"] == "True" for c in pod.get("status", {}).get("conditions", []))
    ]
    expect(len(ready) == 1, "Wait for the original Deployment to have one ready worker Pod.")
    return ready[0]


def controlled_by(obj, owner_uids):
    return any(ref.get("controller") and ref["uid"] in owner_uids
               for ref in obj["metadata"].get("ownerReferences", []))


def worker_probe(pod, mode):
    return kubectl("exec", pod["metadata"]["name"], "-c", CONTAINER,
                   "--", "python3", "/opt/dispatch/dispatch-worker.py", mode,
                   timeout=16 if mode == "access" else 11,
                   failure=f"The live worker could not complete its {mode} check. "
                   "Inspect Pod events, worker logs, configuration and token projection.")


def check_diagnosis(pod):
    expect(REPORT.is_file(), f"Save your four findings in {REPORT}.")
    lines = REPORT.read_text().splitlines()
    findings = dict(line.split("=", 1) for line in lines if "=" in line)
    expected = {"identity": DEFAULT_IDENTITY, "verb": "get", "resource": "configmaps", "target": f"{NS}/{QUEUE}"}
    for key, expected_value in expected.items():
        expect(findings.get(key) == expected_value, f"Recheck the {key} in your diagnosis against the worker log.")

    account = pod["spec"].get("serviceAccountName")
    observation = json.loads(worker_probe(pod, "queue"))
    if account == "default":
        expect(observation.get("status") == 403 and DEFAULT_IDENTITY in observation.get("message", ""),
               "The default account must produce the expected Kubernetes Forbidden response. Inspect its bindings.")
    else:
        expect(account == WORKER and observation.get("status") == 200 and observation.get("mode") == "accepting",
               "Confirm the original denial before the identity change, or finish fixing the worker account.")
        # An early correct repair can still pass this checkpoint without reverting it.
        result = subprocess.run(
            ["kubectl", "--request-timeout=4s", "-n", NS, "auth", "can-i", "get", f"configmap/{QUEUE}",
             f"--as={DEFAULT_IDENTITY}", *(f"--as-group={group}" for group in sorted(GROUPS))],
            capture_output=True, text=True, timeout=5,
        )
        expect(result.returncode == 1 and result.stdout.splitlines()[:1] == ["no"],
               "The original default account should still be denied queue access.")


def check_rbac(pod, result):
    expect(pod["spec"].get("serviceAccountName") == WORKER,
           f"The ready Pod must use ServiceAccount {WORKER}.")
    queue = result["queue"]
    expect(queue["status"] == 200 and queue["mode"] == "accepting",
           f"The worker token cannot read the required ConfigMap {QUEUE}. Check the Role and RoleBinding.")
    for target, status in result["boundaries"].items():
        expect(status == 403, f"Expected a denied request for {target}, got HTTP {status}. Check for excess access.")

    role = resource("role", ROLE)
    binding = resource("rolebinding", ROLE)
    expected_rule = {"apiGroups": [""], "resources": ["configmaps"], "resourceNames": [QUEUE], "verbs": ["get"]}
    expect(role.get("rules") == [expected_rule],
           "The Role should grant only get on the one queue ConfigMap. Remove any broader rules.")
    expected_ref = {"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": ROLE}
    expected_subject = {"kind": "ServiceAccount", "name": WORKER, "namespace": NS}
    expect(binding["roleRef"] == expected_ref and binding.get("subjects") == [expected_subject],
           "Bind that namespaced Role to the worker ServiceAccount as its sole subject.")
    check_additional_bindings()


def check_additional_bindings():
    # Built-in API discovery and self-review grants apply to ordinary accounts.
    defaults = {
        "system:basic-user",
        "system:cluster-trust-bundle-discovery",
        "system:discovery",
        "system:public-info-viewer",
        "system:service-account-issuer-discovery",
    }
    lists = [
        kubectl("get", "rolebindings", "-A", "-o", "json"),
        kubectl("get", "clusterrolebindings", "-o", "json"),
    ]
    for output in lists:
        for binding in json.loads(output)["items"]:
            name = binding["metadata"]["name"]
            namespace = binding["metadata"].get("namespace")
            if namespace == NS and name == ROLE:
                continue
            if (namespace is None and name in defaults and binding["roleRef"]["name"] == name
                    and binding["metadata"].get("labels", {}).get("kubernetes.io/bootstrapping") == "rbac-defaults"):
                continue
            for subject in binding.get("subjects", []):
                kind, subject_name = subject["kind"], subject["name"]
                applies = (
                    (kind == "ServiceAccount" and subject_name == WORKER and subject.get("namespace", namespace) == NS)
                    or (kind == "User" and subject_name == IDENTITY)
                    or (kind == "Group" and subject_name in GROUPS)
                )
                expect(not applies, f"Additional RBAC binding {namespace or 'cluster'}/{name} applies to the worker.")


def check_security(pod, effective):
    pod_spec = pod["spec"]
    pod_security = pod_spec.get("securityContext", {})
    security = container(pod_spec).get("securityContext", {})
    settings = pod_security | security
    expect(settings.get("runAsUser") == 10001 and settings.get("runAsGroup") == 10001
           and settings.get("runAsNonRoot") is True,
           "Run worker as UID/GID 10001 with runAsNonRoot enabled.")
    expect(security.get("allowPrivilegeEscalation") is False and not security.get("privileged"),
           "Disable privilege escalation and keep the worker unprivileged.")
    expect(settings.get("seccompProfile", {}).get("type") == "RuntimeDefault",
           "Set RuntimeDefault seccomp for the worker.")
    caps = security.get("capabilities", {})
    expect(caps.get("drop") == ["ALL"] and caps.get("add") == ["NET_BIND_SERVICE"],
           "Drop ALL default capabilities and add only NET_BIND_SERVICE.")
    expect(effective.get("Uid", [None, None])[1] == "10001" and effective.get("Gid", [None, None])[1] == "10001",
           "PID 1 does not have the expected effective user and group.")
    expect(effective.get("NoNewPrivs") == ["1"] and effective.get("Seccomp") == ["2"],
           "PID 1 must show NoNewPrivs=1 and seccomp filter mode.")
    expect(int(effective["CapBnd"][0], 16) == 0x400 and int(effective["CapEff"][0], 16) & ~0x400 == 0,
           "PID 1's capability masks must stay within NET_BIND_SERVICE.")


def check(step):
    deployment = original_deployment()
    template = deployment["spec"]["template"]["spec"]
    config_sources(template)
    pod = ready_worker(deployment)
    if step == "1":
        expect(worker_probe(pod, "config").strip() == "configuration ready",
               "The worker did not read the expected configuration values.")
    elif step == "2":
        check_diagnosis(pod)
    else:
        result = json.loads(worker_probe(pod, "access"))
        check_rbac(pod, result)
        if step == "4":
            check_security(pod, result["identity"])
    print({
        "1": "PASS: the current worker received the application settings and synthetic credential.",
        "2": "PASS: the diagnosis identifies the denied request and original caller.",
        "3": "PASS: the worker can read only its intended application resource.",
        "4": "PASS: the worker is hardened, remains functional, and retains the original Deployment UID.",
    }[step])


def deadline(_signal, _frame):
    raise LabError("The lab operation reached its time limit. Check cluster responsiveness and retry.")


def main():
    args = sys.argv[1:]
    signal.signal(signal.SIGALRM, deadline)
    signal.alarm(140 if args == ["setup"] else 33)
    try:
        if args == ["setup"]:
            setup()
        elif args == ["status"]:
            original_deployment()
            print("Dispatch Worker setup is ready.")
        elif args == ["recover-worker"]:
            recover_worker()
        elif len(args) == 2 and args[0] == "check" and args[1] in {"1", "2", "3", "4"}:
            check(args[1])
        else:
            raise LabError("Usage: dispatch-check.py setup | status | recover-worker | check {1,2,3,4}")
    except subprocess.TimeoutExpired:
        print("A Kubernetes request timed out. Check cluster and Pod readiness, then retry.", file=sys.stderr)
        return 1
    except (LabError, OSError, ValueError, KeyError) as exc:
        print(f"Dispatch Worker: {exc}", file=sys.stderr)
        return 1
    finally:
        signal.alarm(0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
