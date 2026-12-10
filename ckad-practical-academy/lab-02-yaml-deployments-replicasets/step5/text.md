# Step 5 of 7 — Scale the Deployment

**Scaling** means changing how many copies are requested. Change the count on the Deployment so its controller can act on it.

1. Request two copies and wait for both.

   ```bash
   kubectl scale deployment lesson-web -n ckad-deployments --replicas=2
   kubectl rollout status deployment/lesson-web -n ckad-deployments --timeout=60s
   kubectl get pods -n ckad-deployments -l app=lesson-web
   ```

   `--replicas=2` updates the live desired count. Expect two ready Pod rows. The saved YAML still says one replica. Record two there if you intend to keep using the file as the source of desired state.

2. Click **CHECK** while both Pods are ready. This records their unique IDs for the replacement exercise. Complete this checkpoint before deleting a Pod.

**Previous** · Step 4 of 7 — Match labels and edit the Pod template

**Next** · Step 6 of 7 — Predict and observe Pod replacement
