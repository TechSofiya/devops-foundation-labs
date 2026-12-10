# Step 3 of 7 — Trace the ports

The **listening port** is where the server process actually accepts requests. The YAML field `containerPort` describes that port. The application decides where it listens. Declaring a port in Kubernetes leaves the application's configuration as it was.

```text
request to web-internal:8080
              Service port 8080 ── targetPort 80 ──> NGINX listens on 80
```

1. Read the relevant fields in the live Service and the supplied Deployment manifest.

   ```bash
   kubectl get service web-internal -n ckad-networking -o yaml
   cat /root/lab03-web.yaml
   ```

   In the Service's `spec.ports` list, find `port: 8080` and `targetPort: 80`. In the manifest find `containerPort: 80`. A different Service port can still reach the same listener.

2. Predict what happens if the Service forwards to port 81 and NGINX still listens on 80.

   <details><summary>Optional explanation</summary>

   The Service can still have an IP and a selected Pod. Connections fail when they reach the wrong port on the backend.

   </details>

3. Continue with **NEXT** once you can identify both ports. You'll make a real request in Step 5.

**Previous** · Step 2 of 7 — Create a ClusterIP Service

**Next** · Step 4 of 7 — Trace selectors and EndpointSlices
