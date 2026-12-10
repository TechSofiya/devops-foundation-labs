"""Check Service wiring and exercise the actual HTTP paths."""

import ipaddress
import json
import subprocess
import sys
import time
from urllib.request import ProxyHandler, build_opener

NS = "ckad-networking"
PAGE = "Welcome to nginx!"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def kubectl(*args, failure):
    result = subprocess.run(
        ["kubectl", "--request-timeout=5s", "-n", NS, *args],
        capture_output=True, text=True, timeout=6,
    )
    require(result.returncode == 0, failure)
    return result.stdout


def get(*target):
    return json.loads(kubectl("get", *target, "-o", "json",
                              failure=f"Could not read {' '.join(target)}. Check the name and namespace."))


def check_service(name, service_type, port):
    spec = get("service", name)["spec"]
    require(spec["type"] == service_type and spec.get("clusterIP") not in {None, "None", ""},
            f"Use a {service_type} Service with a ClusterIP for {name}.")
    require(spec.get("selector", {}).get("app") == "web-gateway",
            f"Compare the {name} selector with the web-gateway Pod labels.")
    port_spec = next((p for p in spec["ports"] if p["port"] == port and p["protocol"] == "TCP"), None)
    require(port_spec is not None, f"{name} should provide TCP on port {port}.")
    slices = get("endpointslices", "-l", f"kubernetes.io/service-name={name}")["items"]
    require(any(
        any(p.get("port") == 80 and p.get("protocol") == "TCP" for p in entry.get("ports", []))
        and any(endpoint.get("conditions", {}).get("ready") is True and endpoint.get("addresses")
                for endpoint in entry.get("endpoints", []))
        for entry in slices
    ), f"No ready endpoint on port 80 for {name}. Check the selector, target port and Pod readiness.")
    return port_spec


def from_client(name, port):
    client = get("pod", "net-client")
    require(any(c["type"] == "Ready" and c["status"] == "True"
                for c in client.get("status", {}).get("conditions", [])), "Wait for net-client to be Ready.")
    for attempt in range(3):
        try:
            body = kubectl("exec", "net-client", "--", "wget", "-q", "-T", "3", "-O", "-",
                           f"http://{name}:{port}/", failure=f"HTTP request to {name}:{port} failed from net-client. "
                           "Confirm DNS, ports, EndpointSlices and connectivity.")
            break
        except (ValueError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(1)
    require(PAGE in body, f"The response through {name} should contain the NGINX welcome page.")


def from_node(port_spec):
    port = port_spec.get("nodePort")
    require(port, "The Service needs an allocated nodePort.")
    addresses = [address["address"] for node in get("nodes")["items"]
                 for address in node["status"].get("addresses", []) if address["type"] == "InternalIP"]
    require(addresses, "Could not find an InternalIP on the lab node.")
    address = ipaddress.ip_address(addresses[0])
    host = f"[{address}]" if address.version == 6 else str(address)
    url = f"http://{host}:{port}/"
    opener = build_opener(ProxyHandler({}))
    for attempt in range(3):
        try:
            with opener.open(url, timeout=3) as response:
                status, body = response.status, response.read(65536).decode(errors="replace")
            break
        except OSError as error:
            if attempt == 2:
                raise ValueError(f"Could not reach the application at {url}. Check the NodePort and its backends.") from error
            time.sleep(1)
    require(status == 200 and PAGE in body, f"Expected the NGINX page through {url}.")
    return url


def main(step):
    if step == 1:
        deployment = get("deployment", "web-gateway")
        require(deployment.get("status", {}).get("readyReplicas", 0) >= 1,
                "Wait for the web-gateway Deployment to have a ready Pod.")
        return "The backend Deployment has a ready Pod."
    if step in (2, 5):
        check_service("web-internal", "ClusterIP", 8080)
        if step == 5:
            from_client("web-internal", 8080)
            return "The client resolved the Service name and received the NGINX page."
        return "The ClusterIP Service maps to a ready backend on port 80."
    if step == 6:
        url = from_node(check_service("web-node", "NodePort", 8080))
        return f"HTTP 200 and the NGINX page through the actual NodePort at {url}."
    check_service("web-internal", "ClusterIP", 8080)
    check_service("web-node", "NodePort", 8080)
    check_service("review-web", "ClusterIP", 8081)
    from_client("review-web", 8081)
    return "The repaired Service returns the NGINX page while the guided Services are intact."


try:
    print("PASS:", main(int(sys.argv[1])))
except (ValueError, KeyError, OSError, subprocess.TimeoutExpired) as error:
    print(f"Lab 03: {error}", file=sys.stderr)
    sys.exit(1)
