# Step 3 of 7 — Read ConfigMap values in a container

You can choose one key and name its environment variable, or import a whole ConfigMap with the original key names.

```text
app-settings / mode       ── configMapKeyRef ──> APP_MODE
app-settings / LOG_LEVEL  ── envFrom         ──> LOG_LEVEL
```

1. Read the supplied Pod file. Compare its two references.

   ```bash
   cat /root/lab04-env.yaml
   ```

   `env[].name` sets the variable name. `valueFrom.configMapKeyRef.name` identifies the ConfigMap, and `key` selects its entry. Here, key `mode` supplies variable `APP_MODE`. With `envFrom.configMapRef`, all keys in that ConfigMap are imported using their key names, including `LOG_LEVEL` and `mode`.

2. Apply the Pod and read the two intended variables.

   ```bash
   kubectl apply -f /root/lab04-env.yaml
   kubectl wait --for=condition=Ready pod/config-env -n ckad-config --timeout=60s
   kubectl exec config-env -n ckad-config -- printenv APP_MODE LOG_LEVEL
   ```

   Expect `guided` and `info`, in that order. The Pod reads both values when its container starts.

3. Click **CHECK** and leave `config-env` running. You'll compare this same Pod with a later ConfigMap update.

**Previous** · Step 2 of 7 — Create and inspect a ConfigMap

**Next** · Step 4 of 7 — Create and consume a synthetic Secret
