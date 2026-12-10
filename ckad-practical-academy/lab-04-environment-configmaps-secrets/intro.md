# Lab 04 — Environment Variables, ConfigMaps & Secrets

**Introduction · Beginner to intermediate · 42–48 minutes estimated · 7 instructional steps**

**Prerequisites** · Labs 01–03 concepts. You can apply or edit YAML, inspect Pod events, use kubectl exec, and wait for a Deployment rollout. This session starts fresh.

Use `ckad-config` throughout. You'll compare a value written into a container template, a value read from a referenced object, and a value read from a mounted file. All tokens in this lab are synthetic.

## Lesson outline

1. Set a literal environment variable
2. Create and inspect a ConfigMap
3. Read ConfigMap values in a container
4. Create and consume a synthetic Secret
5. Mount settings and diagnose a missing key
6. Observe two different update paths
7. Move an inline Deployment value to a Secret

## Learning objectives

1. Set a literal environment variable and map ConfigMap keys to variables.
2. Create and consume a synthetic Secret without printing its value.
3. Diagnose missing objects or keys from Pod events.
4. Observe the difference between an existing process environment and a mounted configuration update.
5. Replace an inline value on an existing Deployment with a Secret reference.

Use **CHECK** to verify changes where it appears. Use **NEXT** after inspecting a result or answering a reflection question.

**Next** · Step 1 of 7 — Set a literal environment variable
