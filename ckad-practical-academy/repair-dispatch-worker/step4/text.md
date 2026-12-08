# Harden the running worker

The application can do its job. Apply the platform team's container policy in the existing Deployment, then confirm that the new worker actually runs with the intended protections.

**Your task**

Set effective UID and GID to **10001**. Require non-root execution, disable privilege escalation, and use the runtime's default seccomp profile. Drop all default Linux capabilities and add only `NET_BIND_SERVICE`, the team's allowance for a future low-port listener. Keep configuration and queue access working.

<details><summary>Hint 1 · Inspect the process as well as the template</summary>

Security settings describe the launch policy. Linux reports what the process received in `/proc/1/status`. Compare the live worker's effective identity and security fields after the rollout.

</details>

<details><summary>Hint 2 · Find the correct nesting</summary>

Start with `kubectl explain deployment.spec.template.spec.containers.securityContext`. The worker's container settings control privilege escalation and capabilities. UID, GID, non-root and seccomp may also come from the Pod's defaults.

</details>

<details><summary>Complete solution · Configure and verify the process</summary>

Run `kubectl -n dispatch-pilot edit deployment dispatch-worker`. Under the `worker` container, add the following at the same indentation as its `env` field.

```yaml
securityContext:
  runAsUser: 10001
  runAsGroup: 10001
  runAsNonRoot: true
  allowPrivilegeEscalation: false
  seccompProfile:
    type: RuntimeDefault
  capabilities:
    drop: ["ALL"]
    add: ["NET_BIND_SERVICE"]
```

```bash
kubectl -n dispatch-pilot rollout status deployment/dispatch-worker --timeout=60s
kubectl -n dispatch-pilot exec deployment/dispatch-worker -c worker -- \
  grep -E '^(Uid|Gid|NoNewPrivs|CapBnd|CapEff|Seccomp):' /proc/1/status
```

The second column of numbers on the `Uid` and `Gid` lines is the effective identity. `NoNewPrivs: 1` and `Seccomp: 2` show active protections. `NET_BIND_SERVICE` is the only capability in the bounding set. CHECK permits that bit in the effective set, whose value for a non-root executable can depend on the runtime. The worker has no listener in this lab.

</details>

### Engineering takeaway

Check the effective worker process after changing its security policy. A valid YAML field and a successful rollout tell you the change was accepted. The process shows the permissions it runs with.
