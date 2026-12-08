# Diagnose the denied API request

The worker starts, but the team still sees no dispatch updates. A running process can reach the Kubernetes API and still lack permission for a particular operation. Read the error before deciding what to change.

**Your task**

Read the current worker's log, find the failed request, and record the original Kubernetes caller, verb, plural resource type, and target in `/root/dispatch-diagnosis.txt`. Put each finding on its own line in this format. Use the caller's full identity and `namespace/name` for the target.

```text
identity=...
verb=...
resource=...
target=...
```

At this checkpoint the denial is evidence. You'll remediate it in the next checkpoint.

<details><summary>Hint 1 · Find the failing layer</summary>

Look at the `worker` container's logs. Find the API response code and message. Which parts describe the caller and the action it attempted?

</details>

<details><summary>Hint 2 · Read the log and compare with the Pod</summary>

```bash
kubectl -n dispatch-pilot logs deployment/dispatch-worker -c worker --tail=10
kubectl -n dispatch-pilot get pods -l app=dispatch-worker -o custom-columns='POD:.metadata.name,ACCOUNT:.spec.serviceAccountName'
```

A Kubernetes ServiceAccount's full identity has the form `system:serviceaccount:<namespace>:<account>`. If logs have just started, retry after a few seconds. Use the Kubernetes API message for the verb and the resource.

</details>

<details><summary>Complete solution · Record the evidence</summary>

```bash
cat >/root/dispatch-diagnosis.txt <<'REPORT'
identity=system:serviceaccount:dispatch-pilot:default
verb=get
resource=configmaps
target=dispatch-pilot/dispatch-queue
REPORT
```

The API returned HTTP 403 and identified the namespace's default ServiceAccount. The request reached authorization and was refused for that caller. The record captures precisely what should be granted to the worker's own identity.

</details>

### Engineering takeaway

A named caller and a denied action point to authorization. The request identifies the permission to investigate.
