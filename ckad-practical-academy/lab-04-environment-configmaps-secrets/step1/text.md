# Step 1 of 7 — Set a literal environment variable

An **environment variable** is a name and value that a process receives at startup. Keeping values outside the image lets you run the same image with different settings. A **literal** is a value written directly into the template.

1. Create the namespace and read the supplied Deployment.

   ```bash
   kubectl create namespace ckad-config
   cat /root/lab04-worker.yaml
   ```

   Find the container's `env` list. `name: APP_MODE` names the variable and `value: intro` supplies the literal value. The template also has an inline synthetic `APP_TOKEN` for the final exercise. In real workloads, keep credentials out of committed manifests.

2. Start the worker and print just its non-sensitive mode.

   ```bash
   kubectl apply -f /root/lab04-worker.yaml
   kubectl rollout status deployment/config-worker -n ckad-config --timeout=60s
   kubectl exec deployment/config-worker -n ckad-config -- printenv APP_MODE
   ```

   Using `deployment/config-worker` with `exec` selects a Pod managed by that Deployment. `printenv APP_MODE` prints only the selected variable. Expect `intro`.

3. Click **CHECK** to confirm the live environment and record the Deployment's identity and configuration. Keep that Deployment for the last step.

**Previous** · Lab 04 introduction

**Next** · Step 2 of 7 — Create and inspect a ConfigMap
