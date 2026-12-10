# Step 7 of 7 — Move an inline Deployment value to a Secret

1. Create Secret `deployment-access` in `ckad-config` with key `token` and synthetic value `synthetic-practice-value`.
2. Change the **existing** `config-worker` Deployment so `APP_TOKEN` reads that key from the Secret. Keep the original Deployment and `APP_MODE=intro`.
3. Wait for the new worker, test for a populated token without printing it, and click **CHECK**. Use techniques you already practiced in Steps 1 and 4.

If you corrected the Secret after the worker started, replace only its managed Pod as in Lab 02. The new Pod receives the corrected environment value.

<details><summary>Hint 1 — Separate the value from the workload</summary>

Create the Secret first, then change the variable's source on the Deployment's container template.

</details>

<details><summary>Hint 2 — Find the right fields</summary>

Keep the `name: APP_TOKEN` environment entry. Replace its `value` with `valueFrom.secretKeyRef`. The Secret name, Secret key, and variable name serve different purposes.

</details>

<details><summary>Hint 3 — Edit and let the controller replace the Pod</summary>

Copy `/root/lab04-worker.yaml` to a new file. In the copy, replace only the literal APP_TOKEN entry as described. Apply the copied file and wait for `deployment/config-worker`.

</details>

<details><summary>Complete solution — Reference the Secret in place</summary>

1. Create the synthetic Secret and edit a copy of the worker manifest.

   ```bash
   kubectl create secret generic deployment-access -n ckad-config \
     --from-literal=token=synthetic-practice-value
   cp /root/lab04-worker.yaml /root/lab04-worker-edited.yaml
   vi /root/lab04-worker-edited.yaml
   ```

   Replace only the `APP_TOKEN` entry under the container's `env` list.

   ```yaml
   - name: APP_TOKEN
     valueFrom:
       secretKeyRef:
         name: deployment-access
         key: token
   ```

2. Apply the change to the same Deployment and verify the new container can see the variable.

   ```bash
   kubectl apply -f /root/lab04-worker-edited.yaml
   kubectl rollout status deployment/config-worker -n ckad-config --timeout=60s
   kubectl exec deployment/config-worker -n ckad-config -- sh -c 'test -n "$APP_TOKEN"' &&
     printf 'Token is present\n'
   ```

   Expect `Token is present`. The Deployment remains the same object while Kubernetes starts a Pod from the updated template.

</details>

**Previous** · Step 6 of 7 — Observe two different update paths

**Next** · Lab 04 completion
