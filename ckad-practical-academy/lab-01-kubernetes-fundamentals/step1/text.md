# Step 1 of 6 — Explore your Kubernetes environment

A **cluster** is a Kubernetes environment. It includes a control plane that coordinates work and one or more **nodes**, the machines that run workloads. In this lab, one machine hosts the control plane and also runs your Pods.

A **namespace** groups Kubernetes objects within a cluster. For example, two namespaces can each contain a Pod named `web-demo`. A node tells you **where an application runs**. A namespace tells you **which group its objects belong to**.

```text
kubectl ──request──> Kubernetes API (control plane)
                           ├── node        machine that runs workloads
                           └── namespace   named group of objects
```

`kubectl` sends requests to the cluster's **API server**. An API is a defined way to ask Kubernetes for information or request a change. Your current **context** selects the cluster, the identity used for requests, and optionally a default namespace.

1. **Find your current context.** This shows which saved connection `kubectl` is using.

   ```bash
   kubectl config current-context
   ```

   Example output is `kubernetes-admin@kubernetes`. It's a context name. Your terminal was already configured to use the lab cluster.

2. **List the nodes.** This confirms which machines belong to the cluster and whether they are ready.

   ```bash
   kubectl get nodes
   ```

   ```text
   NAME           STATUS   ROLES           AGE   VERSION
   controlplane   Ready    control-plane   8m    v1.37.1
   ```

   `NAME` identifies the machine. `STATUS` shows its reported state. `ROLES` shows how it is labeled in this cluster. `AGE` is time since the node registered, and `VERSION` is the version of Kubernetes software running on the node. The one row shows that this is a single-node cluster.

3. **List the namespaces.** This shows how the cluster groups objects. Some namespaces already exist for Kubernetes itself.

   ```bash
   kubectl get namespaces
   ```

   ```text
   NAME          STATUS   AGE
   default       Active   8m
   kube-system   Active   8m
   …             …        …
   ```

   `NAME` identifies the group. `STATUS` shows whether it is active or being removed. `AGE` is time since it was created. The ellipsis represents rows omitted from the example.

4. **Create a practice namespace.** This gives your lab objects a group of their own.

   ```bash
   kubectl create namespace ckad-basics
   kubectl get namespace ckad-basics
   ```

   The first command requests a namespace named `ckad-basics`. Expect `namespace/ckad-basics created`. The second reads that namespace back. Its status should be `Active`. If you repeat the create command, `AlreadyExists` means the name is already present. Check that it is active and continue.

5. **Click CHECK.** This verifies that `ckad-basics` exists and is active.

**Next** · Step 2 of 6 — Create your first Pod
