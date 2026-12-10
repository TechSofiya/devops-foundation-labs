"""Live checks for the Deployments lesson."""

import json
from pathlib import Path
import subprocess
import sys

NS = "ckad-deployments"
IMAGE = "docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5"
SNAPSHOT = Path("/tmp/ckad-lab02-pods.json")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def get(*target):
    proc = subprocess.run(
        ["kubectl", "--request-timeout=4s", "-n", NS, "get", *target, "-o", "json"],
        capture_output=True, text=True, timeout=5,
    )
    require(proc.returncode == 0, f"Could not read {' '.join(target)} in {NS}. Check the name and namespace.")
    return json.loads(proc.stdout)


def owned_by(obj, owners):
    return any(ref.get("controller") and ref["uid"] in owners
               for ref in obj["metadata"].get("ownerReferences", []))


def deployment(name, replicas, track=None):
    obj = get("deployment", name)
    spec = obj["spec"]
    require(spec["replicas"] == replicas, f"Request {replicas} replicas on Deployment {name}.")
    template = spec["template"]
    labels = template["metadata"].get("labels", {})
    require(labels.get("app") == name and spec["selector"].get("matchLabels", {}).get("app") == name,
            f"Use app={name} on the Pod template and in the Deployment selector.")
    require(any(container["image"] == IMAGE for container in template["spec"]["containers"]),
            "Use the pinned NGINX image shown in the lab.")
    if track:
        require(labels.get("track") == track, f"Set track={track} on the Pod template.")
    status = obj.get("status", {})
    require(status.get("observedGeneration") == obj["metadata"]["generation"]
            and all(status.get(key) == replicas for key in ("replicas", "updatedReplicas", "readyReplicas")),
            f"Wait for {name} to settle with {replicas} ready Pods. Inspect rollout status and Pod events.")
    uid = obj["metadata"]["uid"]
    sets = {item["metadata"]["uid"] for item in get("replicasets", "-l", f"app={name}")["items"]
            if owned_by(item, {uid})}
    pods = [item for item in get("pods", "-l", f"app={name}")["items"]
            if owned_by(item, sets) and not item["metadata"].get("deletionTimestamp")]
    require(len(pods) == replicas and all(
        any(c["type"] == "Ready" and c["status"] == "True" for c in p["status"].get("conditions", []))
        and any(c["image"] == IMAGE for c in p["spec"]["containers"])
        and (track is None or p["metadata"].get("labels", {}).get("track") == track)
        for p in pods
    ), "The Deployment's own Pods must be ready with the required image and labels.")
    return uid, {p["metadata"]["uid"] for p in pods}


def main(step):
    if step == 1:
        require(get("namespace", NS)["status"]["phase"] == "Active", f"Create the active namespace {NS}.")
        return "The lab namespace is active."
    if step == 2:
        deployment("lesson-web", 1)
        return "The Deployment owns a ready NGINX Pod through a ReplicaSet."
    if step == 4:
        deployment("lesson-web", 1, "guided")
        return "The ready Pod has the edited template label."
    uid, ids = deployment("lesson-web", 2, "guided")
    if step == 5:
        SNAPSHOT.write_text(json.dumps({"deployment": uid, "pods": sorted(ids)}))
        return "Two replicas are ready. Their Pod UIDs have been recorded."
    require(SNAPSHOT.exists(), "Complete CHECK on Step 5 to record the two starting Pods.")
    initial = json.loads(SNAPSHOT.read_text())
    require(initial["deployment"] == uid, "Keep the same guided Deployment. Use Step 5 again if you recreated it.")
    require(ids - set(initial["pods"]), "No replacement Pod is visible yet. Delete one guided Pod and wait for its replacement.")
    if step == 6:
        return "A new managed Pod UID is visible and two Pods are ready."
    deployment("practice-web", 2, "practice")
    return "Both Deployments have their own two ready Pods."


try:
    print("PASS:", main(int(sys.argv[1])))
except (ValueError, KeyError, OSError, subprocess.TimeoutExpired) as error:
    print(f"Lab 02: {error}", file=sys.stderr)
    sys.exit(1)
