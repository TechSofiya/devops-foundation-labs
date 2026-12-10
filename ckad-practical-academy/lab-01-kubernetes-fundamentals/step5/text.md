# Step 5 of 6 — Your first independent challenge

Make a second standalone Pod using the same image you used for `web-demo`. Try it on your own first. You can refer to the earlier steps whenever you need them.

1. Create `web-practice` in the `ckad-basics` namespace using this tested image reference.

   ```text
   docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5
   ```

2. Wait for `web-practice` to be Ready and inspect its details. Find its node and the image Kubernetes recorded. Leave `web-demo` running for the next step.
3. Click **CHECK**. It checks the new Pod's name, namespace, image, and readiness.

<details><summary>Hint 1 — Recall the first Pod</summary>

Use the same kind of request you used to create your first Pod. Reuse the image and namespace. Choose the new Pod name from the requirements.

</details>

<details><summary>Hint 2 — Use the command structure</summary>

The creation pattern is `kubectl run POD_NAME -n NAMESPACE --image=IMAGE_REFERENCE`. After creating it, use the readiness wait from Step 2 and the detailed inspection from Step 3.

</details>

<details><summary>Hint 3 — Fill in the new target</summary>

Use `web-practice` wherever the Step 2 command used `web-demo`. Keep `ckad-basics`. Copy the entire image reference, including its digest. For the readiness wait, select `pod/web-practice` with `--for=condition=Ready` and `--timeout=60s`. Use `describe pod` on `web-practice` to inspect its image and node.

</details>

<details><summary>Complete solution — Create and inspect the second Pod</summary>

1. Create the Pod. The first response confirms that Kubernetes accepted the request.

   ```bash
   kubectl run web-practice -n ckad-basics \
     --image=docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5
   ```

2. Wait for the readiness signal. Expect `pod/web-practice condition met`.

   ```bash
   kubectl wait --for=condition=Ready pod/web-practice -n ckad-basics --timeout=60s
   ```

3. Inspect the Pod. Find the `Node` line and the container's `Image` line.

   ```bash
   kubectl describe pod web-practice -n ckad-basics
   ```

</details>

**Previous** · Step 4 of 6 — Interact with a container

**Next** · Step 6 of 6 — Understand the Pod lifecycle
