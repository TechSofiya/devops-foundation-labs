# Step 3 of 6 — Inspect your Pod

Kubernetes can show you a short summary, a summary with placement details, or a detailed report. Use the smallest view that answers your question.

1. **Read the short summary.** `get pods web-demo` asks for the summary of that named Pod in the practice namespace.

   ```bash
   kubectl get pods web-demo -n ckad-basics
   ```

   ```text
   NAME       READY   STATUS    RESTARTS   AGE
   web-demo   1/1     Running   0          2m
   ```

   | Field | How to read it |
   | --- | --- |
   | NAME | The Pod's name in this namespace. |
   | READY | Number of ready containers out of the total. |
   | STATUS | A summary of the current state or a problem Kubernetes reports. |
   | RESTARTS | How many times containers in this Pod have restarted. |
   | AGE | Time since this Pod was created. |

   A Pod can show `Running` while its application is still starting or waiting to pass a readiness check. Read the `READY` count separately before deciding if the Pod is ready.

2. **Find where it is running.** `-o wide` requests more columns while keeping the summary format.

   ```bash
   kubectl get pods web-demo -n ckad-basics -o wide
   ```

   ```text
   NAME       READY   STATUS    RESTARTS   AGE   IP           NODE
   web-demo   1/1     Running   0          2m    10.244.0.6   controlplane
   ```

   `IP` is the Pod's network address. `NODE` names the machine running it. Your Pod's IP, node name, and age can differ. Extra columns may also appear.

3. **Read the detailed report.** `describe pod` shows container details, conditions, and recent **events**. Events are short records of things Kubernetes did or problems it noticed.

   ```bash
   kubectl describe pod web-demo -n ckad-basics
   ```

   Look for the container's image and the Events section. An event with reason `Scheduled` means the scheduler assigned the Pod to a node. `Pulled`, `Created`, and `Started` can tell the rest of the startup story. Events age out, so a healthy Pod may have no recent events.

4. **Reason from the summary.** If `STATUS` is `Running` and `READY` is `0/1`, which field answers whether the Pod is ready, and which view would you open for clues? Continue after you can explain your answer.

   <details><summary>Optional explanation</summary>

   `READY` shows zero of one containers ready. Use `describe pod` to inspect the container details, conditions, and recent events.

   </details>

**Previous** · Step 2 of 6 — Create your first Pod

**Next** · Step 4 of 6 — Interact with a container
