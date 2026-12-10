# Step 6 of 7 — Observe two different update paths

1. **Predict first.** Which value will change in the existing Pods after editing the ConfigMap, the environment variable or the mounted file? Keep the explanation collapsed until you have compared the two.

2. Edit the live ConfigMap. Change only `data.mode` from `guided` to `updated`. Keep `LOG_LEVEL: info`.

   ```bash
   kubectl edit configmap app-settings -n ckad-config
   ```

3. Read both Pods. If the file still shows the previous value, retry the file command after a short wait. The node periodically refreshes projected files, so allow roughly two minutes before investigating.

   ```bash
   kubectl exec config-env -n ckad-config -- printenv APP_MODE
   kubectl exec config-file -n ckad-config -- cat /etc/lab-settings/mode
   ```

   <details><summary>Explanation after observing</summary>

   Expect `guided` from the old environment and eventually `updated` from the file. An existing process keeps the environment assigned at startup. Kubernetes refreshes files projected through this directory mount. An application must read the file again to see the new content.

   </details>

4. Click **CHECK** after comparing both values. If you replaced either Pod during this exercise, set `mode` back to `guided` and recreate `config-env` and `config-file` from the working files in Steps 3 and 5. Repeat those two CHECK actions before updating again.

**Previous** · Step 5 of 7 — Mount settings and diagnose a missing key

**Next** · Step 7 of 7 — Move an inline Deployment value to a Secret
