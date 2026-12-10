# Step 6 of 7 — Reach the application through NodePort

A **NodePort** Service also publishes a port on the node. A client with network access to that node can use its IP and the allocated `nodePort`. The Service still provides a ClusterIP for internal access.

1. Create a separate NodePort Service so the internal Service can stay as it is.

   ```bash
   kubectl expose deployment web-gateway -n ckad-networking \
     --name=web-node --type=NodePort --port=8080 --target-port=80
   kubectl get service web-node -n ckad-networking
   kubectl get nodes -o wide
   ```

   `PORT(S)` might show `8080:31742/TCP`. In that example, `8080` is the Service port and `31742` is the allocated node port. Use your allocated value. Find your node's `INTERNAL-IP` in the node table.

2. Replace the `NODE_IP` placeholder with your node's `INTERNAL-IP` and `NODE_PORT` with the allocated node port from `PORT(S)` before running this command in the lab terminal.

   ```text
   curl --max-time 5 http://NODE_IP:NODE_PORT/
   ```

   `curl` makes the request from the terminal on the lab node. Expect the NGINX page. This uses the node address and allocated NodePort. A request to the Service IP on `8080` would exercise a different path.

3. Click **CHECK**. It requests the application through the actual node address and the allocated NodePort.

**Previous** · Step 5 of 7 — Make an HTTP request from a client Pod

**Next** · Step 7 of 7 — Repair an independent Service
