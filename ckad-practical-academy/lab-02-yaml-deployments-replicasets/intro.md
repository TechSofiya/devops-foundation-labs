# Lab 02 — YAML, Deployments & ReplicaSets

**Introduction · Beginner · 35–40 minutes estimated · 7 instructional steps**

**Prerequisites** · Lab 01 concepts. You can create, inspect, and wait for a standalone Pod. This session starts with its own cluster.

Create all workloads in `ckad-deployments`. You'll read and edit YAML, then watch Kubernetes replace a managed Pod.

## Lesson outline

1. Read a Kubernetes manifest
2. Generate YAML and apply a Deployment
3. Trace Deployment ownership
4. Match labels and edit the Pod template
5. Scale the Deployment
6. Predict and observe Pod replacement
7. Create an independent Deployment

## Learning objectives

1. Read the key sections of a Deployment manifest and use kubectl explain.
2. Generate, edit, and apply YAML, then compare desired and actual replicas.
3. Trace a Pod back to its ReplicaSet and Deployment.
4. Use template labels safely, scale a Deployment, and prove that a Pod was replaced.

Use **CHECK** to verify changes where it appears. Use **NEXT** after inspecting a result or answering a reflection question.

**Next** · Step 1 of 7 — Read a Kubernetes manifest
