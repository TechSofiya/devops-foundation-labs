# Step 7 of 7 — Repair an independent Service

1. Apply `/root/lab03-broken-service.yaml`. It creates `review-web` in `ckad-networking`. Its HTTP route is supposed to reach your existing NGINX backend on Service port 8081.
2. Verify the Service exists and test the request from `net-client`. Diagnose why it has no usable backend. Repair the selector while keeping `web-internal` and `web-node` intact.
3. Prove `review-web` now returns the NGINX page on port 8081. Click **CHECK**.

<details><summary>Hint 1 — Trace the backend relationship</summary>

A Service can exist before any endpoint is usable. Compare what it selects with the application's actual labels.

</details>

<details><summary>Hint 2 — Follow the evidence</summary>

Use `kubectl describe service` on `review-web`. Then list its EndpointSlice using the Service-name label and compare the selector with the Pod labels you inspected in Step 4.

</details>

<details><summary>Hint 3 — Edit just the selector</summary>

Open `/root/lab03-broken-service.yaml` in `vi`. Fix the value under `spec.selector.app` to match the web Pods. Keep Service port `8081` and target port `80`. Apply and use the client request from Step 5 with the new name and port.

</details>

<details><summary>Complete solution — Repair and prove reachability</summary>

1. Apply and inspect the faulty Service.

   ```bash
   kubectl apply -f /root/lab03-broken-service.yaml
   kubectl describe service review-web -n ckad-networking
   kubectl get pods -n ckad-networking -l app=web-gateway --show-labels
   ```

   `web-gatway` matches no backend. Edit the file with `vi` and set `spec.selector.app` to `web-gateway`.

2. Apply again, then request the page.

   ```bash
   kubectl apply -f /root/lab03-broken-service.yaml
   kubectl exec net-client -n ckad-networking -- wget -q -T 5 -O - http://review-web:8081/
   ```

   Expect `Welcome to nginx!`. If the change is still settling, check the EndpointSlice and retry.

</details>

**Previous** · Step 6 of 7 — Reach the application through NodePort

**Next** · Lab 03 completion
