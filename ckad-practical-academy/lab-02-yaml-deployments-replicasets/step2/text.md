# Step 2 of 7 — Generate YAML and apply a Deployment

**Imperative** commands ask for a specific action, such as creating a named resource. In a **declarative** workflow, you write the desired state in a file and apply the file. Use both workflows here.

1. Generate sample YAML without creating anything. The redirect `>` writes the result to a local file.

   ```bash
   kubectl create deployment lesson-web -n ckad-deployments \
     --image=docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5 \
     --replicas=1 --port=80 --dry-run=client -o yaml > /root/lab02-generated.yaml
   cat /root/lab02-generated.yaml
   ```

   `--replicas=1` sets the desired Pod count. Look for `replicas: 1` under `spec`. `--dry-run=client` generates the object locally and `-o yaml` prints its YAML. Check the Deployment's selector and container image too. The supplied manifest includes additional teaching labels.

2. Apply the supplied manifest and wait for Kubernetes to bring the desired Pods up.

   ```bash
   kubectl apply -f /root/lab02-web.yaml
   kubectl rollout status deployment/lesson-web -n ckad-deployments --timeout=60s
   ```

   `-f` names the file to submit. `rollout status` waits for the Deployment's Pods to come up, with a one-minute limit. Expect `deployment.apps/lesson-web created` and then `deployment "lesson-web" successfully rolled out`. If it times out, list the Pods with `kubectl get pods -n ckad-deployments`. Replace the `POD_NAME` placeholder below with the actual name of a `lesson-web` Pod before running the command to inspect its events.

   ```text
   kubectl describe pod POD_NAME -n ckad-deployments
   ```

3. Click **CHECK** to verify the Deployment and its ready managed Pod.

**Previous** · Step 1 of 7 — Read a Kubernetes manifest

**Next** · Step 3 of 7 — Trace Deployment ownership
