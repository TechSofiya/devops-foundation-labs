# Step 5 of 7 — Mount settings and diagnose a missing key

A **volume** makes files available inside a Pod. A ConfigMap-backed volume turns keys into files. The Pod's `volumes` entry selects the object. A container's `volumeMounts` entry uses the same volume name and chooses where its files appear.

1. Read and apply the mounted example.

   ```bash
   cat /root/lab04-volume.yaml
   kubectl apply -f /root/lab04-volume.yaml
   kubectl wait --for=condition=Ready pod/config-file -n ckad-config --timeout=60s
   kubectl exec config-file -n ckad-config -- cat /etc/lab-settings/mode
   ```

   The ConfigMap's `mode` key is now a file in `/etc/lab-settings`. Expect `guided`. This Pod mounts the directory and does not need to put its file contents into environment variables.

2. Create one deliberately broken Pod, then inspect its events.

   ```bash
   kubectl apply -f /root/lab04-mistake.yaml
   kubectl get pod config-mistake -n ckad-config
   kubectl describe pod config-mistake -n ckad-config
   ```

   If it is still starting, rerun `describe` after a few seconds. The kubelet cannot start this container because its required key `mood` is absent from `app-settings`. Look for `CreateContainerConfigError` and an event saying the key could not be found. If the object name were wrong, the event would identify the missing ConfigMap instead. Check the object name, key, and namespace separately.

3. Remove only the demonstration fault. Keep both working Pods.

   ```bash
   kubectl delete pod config-mistake -n ckad-config --timeout=60s
   ```

4. Click **CHECK** to verify the mounted file, the earlier environment Pod, and removal of the broken Pod.

**Previous** · Step 4 of 7 — Create and consume a synthetic Secret

**Next** · Step 6 of 7 — Observe two different update paths
