# Step 6 of 7 — Predict and observe Pod replacement

1. **Predict first.** In Lab 01 the standalone Pod stayed gone after deletion. Write down what you think will happen here and what evidence would show a replacement. Keep the explanation below closed until you've looked at the result.

2. Find the two ready Pods and their **UIDs**, the unique identities of their objects. The first command shows readiness. `custom-columns` selects the name and UID for display.

   ```bash
   kubectl get pods -n ckad-deployments -l app=lesson-web
   kubectl get pods -n ckad-deployments -l app=lesson-web \
     -o custom-columns='NAME:.metadata.name,UID:.metadata.uid'
   ```

3. Replace the `POD_NAME` placeholder with the name of a Pod shown as `1/1 Running` before running the delete command. Skip any row marked `Terminating` from the earlier edit.

   ```text
   kubectl delete pod POD_NAME -n ckad-deployments --timeout=60s
   ```

   List the names and UIDs again and wait for the Deployment.

   ```bash
   kubectl get pods -n ckad-deployments -l app=lesson-web \
     -o custom-columns='NAME:.metadata.name,UID:.metadata.uid'
   kubectl rollout status deployment/lesson-web -n ckad-deployments --timeout=60s
   ```

   Expect the count to return to two. At least one UID should differ from the first list. Check the labels if you inadvertently chose a Pod from another workload.

   <details><summary>Explanation after observing</summary>

   The ReplicaSet noticed a mismatch between desired and actual Pods and created a new Pod from the template. The new UID establishes replacement. The standalone Pod in Lab 01 had no workload controller maintaining a replica count.

   </details>

4. Click **CHECK** to compare with the recorded IDs and verify that two managed Pods are ready.

**Previous** · Step 5 of 7 — Scale the Deployment

**Next** · Step 7 of 7 — Create an independent Deployment
