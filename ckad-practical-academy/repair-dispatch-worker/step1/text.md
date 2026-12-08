# Restore configuration

The new Pod is failing before the worker can start. Trace its configuration to find the missing objects and incorrect references.

```text
ConfigMap key ──→ configMapKeyRef ──→ worker's queue setting
Secret key    ──→ secretKeyRef    ──→ worker's credential
                                      kubelet injects both at startup
```

**Your task**

- In `dispatch-pilot`, create ConfigMap `dispatch-settings` with `queue=dispatch-queue`.
- Create Secret `dispatch-credentials` with the synthetic entry `token=training-dispatch-token`.
- Repair the existing worker template so `DISPATCH_QUEUE` and `DISPATCH_TOKEN` use their respective key references. Wait for the new Pod to become Ready. Leave the API permissions for the next checkpoint.
- Use Pod events to explain why the worker previously could not start. Keep the synthetic token out of logs and terminal output.

<details><summary>Hint 1 · Follow the object references</summary>

Read the Pod's **Events**, then inspect the Deployment's environment entries. Check the object's kind, namespace, name, and key separately.

</details>

<details><summary>Hint 2 · Commands and field names</summary>

```bash
kubectl -n dispatch-pilot get pods
kubectl -n dispatch-pilot describe pod <worker-pod>
kubectl -n dispatch-pilot get deployment dispatch-worker -o yaml
```

Use `kubectl create configmap … --from-literal=…` and `kubectl create secret generic … --from-literal=…`. In each existing `valueFrom` block, repair the nested `name` and `key` for the corresponding reference.

</details>

<details><summary>Complete solution · Create the objects and repair the template</summary>

```bash
kubectl -n dispatch-pilot create configmap dispatch-settings --from-literal=queue=dispatch-queue
kubectl -n dispatch-pilot create secret generic dispatch-credentials --from-literal=token=training-dispatch-token
kubectl -n dispatch-pilot edit deployment dispatch-worker
```

Set the `env` list under the `worker` container in `spec.template.spec.containers` to the following.

```yaml
env:
  - name: DISPATCH_QUEUE
    valueFrom:
      configMapKeyRef:
        name: dispatch-settings
        key: queue
  - name: DISPATCH_TOKEN
    valueFrom:
      secretKeyRef:
        name: dispatch-credentials
        key: token
```

```bash
kubectl -n dispatch-pilot rollout status deployment/dispatch-worker --timeout=60s
```

Saving the Pod template starts a rollout. The kubelet can now resolve the two keys and pass the values to the new worker. CHECK reads the references and exercises the live worker's configuration without displaying either value.

</details>

### Engineering takeaway

Kubernetes resolves required environment references before the process starts. A missing key can leave a Pod unable to start even when the image and Deployment are valid.
