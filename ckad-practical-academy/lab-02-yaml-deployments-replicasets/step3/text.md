# Step 3 of 7 — Trace Deployment ownership

A **controller** watches the cluster and acts to bring actual state toward desired state.

```text
Deployment  ── desired replicas and Pod template
   └── ReplicaSet  ── keeps the requested number of matching Pods
         └── Pod  ── runs the container
```

1. Read the three live resource views.

   ```bash
   kubectl get deployment lesson-web -n ckad-deployments
   kubectl get replicasets -n ckad-deployments
   kubectl get pods -n ckad-deployments
   ```

   Expect Deployment `READY 1/1`, a ReplicaSet with `DESIRED 1`, `CURRENT 1`, and `READY 1`, and one Running Pod. The ReplicaSet and Pod names contain generated suffixes. A ReplicaSet with zero replicas can remain after a template edit.

2. Replace the `POD_NAME` and `REPLICASET_NAME` placeholders with the actual names from your output before running these commands. Read which object controls each resource.

   ```text
   kubectl describe pod POD_NAME -n ckad-deployments
   kubectl describe replicaset REPLICASET_NAME -n ckad-deployments
   ```

   The Pod's `Controlled By` names the ReplicaSet. The ReplicaSet's `Controlled By` names `Deployment/lesson-web`. A label helps find objects. An owner reference records the management relationship.

3. Locate desired and observed state on the live Deployment.

   ```bash
   kubectl get deployment lesson-web -n ckad-deployments -o yaml
   ```

   Compare `spec.replicas` with `status.readyReplicas`. Choose **NEXT** when you can explain which is the request and which is the report.

**Previous** · Step 2 of 7 — Generate YAML and apply a Deployment

**Next** · Step 4 of 7 — Match labels and edit the Pod template
