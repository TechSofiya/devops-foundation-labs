# Step 4 of 7 — Create and consume a synthetic Secret

A **Secret** is the Kubernetes object for sensitive configuration. It separates values such as tokens from application manifests. Kubernetes can represent Secret data in **base64**, a way of writing bytes as text. Anyone who has the encoded bytes can decode them.

1. Create a Secret with a synthetic token. Use only this training value.

   ```bash
   kubectl create secret generic demo-access -n ckad-config \
     --from-literal=token=synthetic-demo-value
   kubectl describe secret demo-access -n ckad-config
   ```

   `generic` makes a generic Secret. In `describe`, find the `token` key and its byte count. That view omits the value.

2. Read the supplied Pod manifest, then apply it.

   ```bash
   cat /root/lab04-secret.yaml
   kubectl apply -f /root/lab04-secret.yaml
   kubectl wait --for=condition=Ready pod/secret-env -n ckad-config --timeout=60s
   ```

   `valueFrom.secretKeyRef` names Secret `demo-access` and reads key `token` into variable `LAB_TOKEN`.

3. Test that the variable is present without printing it.

   ```bash
   kubectl exec secret-env -n ckad-config -- sh -c 'test -n "$LAB_TOKEN"' &&
     printf 'Token is present\n'
   ```

   `sh -c` evaluates the quoted command inside the container. `test -n` succeeds for nonempty text. `&&` runs `printf` only if that test succeeds. Expect `Token is present`.

4. Click **CHECK** to verify the reference and what the container receives.

**Previous** · Step 3 of 7 — Read ConfigMap values in a container

**Next** · Step 5 of 7 — Mount settings and diagnose a missing key
