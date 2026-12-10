# Step 7 of 7 — Create an independent Deployment

1. Create `practice-web` in `ckad-deployments` with two replicas using the same pinned NGINX image as `lesson-web`.
2. Use `app: practice-web` in the selector and Pod template. Give the Pod template `track: practice`. Keep the guided Deployment running.
3. Confirm two ready managed Pods, inspect their labels, then click **CHECK**.

<details><summary>Hint 1 — Start from the working structure</summary>

Copy the original Deployment manifest so you can change the new workload without changing the guided one.

</details>

<details><summary>Hint 2 — Find the fields you need</summary>

Look at `metadata.name`, `spec.replicas`, the two `app` label entries, and `spec.template.metadata.labels.track`. Leave the namespace and image as demonstrated.

</details>

<details><summary>Hint 3 — Prepare, apply, then inspect</summary>

Copy `/root/lab02-web.yaml` to a new file and edit it with `vi`. Update the name, both `app` values, replica count, and `track`. Apply the copied file and wait for `deployment/practice-web` as before.

</details>

<details><summary>Complete solution — Create the second Deployment</summary>

1. Copy the known-good manifest and make the field changes listed in Hint 3.

   ```bash
   cp /root/lab02-web.yaml /root/lab02-practice.yaml
   vi /root/lab02-practice.yaml
   ```

   Use `name: practice-web`, `replicas: 2`, `app: practice-web` in both locations, and `track: practice`.

2. Apply and inspect it.

   ```bash
   kubectl apply -f /root/lab02-practice.yaml
   kubectl rollout status deployment/practice-web -n ckad-deployments --timeout=60s
   kubectl get pods -n ckad-deployments -l app=practice-web --show-labels
   ```

   Two ready rows with the requested labels show the controller applied your template independently of `lesson-web`.

</details>

**Previous** · Step 6 of 7 — Predict and observe Pod replacement

**Next** · Lab 02 completion
