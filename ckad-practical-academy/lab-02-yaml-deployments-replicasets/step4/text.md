# Step 4 of 7 — Match labels and edit the Pod template

A **label** is a key and value attached to an object. A **selector** matches labels. This Deployment selects Pods with `app: lesson-web`, so the Pod template must include that pair. `team: foundations` labels the Deployment object itself. A template label such as `track` is attached to new Pods.

1. Compare labels before editing.

   ```bash
   kubectl get deployment lesson-web -n ckad-deployments --show-labels
   kubectl get pods -n ckad-deployments -l app=lesson-web --show-labels
   ```

   `-l` filters the results by a label. Expect `team=foundations` on the Deployment and `app=lesson-web,track=starter` among the Pod labels.

2. Copy the supplied file and change just `track: starter` to `track: guided`. Keep both `app: lesson-web` entries. Kubernetes treats an existing Deployment selector as immutable.

   ```bash
   cp /root/lab02-web.yaml /root/lab02-edited.yaml
   vi /root/lab02-edited.yaml
   ```

   In `vi`, move to the `track` line, press `i` to enter insert mode, and edit the value. Press **Esc**, type `:wq`, and press **Enter** to save and exit. Use `:q!` after **Esc** to abandon edits. Keep the indentation as shown in Step 1.

3. Apply the edit and check the replacement Pod.

   ```bash
   kubectl apply -f /root/lab02-edited.yaml
   kubectl rollout status deployment/lesson-web -n ckad-deployments --timeout=60s
   kubectl get pods -n ckad-deployments -l app=lesson-web --show-labels
   ```

   After the Deployment settles, expect `track=guided` on its ready Pod. A template edit changes what Kubernetes creates. If it fails, compare your edit with the original file and fix the changed field.

4. Click **CHECK** to verify the template label reached the live Pod.

**Previous** · Step 3 of 7 — Trace Deployment ownership

**Next** · Step 5 of 7 — Scale the Deployment
