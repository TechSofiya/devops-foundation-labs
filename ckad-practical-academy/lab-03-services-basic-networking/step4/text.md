# Step 4 of 7 — Trace selectors and EndpointSlices

A Service **selector** matches Pod labels in its namespace. An **EndpointSlice** is a Kubernetes object that describes the backends, their addresses, ports, and readiness. Kubernetes networking uses that information to route traffic.

1. Compare the Service selector with the matching Pod labels.

   ```bash
   kubectl describe service web-internal -n ckad-networking
   kubectl get pods -n ckad-networking -l app=web-gateway --show-labels
   ```

   Find `Selector: app=web-gateway` and a Pod with that label.

2. Find the EndpointSlice by its Service-name label.

   ```bash
   kubectl get endpointslices -n ckad-networking \
     -l kubernetes.io/service-name=web-internal -o wide
   ```

   Expect a generated slice name, port `80`, and the Pod's IP in `ENDPOINTS`. The address belongs to the backend rather than the Service. To inspect readiness, replace the `SLICE_NAME` placeholder below with the actual name from the `NAME` column before running the command. Read the endpoint conditions.

   ```text
   kubectl describe endpointslice SLICE_NAME -n ckad-networking
   ```

3. Think about an empty endpoints list. The Service object can exist and have an IP before there are usable backends. A label mismatch or unavailable Pods are two things to investigate. Continue with **NEXT**.

**Previous** · Step 3 of 7 — Trace the ports

**Next** · Step 5 of 7 — Make an HTTP request from a client Pod
