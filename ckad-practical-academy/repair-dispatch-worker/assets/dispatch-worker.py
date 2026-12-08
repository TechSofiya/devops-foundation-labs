"""A dispatch worker that reads its queue status using its own Kubernetes identity."""

import json
import os
from pathlib import Path
import ssl
import sys
import time
from urllib import error, request


ACCOUNT = Path("/var/run/secrets/kubernetes.io/serviceaccount")
API = "https://kubernetes.default.svc"
NAMESPACE = "dispatch-pilot"
QUEUE = "dispatch-queue"


def check_config():
    return (
        os.getenv("DISPATCH_QUEUE") == QUEUE
        and os.getenv("DISPATCH_TOKEN") == "training-dispatch-token"
    )


def get_api(path, read_json=False):
    token = (ACCOUNT / "token").read_text().strip()
    tls = ssl.create_default_context(cafile=str(ACCOUNT / "ca.crt"))
    call = request.Request(API + path, headers={"Authorization": "Bearer " + token})
    try:
        with request.urlopen(call, context=tls, timeout=2) as response:
            body = json.load(response) if read_json else {}
            return response.status, body
    except error.HTTPError as exc:
        with exc:
            # Read diagnostics for the queue request only. Never read denied or
            # unexpectedly accessible fixtures such as the Secret in check_access.
            body = json.load(exc) if read_json and exc.code == 403 else {}
            return exc.code, body


def queue_status():
    path = f"/api/v1/namespaces/{NAMESPACE}/configmaps/{QUEUE}"
    status, body = get_api(path, read_json=True)
    return {
        "request": f"get configmaps/{QUEUE} in {NAMESPACE}",
        "status": status,
        "message": body.get("message", ""),
        "mode": body.get("data", {}).get("mode"),
    }


def check_access():
    api_path = f"/api/v1/namespaces/{NAMESPACE}"
    paths = {
        "other ConfigMap": f"{api_path}/configmaps/dispatch-notes",
        "ConfigMap collection": f"{api_path}/configmaps?limit=1",
        "Secret": f"{api_path}/secrets/dispatch-credentials",
        "ConfigMap in another namespace": f"/api/v1/namespaces/default/configmaps/{QUEUE}",
    }
    return {
        "queue": queue_status(),
        "boundaries": {name: get_api(path)[0] for name, path in paths.items()},
        "identity": process_identity(),
    }


def process_identity():
    keys = {"Uid", "Gid", "NoNewPrivs", "CapBnd", "CapEff", "Seccomp"}
    fields = {}
    for line in Path("/proc/1/status").read_text().splitlines():
        key, _, value = line.partition(":")
        if key in keys:
            fields[key] = value.split()
    return fields


def main():
    if not check_config():
        print("Worker configuration does not match the dispatch contract.", flush=True)
        return 1

    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    if mode == "config":
        print("configuration ready")
        return 0

    probes = {"queue": queue_status, "access": check_access}
    if mode in probes:
        print(json.dumps(probes[mode]()))
        return 0

    if mode != "run":
        return 2

    previous = None
    while True:
        try:
            observed = queue_status()
        except (OSError, ValueError):
            observed = {"message": "Dispatch API request failed. Check API access and the mounted ServiceAccount token."}
        if observed != previous:
            print(json.dumps(observed), flush=True)
            previous = observed
        time.sleep(4)


if __name__ == "__main__":
    sys.exit(main())
