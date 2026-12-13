# MP2 Reflection — CloudShop Mini-RAG

**Project:** Week 9 Mini Project 2 — Ask Your Documents  
**Corpus:** Five synthetic CloudShop technical training runbooks  
**Validation date:** 13 December 2026  
**Environment:** VS Code on Windows, Python, OpenAI API and Qdrant  
**Retrieval tested:** Dense retrieval, top 3 passages (`k=3`)  
**Models:** `text-embedding-3-small` for embeddings and `gpt-4o-mini` for answers

## What worked

I built and tested a Mini-RAG application using five CloudShop training documents about checkout HTTP 503 troubleshooting, canary deployment rollback, API token exposure, monitoring and incident response, and disaster recovery. During ingestion, the documents were divided into 20 chunks, converted into embeddings and stored in Qdrant.

I used the instructor-provided command-line interface to validate two predefined questions and three learner-authored questions. My latest validation retrieved the expected source file for **all five questions**: **2/2 predefined** and **3/3 learner-authored**. The answers also included references to document sections. The automatic phrase check matched **16 of 19 expected fact phrases**.

After exporting the five full responses to `results/mp2_five_qa.md`, I could see how the retrieved information was used to generate answers. For the HTTP 503 question, the answer explained readiness probes, Service selectors and EndpointSlices. For the rollback question, it explained the **2% HTTP 5xx threshold for five consecutive minutes**, restoring the previous known-good image digest and checking that the checkout service recovered. The monitoring question also returned the alert threshold, primary on-call engineer and **15-minute** incident-update interval.

## What didn't work

Even though all five questions retrieved their expected source files, two of the generated answers missed important details.

**Question 3 — API token exposure:** The answer explained notifying security, revoking the token, creating a replacement credential, rotating affected services, restricting log access and reviewing audit logs. However, it did not clearly say that **secret values, customer identifiers and other sensitive information must be redacted from incident evidence**. The runbook's **Data handling** section gives those instructions, but it was not among the three retrieved sections for this answer. The automated check matched **3/4** expected fact phrases.

**Question 5 — Disaster recovery:** The answer correctly explained the training targets of **60 minutes RTO** and **15 minutes RPO**. It also mentioned incident-commander approval, data-integrity checks and recording actual recovery time and data loss. However, it did not explain the practical verification steps in the runbook, such as **running synthetic checkout transactions, checking recovery-site readiness and payment connectivity, and comparing order counts and order IDs with a backup or replica**. The **Data validation after failover** section was not among the three retrieved passages. The automated check matched **2/4** expected fact phrases. Also, a 15-minute RPO is a data-loss target, not a guarantee of zero data loss.

These examples showed me two different limitations: the retriever can miss an important section even when it finds the correct file, and the LLM can leave out a useful instruction from the available material. The expected-fact checker uses literal phrase matching, so its score alone does not establish whether an answer is correct or incorrect. Looking at the complete answers made the gaps more understandable.

During local setup, I also encountered Python dependency and configuration issues. After resolving them, I was able to complete ingestion, interactive question answering and validation.

## What I'd change

First, I would focus on the two answers that were incomplete. For Question 3, I would check whether retrieval can include the **Data handling** section. For Question 5, I would make sure the **Data validation after failover** section is retrieved when the question asks about both application recovery and order-data recovery.

I would try increasing retrieval from **three to five passages** and compare the answers. This may provide more complete context, but it can also include irrelevant material and increase latency or token usage. For questions containing two parts, such as RTO/RPO **and** data-verification checks, I would also consider splitting the search into smaller subquestions.

Another experiment would be **hybrid search**, combining dense retrieval with BM25 keyword search. I would compare it with the current dense-only approach using the same five questions and record expected-source matches, expected-fact matches, response times and whether the answers cover the important steps. I have **not** claimed hybrid-search results for this assignment because my final validated run used dense retrieval.

I would also strengthen answer checking so that important safety and recovery instructions are reviewed against the original passages rather than relying only on matching exact words.

## One surprise

The biggest surprise was that **5/5 expected source matches did not mean 5/5 complete answers**. The validation found the correct disaster-recovery document, but the answer did not include the concrete checkout and order-data verification steps that were in another section of that same document.

I had expected that retrieving the correct document would be enough. I now understand that **which chunk is retrieved** also matters, especially when a question needs facts from more than one section. This assignment helped me see the difference between source retrieval, answer completeness and evidence-based checking.

## My five Q&A review notes

The following observations use the **latest automated validation** in `results/mp2_validation.txt` and the **separate full-answer export** in `results/mp2_five_qa.md`. The fact counts are from the validation run; the descriptions are based on the exported answer text and the relevant CloudShop runbook instructions. They do not mean that every possible claim has been exhaustively audited.

| Question | Expected source retrieved? | Literal facts matched | What the generated answer covered | Gap or observation |
|---|---|---:|---|---|
| **Q1 — Checkout HTTP 503** | Yes — `01_checkout_503_runbook.txt` | **3/3** | Readiness probes, Service selectors, EndpointSlices, and load-balancer or ingress health. | Addresses the main troubleshooting steps and explains why *Running* does not mean *Ready*. |
| **Q2 — Canary rollback** | Yes — `02_deployment_rollback.txt` | **4/4** | Stop condition above 2% HTTP 5xx for five minutes, previous known-good image digest, readiness and synthetic checkout checks after rollback. | Covers the main stop, rollback and verification instructions. |
| **Q3 — Exposed API token** | Yes — `03_secret_exposure.txt` | **3/4** | Security notification, credential revocation and rotation, restricting log access, audit-log checks and controlled redeployment. | Does not explicitly explain **redacting sensitive incident evidence**; the *Data handling* section was not retrieved. |
| **Q4 — Monitoring alerts** | Yes — `04_observability_oncall.txt` | **4/4** | HTTP 5xx above 2% for five minutes, primary platform on-call response, and status updates every 15 minutes. | Covers all three parts of the question. |
| **Q5 — Disaster recovery** | Yes — `05_disaster_recovery.txt` | **2/4** | RTO of 60 minutes, RPO of 15 minutes, incident approval and recording actual recovery measurements. | Does not describe **synthetic checkout and order-count/order-ID comparisons**; the *Data validation after failover* section was not retrieved. RPO does not guarantee no data loss. |

## Validation evidence and final observations

I ran the instructor-provided validation command:

```bash
python mp2_rag.py validate
```

The latest validation results were:

| Measurement | Result |
|---|---:|
| Predefined questions — expected source matches | **2/2** |
| Learner-authored questions — expected source matches | **3/3** |
| Total expected source matches | **5/5** |
| Literal expected-fact phrases matched | **16/19** |
| Q1 latency | 6,419 ms |
| Q2 latency | 3,446 ms |
| Q3 latency | 4,212 ms |
| Q4 latency | 3,302 ms |
| Q5 latency | 4,477 ms |
| Mean validation latency | **4.37 seconds** |

The individual latencies in `results/mp2_five_qa.md` are different because the five complete answers were generated in a **separate run**. I have used the instructor's latest validation run for the table above.

**My final observation:** The Mini-RAG pipeline works end to end and can retrieve relevant CloudShop runbooks for all five tested questions. However, I would not describe the answers as 100% complete. Questions 3 and 5 show that important instructions can be missed when the top three passages do not cover every part of a question. In a future version, I would test better retrieval coverage and more detailed answer verification before treating the assistant as reliable for security or disaster-recovery procedures.

**Evidence files:** `results/mp2_validation.txt` and `results/mp2_five_qa.md`.
