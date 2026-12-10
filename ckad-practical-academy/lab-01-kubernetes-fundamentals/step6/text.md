# Step 6 of 6 — Understand the Pod lifecycle

You made standalone Pods with `kubectl run`. A standalone Pod has no workload controller responsible for replacing the Pod object when you delete it. Kubernetes can restart a container while its Pod exists. Once the standalone Pod is deleted, it stays gone until someone creates it again.

1. **Predict the outcome.** Before running the delete command, write down which Pod you expect to remain and whether Kubernetes will replace the other one.
2. **Delete only `web-demo`.** `delete pod web-demo` selects one named Pod in `ckad-basics`. `--timeout=60s` bounds the wait for its removal. Expect `pod "web-demo" deleted`.

   ```bash
   kubectl delete pod web-demo -n ckad-basics --timeout=60s
   ```

3. **Inspect what remains.** This command lists the Pods in the practice namespace.

   ```bash
   kubectl get pods -n ckad-basics
   ```

   ```text
   NAME           READY   STATUS    RESTARTS   AGE
   web-practice   1/1     Running   0          3m
   ```

   `web-demo` stays gone because no controller is trying to maintain it. `web-practice` has its own Pod object and continues running. Keep it running when you finish.

4. **Click CHECK.** It verifies that `web-demo` is absent and `web-practice` is still ready.

In Lab 02, you'll use a **Deployment** to ask a controller to maintain a desired number of Pods and replace them as needed.

**Previous** · Step 5 of 6 — Your first independent challenge

**Next** · Lab 01 completion
