# Lab 03 — Services & Basic Networking

**Introduction · Beginner · 35–42 minutes estimated · 7 instructional steps**

**Prerequisites** · Labs 01–02 concepts. You can use namespaces, read labels, and apply and inspect a Deployment. This session starts fresh.

Run a small NGINX application in `ckad-networking` and make real HTTP requests through two kinds of Services. All traffic stays inside this lab.

## Lesson outline

1. Why Pods need stable access
2. Create a ClusterIP Service
3. Trace the ports
4. Trace selectors and EndpointSlices
5. Make an HTTP request from a client Pod
6. Reach the application through NodePort
7. Repair an independent Service

## Learning objectives

1. Explain why a Service gives a workload a stable address.
2. Read Service ports, selectors, and ready EndpointSlices.
3. Use in-cluster DNS and verify application access through a real NodePort.
4. Trace and repair a Service whose selector matches no Pods.

Use **CHECK** to verify changes where it appears. Use **NEXT** after inspecting a result or answering a reflection question.

**Next** · Step 1 of 7 — Why Pods need stable access
