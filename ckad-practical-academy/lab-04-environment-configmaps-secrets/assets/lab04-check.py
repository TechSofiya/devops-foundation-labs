"""Verify configuration sources and what the running containers receive."""

from base64 import b64encode
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

NS = "ckad-config"
WORKER = "deployment/config-worker"
WORKER_BASELINE = Path("/tmp/ckad-lab04-worker-baseline.json")
ORIGINAL_TOKEN = "synthetic-inline-value"
ENV_UID = Path("/tmp/ckad-lab04-env-uid")
FILE_UID = Path("/tmp/ckad-lab04-file-uid")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def kubectl(*args, failure):
    result = subprocess.run(
        ["kubectl", "--request-timeout=5s", "-n", NS, *args],
        capture_output=True, text=True, timeout=6,
    )
    require(result.returncode == 0, failure)
    return result.stdout.strip()


def get(target, *, ignore_missing=False):
    extra = ("--ignore-not-found",) if ignore_missing else ()
    raw = kubectl("get", target, "-o", "json", *extra,
                  failure=f"Could not read {target} in {NS}. Check its name and namespace.")
    return json.loads(raw) if raw else None


def do_in(target, *command, failure):
    return kubectl("exec", target, "-c", "settings", "--", *command, failure=failure)


def ready_pod(name):
    pod = get(f"pod/{name}")
    require(not pod["metadata"].get("deletionTimestamp") and
            any(c["type"] == "Ready" and c["status"] == "True" for c in pod["status"].get("conditions", [])),
            f"Wait for {name} to be Ready. Use kubectl describe pod {name} -n {NS} and read its events.")
    return pod


def worker():
    deployment = get(WORKER)
    status = deployment.get("status", {})
    require(deployment["spec"]["replicas"] == 1
            and status.get("observedGeneration") == deployment["metadata"]["generation"]
            and all(status.get(key) == 1 for key in ("replicas", "updatedReplicas", "readyReplicas")),
            "Wait for config-worker to settle with one ready Pod. Check the rollout and Pod events.")
    return deployment


def settings(spec):
    return next((entry for entry in spec.get("containers", []) if entry["name"] == "settings"), {})


def variable(container, name):
    return next((entry for entry in container.get("env", []) if entry["name"] == name), {})


def worker_spec_without_token(deployment):
    spec = deepcopy(deployment["spec"])
    container = settings(spec["template"]["spec"])
    container["env"] = [entry for entry in container.get("env", []) if entry["name"] != "APP_TOKEN"]
    return spec


def reference(container, name, kind, obj, key):
    item = variable(container, name)
    ref = item.get("valueFrom", {}).get(kind, {})
    require("value" not in item and ref.get("name") == obj and ref.get("key") == key and not ref.get("optional"),
            f"Use a required {kind} from {obj}/{key} for {name}.")


def config(mode):
    data = get("configmap/app-settings").get("data", {})
    require(data.get("mode") == mode and data.get("LOG_LEVEL") == "info",
            f"Set app-settings data.mode to {mode} and keep LOG_LEVEL=info.")


def load_uid(path, obj, step):
    require(path.is_file(), f"Complete Step {step} CHECK to record the starting object.")
    require(path.read_text() == obj["metadata"]["uid"],
            f"The object from Step {step} was replaced. Follow the lesson's recovery guidance.")


def environment_pod():
    pod = ready_pod("config-env")
    container = settings(pod["spec"])
    reference(container, "APP_MODE", "configMapKeyRef", "app-settings", "mode")
    require(any(entry.get("configMapRef", {}).get("name") == "app-settings" and not entry.get("prefix")
                for entry in container.get("envFrom", [])), "Import app-settings through envFrom without a prefix.")
    mode = do_in("config-env", "printenv", "APP_MODE", "LOG_LEVEL",
                 failure="Could not read the two environment values. Check the config-env Pod.")
    require(mode.splitlines() == ["guided", "info"], "The original config-env process should show guided and info.")
    return pod


def file_pod(mode):
    pod = ready_pod("config-file")
    spec = pod["spec"]
    names = {v["name"] for v in spec.get("volumes", []) if v.get("configMap", {}).get("name") == "app-settings"}
    require(any(m["name"] in names and m["mountPath"] == "/etc/lab-settings" and not m.get("subPath")
                and not m.get("subPathExpr") for m in settings(spec).get("volumeMounts", [])),
            "Mount the app-settings volume as the whole /etc/lab-settings directory.")
    actual = do_in("config-file", "cat", "/etc/lab-settings/mode",
                   failure="Could not read the projected mode file. Check the volume and mount.")
    require(actual == mode, f"The mounted mode file should read {mode}. If it is updating, wait briefly and retry.")
    return pod


def token(target, name, expected):
    # Compare inside the container so the credential value is never printed.
    do_in(target, "sh", "-c", 'test "$(printenv "$1")" = "$2"', "check", name, expected,
          failure=f"The running container did not receive the expected synthetic {name} value.")


def worker_mode():
    expected = do_in(WORKER, "printenv", "APP_MODE", failure="Could not read the config-worker mode.")
    require(expected == "intro", "Keep APP_MODE=intro in the running config-worker.")


def main(step):
    if step == 1:
        deployment = worker()
        container = settings(deployment["spec"]["template"]["spec"])
        require(variable(container, "APP_MODE").get("value") == "intro", "Start with the literal APP_MODE=intro.")
        require(variable(container, "APP_TOKEN").get("value") == ORIGINAL_TOKEN,
                "Start with the supplied worker template before migrating its inline token.")
        worker_mode()
        token(WORKER, "APP_TOKEN", ORIGINAL_TOKEN)
        WORKER_BASELINE.write_text(json.dumps({
            "uid": deployment["metadata"]["uid"],
            "spec": worker_spec_without_token(deployment),
        }))
        return "The literal APP_MODE is visible in the original Deployment."
    if step == 2:
        config("guided")
        return "Both ConfigMap keys and values are present."
    if step == 3:
        config("guided")
        pod = environment_pod()
        ENV_UID.write_text(pod["metadata"]["uid"])
        return "Both ConfigMap references supplied the expected values to the container."
    if step == 4:
        pod = ready_pod("secret-env")
        reference(settings(pod["spec"]), "LAB_TOKEN", "secretKeyRef", "demo-access", "token")
        token("secret-env", "LAB_TOKEN", "synthetic-demo-value")
        return "The Pod received the synthetic token through its Secret reference."
    if step == 5:
        config("guided")
        load_uid(ENV_UID, environment_pod(), 3)
        pod = file_pod("guided")
        require(get("pod/config-mistake", ignore_missing=True) is None,
                "Remove the deliberate config-mistake Pod and keep the other Pods running.")
        FILE_UID.write_text(pod["metadata"]["uid"])
        return "The ConfigMap key is readable as a file and the original environment Pod is ready."
    if step == 6:
        config("updated")
        load_uid(ENV_UID, environment_pod(), 3)
        load_uid(FILE_UID, file_pod("updated"), 5)
        return "The same Pods show the old environment value and the updated mounted file."
    deployment = worker()
    require(WORKER_BASELINE.is_file(), "Complete Step 1 CHECK to record the starting Deployment.")
    baseline = json.loads(WORKER_BASELINE.read_text())
    require(baseline["uid"] == deployment["metadata"]["uid"],
            "The object from Step 1 was replaced. Follow the lesson's recovery guidance.")
    container = settings(deployment["spec"]["template"]["spec"])
    reference(container, "APP_TOKEN", "secretKeyRef", "deployment-access", "token")
    require(baseline["spec"] == worker_spec_without_token(deployment),
            "Keep the rest of the original Deployment spec. Change only the source of APP_TOKEN.")
    secret = get("secret/deployment-access")
    require(secret.get("data", {}).get("token") == b64encode(ORIGINAL_TOKEN.encode()).decode(),
            "Set deployment-access/token to the original inline value. This exercise preserves the credential.")
    worker_mode()
    token(WORKER, "APP_TOKEN", ORIGINAL_TOKEN)
    return "The original Deployment is ready and receives the unchanged token from the Secret."


try:
    print("PASS:", main(int(sys.argv[1])))
except (ValueError, KeyError, OSError, subprocess.TimeoutExpired) as error:
    print(f"Lab 04: {error}", file=sys.stderr)
    sys.exit(1)
