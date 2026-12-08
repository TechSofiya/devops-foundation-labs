# Grant only the required access

The worker should be able to read its own queue. A dedicated identity keeps that permission scoped to this application.

```text
Deployment → Pod → ServiceAccount (who)
                         ↑
                    RoleBinding ──→ Role (which verb, resource, and name)
                         all in dispatch-pilot
```

**Your task**

- Create ServiceAccount `dispatch-worker`.
- Create Role `dispatch-queue-reader` for `get` on exactly one core API ConfigMap, `dispatch-queue`. Create RoleBinding `dispatch-queue-reader` that binds this Role to only the worker's ServiceAccount.
- Update the existing Deployment so its replacement Pod uses the new account.
- Confirm the worker reads the queue. It should still be denied access to other ConfigMaps, list requests, Secrets, and the queue name in another namespace. Keep the default account's permissions intact.

<details><summary>Hint 1 · Trace the relationship first</summary>

The Pod template chooses its identity. The Role describes the permitted action and the binding connects the two. Check each object reference and namespace, then go back to the workload logs.

</details>

<details><summary>Hint 2 · Scope the rule and assign the account</summary>

`resourceNames` limits a rule to named objects. In a RoleBinding manifest, use `roleRef` for the Role and `subjects` for the ServiceAccount. For a CLI route, see `kubectl create role --help` for `--resource-name` and `kubectl create rolebinding --help` for `--serviceaccount`. To change the Pod template, use `kubectl set serviceaccount …` or edit `spec.template.spec.serviceAccountName`.

</details>

<details><summary>Complete solution · Bind one named permission</summary>

```bash
kubectl -n dispatch-pilot create serviceaccount dispatch-worker
kubectl -n dispatch-pilot create role dispatch-queue-reader \
  --verb=get --resource=configmaps --resource-name=dispatch-queue
kubectl -n dispatch-pilot create rolebinding dispatch-queue-reader \
  --role=dispatch-queue-reader --serviceaccount=dispatch-pilot:dispatch-worker
kubectl -n dispatch-pilot set serviceaccount deployment/dispatch-worker dispatch-worker
kubectl -n dispatch-pilot rollout status deployment/dispatch-worker --timeout=60s
kubectl -n dispatch-pilot logs deployment/dispatch-worker -c worker --tail=10
```

The worker's new token identifies it to the API. Its request should now report HTTP 200 and the queue mode `accepting`. CHECK uses that same in-Pod identity to test allowed and denied requests. If you created a binding with the wrong `roleRef`, replace just that binding in `dispatch-pilot`. Kubernetes keeps the binding's role reference immutable.

</details>

### Engineering takeaway

A dedicated workload identity makes permissions easier to reason about. Prove both the intended operation and the access that should stay denied.
