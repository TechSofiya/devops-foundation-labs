# Step 2 of 7 — Create and inspect a ConfigMap

A **ConfigMap** stores named settings separately from workloads. A **key** identifies one setting. Its value holds the text that a workload can consume.

1. Create a ConfigMap with two non-secret settings.

   ```bash
   kubectl create configmap app-settings -n ckad-config \
     --from-literal=mode=guided --from-literal=LOG_LEVEL=info
   ```

   The value after each `--from-literal` has the form `key=value`. Expect `configmap/app-settings created`.

2. Inspect its data.

   ```bash
   kubectl get configmap app-settings -n ckad-config -o yaml
   ```

   Find `data:`, with keys `mode` and `LOG_LEVEL`. This object exists separately from the running Pod. Apps receive its values only when their templates refer to it.

3. Click **CHECK** to verify the two keys and values. If a value needs fixing, open the live ConfigMap with `kubectl edit configmap app-settings -n ckad-config` and edit the entry under `data`.

**Previous** · Step 1 of 7 — Set a literal environment variable

**Next** · Step 3 of 7 — Read ConfigMap values in a container
