#!/usr/bin/env bash
set -euo pipefail

namespace=ckad-basics
image=docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5

fail() {
  printf '%s\n' "$1" >&2
  exit 1
}

get() {
  kubectl --request-timeout=5s get "$@" --ignore-not-found
}

check_pod() {
  local pod=$1 state images ready phase deleting controller
  state=$(get pod "$pod" -n "$namespace" -o 'jsonpath={.spec.containers[*].image}{"|"}{.status.conditions[?(@.type=="Ready")].status}{"|"}{.status.phase}{"|"}{.metadata.deletionTimestamp}{"|"}{.metadata.ownerReferences[?(@.controller==true)].kind}') ||
    fail "Could not read the Pod. Check the cluster connection, then retry CHECK."
  [[ -n "$state" ]] || fail "Pod $pod is missing from $namespace. Check its name and namespace."
  IFS='|' read -r images ready phase deleting controller <<< "$state"
  [[ "$images" == "$image" ]] || fail "Pod $pod must have one container using the complete pinned NGINX image reference shown in the lesson."
  [[ -z "$controller" ]] || fail "Pod $pod must be standalone. Its workload controller is $controller."
  [[ "$ready" == True && "$phase" == Running && -z "$deleting" ]] ||
    fail "Pod $pod is not ready. Use kubectl get pod $pod -n $namespace to see its status, then retry CHECK."
}

case "${1:-}" in
  namespace)
    phase=$(get namespace "$namespace" -o 'jsonpath={.status.phase}') ||
      fail "Could not read namespaces. Check the cluster connection, then retry CHECK."
    [[ "$phase" == Active ]] || fail "Create the $namespace namespace. It must be Active."
    printf 'PASS: namespace %s is Active.\n' "$namespace"
    ;;
  guided-pod)
    check_pod web-demo
    printf 'PASS: web-demo is ready in %s with the pinned image.\n' "$namespace"
    ;;
  practice-pod)
    check_pod web-practice
    printf 'PASS: web-practice is ready in %s with the pinned image.\n' "$namespace"
    ;;
  lifecycle)
    demo=$(get pod web-demo -n "$namespace" -o name) ||
      fail "Could not check whether web-demo is absent. Check the cluster connection, then retry CHECK."
    [[ -z "$demo" ]] || fail "web-demo still exists in $namespace. Wait for its deletion before retrying CHECK."
    check_pod web-practice
    printf 'PASS: web-demo is gone and web-practice is still ready.\n'
    ;;
  *) fail "Unknown Lab 01 checkpoint." ;;
esac
