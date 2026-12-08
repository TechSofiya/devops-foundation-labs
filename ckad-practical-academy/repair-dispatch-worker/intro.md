# Repair the Dispatch Worker

A fulfillment team has stopped receiving dispatch updates after a configuration change. Your job is to restore the existing worker, diagnose its API request, give it just enough access, and harden its process. Everything in this cluster is training data.

**Your workspace** is the `dispatch-pilot` namespace. Keep the Deployment `dispatch-worker` and its container `worker`. Let Kubernetes replace Pods as you change their template.

Setup starts in the background. Run the following from the terminal before beginning.

```bash
python3 /root/dispatch-check.py status
kubectl config current-context
kubectl -n dispatch-pilot get deploy,pods
```

Proceed once setup reports ready. The worker may be pulling its image before the initial configuration error appears. If setup is still pending after two minutes, try `python3 /root/dispatch-check.py setup` once the assets are present. If image pulls or cluster startup keep failing, restart the scenario from a fresh session.

Try each checkpoint independently. Open the first hint for where to look, the second for syntax, or the solution when you want a walkthrough. Click **CHECK** after you have evidence.

The target is 47 minutes across setup, the four checkpoints, and grading.

<details><summary>Recover from an accidental edit</summary>

Inspect the current rollout and history. If one recent change to the Pod template caused the problem, use `kubectl -n dispatch-pilot rollout undo deployment/dispatch-worker` and check the result.

If you need the original broken template, run `python3 /root/dispatch-check.py recover-worker`. This restores the original template and replica count in place. It keeps your ConfigMaps, Secret, ServiceAccount and RBAC. Return to the first checkpoint and reapply the worker changes.

If the Deployment was deleted, open a fresh scenario. A new Deployment has a different UID.

</details>
