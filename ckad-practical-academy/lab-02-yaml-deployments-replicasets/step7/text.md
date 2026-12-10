# Step 7 of 7 — Create an independent Deployment

1. Generate a new Deployment manifest into your own file using the client-side dry run from Step 2. Use `practice-web` in `ckad-deployments` with two replicas and the same pinned NGINX image as `lesson-web`.
2. Inspect the generated YAML. Check the name, namespace, replica count, image, and matching `app: practice-web` values in the selector and Pod template. Edit the Pod template to add `track: practice` alongside its `app` label.
3. Apply your manifest and keep the guided Deployment running. Confirm your new Deployment owns two ready Pods, inspect their labels, then click **CHECK**.

<details><summary>Hint 1 — Generate your starting YAML</summary>

Use `kubectl create deployment` as in Step 2. Set the new name and use `--replicas=2`, `--dry-run=client`, and `-o yaml`. Redirect the output to a new file.

</details>

<details><summary>Hint 2 — Find the fields you need</summary>

Read the file first. Find `spec.replicas` and compare `spec.selector.matchLabels.app` with `spec.template.metadata.labels.app`. The generator fills these from your command. The extra `track` label belongs under `spec.template.metadata.labels`.

</details>

<details><summary>Hint 3 — Prepare, apply, then inspect</summary>

Open your generated file with `vi`. Add `track: practice` at the same indentation as the Pod template's `app: practice-web` label. Apply the file, wait for `deployment/practice-web` to finish rolling out, and list the Pods with the new `app` label.

</details>

<details><summary>Complete solution — Create the second Deployment</summary>

1. Generate and inspect the manifest.

   ```bash
   kubectl create deployment practice-web -n ckad-deployments \
     --image=docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5 \
     --replicas=2 --port=80 --dry-run=client -o yaml > /root/lab02-practice.yaml
   cat /root/lab02-practice.yaml
   ```

   Expect `name: practice-web`, `namespace: ckad-deployments`, `spec.replicas: 2`, and matching `app: practice-web` values in the selector and Pod template.

2. Edit the generated file and add `track: practice` beside the Pod template's `app` label. Keep the selector and the rest of the template as generated.

   ```bash
   vi /root/lab02-practice.yaml
   ```

3. Apply and inspect it.

   ```bash
   kubectl apply -f /root/lab02-practice.yaml
   kubectl rollout status deployment/practice-web -n ckad-deployments --timeout=60s
   kubectl get deployments lesson-web practice-web -n ckad-deployments
   kubectl get pods -n ckad-deployments -l app=practice-web --show-labels
   ```

   Both Deployments should show `2/2` ready. The Pods with `app=practice-web,track=practice` show the controller applied your edited template.

</details>

**Previous** · Step 6 of 7 — Predict and observe Pod replacement

**Next** · Lab 02 completion
