# Step 2 of 6 — Create your first Pod

An **image** is a packaged copy of an application and the files it needs. A **container** is an instance started from that image, with its own running processes. **NGINX** is a web server. The image used here starts NGINX by default.

A **Pod** is the smallest unit Kubernetes places on a node. It groups one or more containers that need to run together on the same node and can share resources such as networking. Kubernetes schedules the whole Pod so that containers meant to work together stay together. Today each Pod has one container.

```text
kubectl ──> API server saves the Pod request
                    └──> scheduler chooses a node
                                  └──> node starts the Pod's container from the image
```

1. **Create `web-demo` in the practice namespace.** Copy both lines of this command.

   ```bash
   kubectl run web-demo -n ckad-basics \
     --image=docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5
   ```

   - `kubectl` is the program that makes the request.
   - `run` asks Kubernetes to create a standalone Pod.
   - `web-demo` is the Pod's name.
   - `-n ckad-basics` (short for `--namespace ckad-basics`) puts the Pod in your practice group.
   - `--image` selects the container image. The long part after `@sha256:` is a **digest**. It pins the exact image version used for this lab. You can copy it whenever you need it.

   Expect `pod/web-demo created`. The API accepted the request. The node may still be starting the container.

2. **Observe the startup.** Read the Pod row. If you want to see it update, add `-w` to watch and press **Ctrl+C** after it becomes ready. Stopping the watch leaves the Pod running.

   ```bash
   kubectl get pod web-demo -n ckad-basics
   ```

   ```text
   NAME       READY   STATUS              RESTARTS   AGE
   web-demo   0/1     ContainerCreating   0          2s
   web-demo   1/1     Running             0          8s
   ```

   This example shows two observations of the same Pod. Startup can be fast enough to see only the second state. `0/1` means zero of one containers is ready. `1/1` means the one container is ready.

3. **Wait for readiness.** This lets Kubernetes report when the Pod is ready without needing to repeat the previous command.

   ```bash
   kubectl wait --for=condition=Ready pod/web-demo -n ckad-basics --timeout=60s
   ```

   `wait` waits for the condition. `--for=condition=Ready` selects the readiness signal, and `pod/web-demo` selects the Pod. `--timeout=60s` limits this wait to one minute. Expect `pod/web-demo condition met`. If time runs out, the Pod stays in place. Read its current status before deciding what to do next.

4. **Click CHECK.** This verifies the expected Pod, its image, and its readiness.

**Previous** · Step 1 of 6 — Explore your Kubernetes environment

**Next** · Step 3 of 6 — Inspect your Pod
