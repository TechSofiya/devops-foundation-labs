# Step 5 of 7 — Make an HTTP request from a client Pod

Use a second Pod as the **client** so the request comes from inside the cluster. In the same namespace, `web-internal` resolves to the Service through cluster DNS.

1. Run a small BusyBox Pod with a command that keeps it available.

   ```bash
   kubectl run net-client -n ckad-networking --image=docker.io/library/busybox:1.37.0-musl@sha256:f6a95d611e0a8780fabdb2aec43e31275b2720dfefa3e41b16835bfc42454478 \
     --restart=Never --command -- sleep 3600
   kubectl wait --for=condition=Ready pod/net-client -n ckad-networking --timeout=60s
   ```

   BusyBox supplies small shell tools. `--restart=Never` leaves a stopped client stopped. `--command -- sleep 3600` replaces the image's default command and keeps this Pod available for an hour.

2. Request the page by Service name.

   ```bash
   kubectl exec net-client -n ckad-networking -- wget -q -T 5 -O - http://web-internal:8080/
   ```

   `wget` makes the HTTP request. `-q` suppresses progress, `-T 5` limits the network wait, and `-O -` prints the response body. Look for `Welcome to nginx!` in the HTML. This shows the client resolved the name and reached the application through the Service.

3. Click **CHECK** to verify an HTTP response. If it fails, check the client is ready and recheck the Service's port and EndpointSlice.

**Previous** · Step 4 of 7 — Trace selectors and EndpointSlices

**Next** · Step 6 of 7 — Reach the application through NodePort
