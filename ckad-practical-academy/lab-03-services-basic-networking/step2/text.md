# Step 2 of 7 — Create a ClusterIP Service

A **ClusterIP** Service gives clients inside the cluster a stable virtual IP. Instead of typing that IP, a client can use the Service name through **DNS**, which resolves names to addresses.

1. Expose the running Deployment as a Service inside the cluster.

   ```bash
   kubectl expose deployment web-gateway -n ckad-networking \
     --name=web-internal --type=ClusterIP --port=8080 --target-port=80
   ```

   `expose deployment` creates a Service and takes its selector from the Deployment. `--name` names the Service. `--port=8080` is the port clients use. `--target-port=80` is the port on the backend Pod. Expect `service/web-internal exposed`.

2. Read back the Service.

   ```bash
   kubectl get service web-internal -n ckad-networking
   ```

   Expect `TYPE ClusterIP`, a `CLUSTER-IP`, and `8080/TCP` in `PORT(S)`. The Service IP typically differs from the Pod IP.

3. Click **CHECK** to verify the mapping and that the Service has a ready backend.

**Previous** · Step 1 of 7 — Why Pods need stable access

**Next** · Step 3 of 7 — Trace the ports
