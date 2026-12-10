# Step 1 of 7 — Read a Kubernetes manifest

A **manifest** is a file that describes an object you want Kubernetes to manage. YAML is a way of writing structured data. Indent with spaces to show nesting. A mapping connects keys to values, like `replicas: 1`. A list uses a dash for each item, like the container under `containers`.

1. Create the namespace for this fresh cluster.

   ```bash
   kubectl create namespace ckad-deployments
   ```

   Expect `namespace/ckad-deployments created`. If it already exists, confirm it is Active with `kubectl get namespace ckad-deployments`.

2. Read the complete starting manifest. You'll apply this exact file in the next step.

   ```bash
   cat /root/lab02-web.yaml
   ```

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: lesson-web
     namespace: ckad-deployments
     labels:
       team: foundations
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: lesson-web
     template:
       metadata:
         labels:
           app: lesson-web
           track: starter
       spec:
         containers:
           - name: nginx
             image: docker.io/library/nginx:1.30.9-alpine@sha256:f4d899d80aace5e118306956588eb256be0a1bcac97058d98e4788cd1c9082d5
             ports:
               - containerPort: 80
   ```

   `apiVersion` selects the API group and version. `kind` names the object type. `metadata` identifies the Deployment. `spec` describes your **desired state**. Kubernetes supplies `status` on the live object to report what it has observed. Leave `status` out of the file you apply.

   The Deployment asks for one Pod. The Pod template supplies the Pod's labels and container list. NGINX listens on port 80 in this image. `containerPort` documents that port in the Pod template.

3. Look up the Pod template field.

   ```bash
   kubectl explain deployment.spec.template
   ```

   `explain` reads the cluster's field descriptions. Look for `GROUP: apps`, `KIND: Deployment`, `VERSION: v1`, and the template description.

4. Click **CHECK** to verify the practice namespace.

**Previous** · Lab 02 introduction

**Next** · Step 2 of 7 — Generate YAML and apply a Deployment
