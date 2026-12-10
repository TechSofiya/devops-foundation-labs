# Step 4 of 6 — Interact with a container

`get` and `describe` show what Kubernetes knows about the **Pod**. `logs` shows messages the **application** wrote. `exec` starts a command **inside the running container**, where the application's files and programs are available.

1. **Read the web server's startup messages.** `logs web-demo` requests output from the container in that Pod. `--tail=5` asks for its last five lines. The Pod has one container, so there's no need to choose one.

   ```bash
   kubectl logs web-demo -n ckad-basics --tail=5
   ```

   A typical line includes `[notice] 1#1: start worker process 39`. Your process numbers and timestamps can differ. NGINX wrote that message when it started a process to handle requests. Logs help you see what the application has been doing.

2. **Run a version command inside the container.** `exec web-demo` selects the Pod. The `--` tells `kubectl` that everything after it belongs to the command inside the container.

   ```bash
   kubectl exec web-demo -n ckad-basics -- nginx -v
   ```

   Expect `nginx version: nginx/1.30.9`. This shows that the container can run the NGINX binary from the selected image. The version command exits and the original server keeps running.

3. **Choose a starting point.** If the application started and then printed an error, which command would you try first? Continue after you can explain your choice.

   <details><summary>Optional explanation</summary>

   Start with `kubectl logs` to read the application's error. Use `describe` for Kubernetes events or to see if the container started. Use `exec` when you need a running container to execute a command inside it.

   </details>

**Previous** · Step 3 of 6 — Inspect your Pod

**Next** · Step 5 of 6 — Your first independent challenge
