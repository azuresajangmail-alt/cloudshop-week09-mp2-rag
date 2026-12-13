# CloudShop MP2 — Five Actual Questions and Answers

Generated using `mp2_rag.answer()` with dense retrieval (`k=3`).
Check all claims against the cited training runbooks before submitting.

## 1. q1_checkout_503

**Question:** Checkout returns HTTP 503 after deployment, but the Pods say Running. Which Kubernetes checks come first?

**Answer:**

The first Kubernetes checks to perform after a checkout returns HTTP 503 while Pods show as Running are:

1. Check the checkout readiness probe, including its endpoint and recent failures.
2. Verify whether the Kubernetes Service selector matches the intended checkout Pods.
3. Inspect EndpointSlices to ensure they contain healthy, ready endpoints.
4. Check the ingress or load-balancer target health and relevant HTTP status metrics.

A Service with zero ready endpoints can produce 503 errors even when Pods are Running, so do not assume the load balancer is the cause without evidence [Source: 01_checkout_503_runbook.txt — First investigation].

**Retrieved references:**

- `01_checkout_503_runbook.txt` — Symptoms
- `01_checkout_503_runbook.txt` — First investigation
- `01_checkout_503_runbook.txt` — Application and dependency checks

**Expected source retrieved:** Yes
**Latency:** 6337 ms

## 2. q2_rollback_rule

**Question:** When must CloudShop stop a checkout canary, and how should a failed release be rolled back and verified?

**Answer:**

CloudShop must stop a checkout canary if the checkout HTTP 5xx rate stays above 2 percent for five consecutive minutes, or if there is a missing readiness endpoint or repeated failed health checks [Source: 02_deployment_rollback.txt — Automatic stop condition].

To roll back a failed release, the previous known-good container image digest should be restored through the approved deployment workflow. After the rollback, it is essential to verify that readiness probes are passing, the Service has ready endpoints, checkout synthetic transactions succeed, and the 5xx rate returns below the alert threshold [Source: 02_deployment_rollback.txt — Rollback rule].

**Retrieved references:**

- `02_deployment_rollback.txt` — Release rollout
- `02_deployment_rollback.txt` — Automatic stop condition
- `02_deployment_rollback.txt` — Rollback rule

**Expected source retrieved:** Yes
**Latency:** 3511 ms

## 3. q3_secret_leak

**Question:** If I find a CloudShop API token exposed in the application logs, what should the devops team do to secure the system and investigate the incident safely?

**Answer:**

If a CloudShop API token is exposed in the application logs, the devops team should take the following steps to secure the system and investigate the incident safely:

1. Notify the security on-call contact.
2. Revoke the exposed credential and create a replacement secret using the approved secrets manager.
3. Rotate services that used the exposed credential.
4. Restrict access to the affected logs during the investigation.
5. Review audit logs for any suspicious credential use and identify the time window of exposure.
6. Document that the compromised token was revoked, ensure replacement authentication works, review log access, and fix the original source of logging.
7. Restart or redeploy services only after the new credential is available and the incident owner approves [Source: 03_secret_exposure.txt — Immediate containment; 03_secret_exposure.txt — Closure].

**Retrieved references:**

- `03_secret_exposure.txt` — Detection
- `03_secret_exposure.txt` — Closure
- `03_secret_exposure.txt` — Immediate containment

**Expected source retrieved:** Yes
**Latency:** 4100 ms

## 4. q4_incident_comms

**Question:** Suppose CloudShop checkout starts showing too many server errors. When will the monitoring alert trigger, who should respond first, and how often should incident updates should be shared?

**Answer:**

The monitoring alert for checkout errors will trigger when HTTP 5xx errors remain above 2 percent of requests for five consecutive minutes [Source: 04_observability_oncall.txt — Alert rules]. The primary platform on-call engineer should respond first by acknowledging the alert and opening an incident ticket [Source: 04_observability_oncall.txt — Ownership]. Incident updates should be shared every 15 minutes during an active customer-impacting checkout incident [Source: 04_observability_oncall.txt — Ownership].

**Retrieved references:**

- `04_observability_oncall.txt` — Alert rules
- `04_observability_oncall.txt` — Ownership
- `04_observability_oncall.txt` — Useful evidence

**Expected source retrieved:** Yes
**Latency:** 3428 ms

## 5. q5_dr_multihop

**Question:** If CloudShop's main region goes down and we move to a recovery region, what do RTO and RPO mean, and how can we confirm that checkout and customer orders have recovered correctly without loosing the data ?

**Answer:**

In the context of CloudShop's disaster recovery:

- **RTO (Recovery Time Objective)** is the target time to restore service after a disruption, set at 60 minutes for checkout order data.
- **RPO (Recovery Point Objective)** is the maximum target age of data that may be lost, measured from the recovery point, set at 15 minutes for checkout order data.

To confirm that checkout and customer orders have recovered correctly without losing data, the incident commander must approve the return to normal traffic once data integrity and transaction tests pass. It is essential to document the actual recovery duration against the 60-minute RTO target and the actual data loss against the 15-minute RPO target. Additionally, preserving a redacted audit trail without customer payment details is necessary for verification [Source: 05_disaster_recovery.txt — Recovery objectives; Completion and follow-up].

**Retrieved references:**

- `05_disaster_recovery.txt` — Recovery objectives
- `05_disaster_recovery.txt` — Completion and follow-up
- `05_disaster_recovery.txt` — Region failure procedure

**Expected source retrieved:** Yes
**Latency:** 4048 ms

