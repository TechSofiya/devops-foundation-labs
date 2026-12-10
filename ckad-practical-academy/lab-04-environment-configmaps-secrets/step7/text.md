# Step 7 of 7 — Move an inline Deployment value to a Secret

1. Inspect the **existing** `config-worker` Deployment in `ckad-config` and find its inline synthetic `APP_TOKEN` under the `settings` container. Create Secret `deployment-access` with key `token` and that exact value.
2. Update the Deployment in place so `APP_TOKEN` reads that key from the Secret. Keep the Deployment UID and all other settings, including `APP_MODE=intro`. The credential should stay the same throughout the migration.
3. Wait for the updated worker and verify that it receives the original token without displaying it. Confirm the worker is ready and its mode is still `intro`, then click **CHECK**.

If you corrected the Secret after the worker started, replace only its managed Pod as in Lab 02. The new Pod receives the corrected environment value. You can look up the original synthetic value in `/root/lab04-worker.yaml` if you've already removed it from the live template. If you deleted the Deployment, reapply that starting manifest and redo Step 1 **CHECK** before retrying the migration.

<details><summary>Hint 1 — Separate the value from the workload</summary>

Read the current `APP_TOKEN` value from the live Deployment's container template before editing it. Use that value to create the Secret first.

</details>

<details><summary>Hint 2 — Find the right fields</summary>

Keep the `name: APP_TOKEN` environment entry. Replace its `value` with `valueFrom.secretKeyRef`. The Secret name, Secret key, and variable name serve different purposes.

</details>

<details><summary>Hint 3 — Edit and let the controller replace the Pod</summary>

Edit `deployment/config-worker` in place with `kubectl edit`. Replace only the literal value under `APP_TOKEN`, then wait for the rollout. Compare the new container's token with the original value using a shell test that prints only a success message.

</details>

<details><summary>Complete solution — Reference the Secret in place</summary>

1. Capture the inline token and put that value in the Secret.

   ```bash
   inline_token=$(kubectl get deployment config-worker -n ckad-config \
     -o jsonpath='{.spec.template.spec.containers[?(@.name=="settings")].env[?(@.name=="APP_TOKEN")].value}')
   test -n "$inline_token" && \
   kubectl create secret generic deployment-access -n ckad-config \
     --from-literal="token=$inline_token"
   ```

   The JSONPath selects the `APP_TOKEN` entry's literal `value` from the live template. The shell stores the result in `inline_token` without printing it. The test prevents creating the Secret with an empty value. Expect `secret/deployment-access created` before continuing.

2. Edit the live Deployment. Replace only the `APP_TOKEN` entry under the container's `env` list, keeping the original indentation.

   ```bash
   kubectl edit deployment config-worker -n ckad-config
   ```

   ```yaml
   - name: APP_TOKEN
     valueFrom:
       secretKeyRef:
         name: deployment-access
         key: token
   ```

3. After saving, wait for the new Pod and compare its token with the captured value. Use the same terminal session so `inline_token` is still set.

   ```bash
   kubectl rollout status deployment/config-worker -n ckad-config --timeout=60s
   kubectl exec deployment/config-worker -n ckad-config -- \
     sh -c 'test "$APP_TOKEN" = "$1" && test "$APP_MODE" = intro' sh "$inline_token" &&
     printf 'Original token and mode match\n'
   ```

   Expect `Original token and mode match`. The test compares values inside the container. The Deployment keeps its identity while Kubernetes starts a Pod from the updated template. Click **CHECK**.

</details>

**Previous** · Step 6 of 7 — Observe two different update paths

**Next** · Lab 04 completion
