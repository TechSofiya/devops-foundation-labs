# Step 1 of 7 — Why Pods need stable access

A Pod has its own network address. If a controller replaces the Pod, the replacement can have a different address. A **Service** gives clients a stable address and name while the set of Pods behind it changes.

```text
client ──> stable Service name or IP ──> ready backend Pod
                                         its address can change
```

1. Create the practice namespace and apply the supplied Deployment.

   ```bash
   kubectl create namespace ckad-networking
   kubectl apply -f /root/lab03-web.yaml
   kubectl rollout status deployment/web-gateway -n ckad-networking --timeout=60s
   ```

   The file defines one NGINX Pod with label `app: web-gateway`. This image starts a web server that listens for HTTP on port 80. Wait for the Deployment's ready Pod before continuing.

2. Find the Pod address in the `IP` column and note the label.

   ```bash
   kubectl get pods -n ckad-networking -l app=web-gateway -o wide --show-labels
   ```

   Look for `1/1 Running` and an IP, such as `10.244.0.8`. Your Pod gets its own address.

3. Click **CHECK** to verify the ready backend.

**Previous** · Lab 03 introduction

**Next** · Step 2 of 7 — Create a ClusterIP Service
