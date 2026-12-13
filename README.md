# CloudShop Mini-RAG — Week 9 Assignment 2 (MP2)

**Mini-RAG: Ask Your Documents** | Python · OpenAI · Qdrant · Dense Retrieval

This standalone learning project implements an end-to-end **Retrieval-Augmented Generation (RAG)** system over five synthetic CloudShop technical runbooks. Instead of asking a language model to answer only from general knowledge, the application searches relevant document passages and passes them to an LLM to produce an answer with **source and section citations**.

This is an educational example, **not** a production CloudShop deployment. It is separate from my larger CloudShop capstone project.

## 1. Project objectives

- Load five `.txt` documents and split them into meaningful passages.
- Apply a first-pass regex mask for common emails and phone numbers.
- Generate document embeddings using OpenAI `text-embedding-3-small` (1536 dimensions).
- Store vectors, passage text, and source metadata in Qdrant.
- Retrieve the **top three** relevant passages for a question using dense vector similarity.
- Generate grounded answers using `gpt-4o-mini`, with source and section references.
- Evaluate **two predefined questions and three learner-authored questions** using the instructor's provided validation harness.

## 2. System architecture

The diagram shows the ingestion flow (documents → vector index) and the question-answering flow (question → retrieval → LLM answer).

```mermaid
flowchart TD
  A[Five CloudShop training .txt documents] --> B[load_corpus]
  B --> C[chunk_document - section and paragraph based]
  C --> D[redact_pii - email/phone first pass]
  D --> E[embed_texts - text-embedding-3-small]
  E --> F[(Qdrant - local persistent or cloud)]

  U[User question] --> Q[Embed question]
  Q --> F
  F --> R[Top 3 matching passages]
  R --> L[gpt-4o-mini answer with source/section citations]

  Q -. optional .-> K[BM25 lexical ranking]
  K -. RRF .-> R
```

**Important:** The **solid arrows** describe the implemented submission. The **dotted BM25/RRF path is an optional future enhancement** shown for learning; it is **not implemented or evaluated** in this instructor-compatible version. The current `retrieve()` function uses **dense Qdrant search only**. This diagram does not represent a cross-encoder reranker.

### How a question is answered

For example, an engineer asks:

> Why can CloudShop checkout return HTTP 503 when Pods are Running?

1. The question is converted to an embedding vector.
2. Qdrant compares that vector with previously indexed CloudShop document chunks.
3. The **top three** passages are passed to `gpt-4o-mini`.
4. The model generates an explanation referencing the relevant filename and document section.

The five runbooks are indexed **during ingestion**, not freshly embedded for every question.

## 3. Tech stack

| Component | Purpose |
|---|---|
| Python | Application logic and instructor-provided CLI |
| OpenAI `text-embedding-3-small` | Convert text and questions into embedding vectors |
| Qdrant | Persist and search document vectors |
| OpenAI `gpt-4o-mini` | Generate an answer from retrieved evidence |
| `python-dotenv` | Load local `.env` configuration |
| Git / GitHub | Version control and assignment submission |

**Frameworks:** OpenAI and Qdrant are called directly; the RAG logic does not use LangChain or LlamaIndex.

## 4. Corpus and project structure

The corpus contains five **synthetic training runbooks**, not real customer data or operational incident records.

| Document | Subject |
|---|---|
| `01_checkout_503_runbook.txt` | Kubernetes readiness, Services, endpoints, and HTTP 503 |
| `02_deployment_rollback.txt` | Canary stop conditions, rollback, and verification |
| `03_secret_exposure.txt` | Exposed API tokens and incident containment |
| `04_observability_oncall.txt` | Monitoring alerts, responders, and incident updates |
| `05_disaster_recovery.txt` | RTO, RPO, regional failover, and order-data checks |

```text
cloudshop-mp2-mini-rag/
├── mp2_rag.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── mp2_reflection.md
├── corpus/
│   ├── 01_checkout_503_runbook.txt
│   ├── 02_deployment_rollback.txt
│   ├── 03_secret_exposure.txt
│   ├── 04_observability_oncall.txt
│   └── 05_disaster_recovery.txt
├── data/
│   ├── predefined_questions.jsonl
│   └── learner_questions.jsonl
├── results/
│   ├── mp2_validation.txt
│   └── mp2_five_qa.md              # Include after generating/reviewing
├── scripts/
│   └── export_five_answers.py      # helper, not a CLI modification
└── tests/
    └── test_core.py               # offline tests
```


## 5. Seven required RAG functions

| Function | What it does |
|---|---|
| `load_corpus()` | Reads the CloudShop `.txt` documents and retains filenames and titles |
| `chunk_document()` | Splits documents using headings and paragraph/sentence boundaries |
| `embed_texts()` | Calls the OpenAI embeddings API in batches |
| `setup_collection()` | Creates the dedicated Qdrant vector collection |
| `ingest_chunks()` | Masks basic PII, embeds chunks, and stores vectors with metadata |
| `retrieve(query, k=3)` | Embeds the question and retrieves its top three matching chunks |
| `answer(question, k=3)` | Sends retrieved excerpts to the chat model and returns an answer and citations |

The **instructor-provided** `validate_against()`, `cmd_ingest()`, `cmd_ask()`, `cmd_validate()`, and `main()` functions are preserved rather than rewritten. The starter CLI still mentions the Sherlock Holmes corpus in its welcome message; this is only an unchanged instructor-provided display string. The actual corpus indexed is CloudShop.

## 6. Setup in VS Code (Git Bash)

Run the following commands **from the project root**, the folder containing `mp2_rag.py`.

### Install dependencies

```bash
python --version
python -m pip install -r requirements.txt
```

### Configure credentials

If your course environment already provides authorized OpenAI credentials, use those. For local setup, copy the safe template and fill your **own** `.env` file privately:

```bash
cp .env.example .env
```

Example configuration names (placeholders only; **never commit real values**):

```dotenv
OPENAI_API_KEY=YOUR_AUTHORIZED_API_KEY
# OPENAI_BASE_URL=YOUR_AUTHORIZED_COURSE_GATEWAY_IF_REQUIRED
# QDRANT_URL=YOUR_QDRANT_CLOUD_URL_IF_USED
# QDRANT_API_KEY=YOUR_QDRANT_CLOUD_KEY_IF_USED
QDRANT_COLLECTION=mp2_cloudshop_standalone
```


### Ingest the documents

```bash
python mp2_rag.py ingest
```

The CloudShop training corpus contains **five documents and 20 chunks**. The ingestion command embeds the chunks and writes them to the collection `mp2_cloudshop_standalone` by default.

**Note:** Re-running `ingest` deletes and recreates **this dedicated MP2 collection**, not every collection in the database.

### Ask questions interactively

```bash
python mp2_rag.py ask
```

At the `?` prompt, type a question such as:

```text
Why can checkout return HTTP 503 if Kubernetes Pods are Running?
```

Press **Enter on an empty line** to exit the interactive session.

### Run the instructor's validation harness

```bash
python mp2_rag.py validate
```

To save the same terminal output without modifying the protected CLI:

```bash
mkdir -p results
export PYTHONIOENCODING=utf-8
set -o pipefail
python mp2_rag.py validate 2>&1 | tee results/mp2_validation.txt
```

The preserved instructor CLI supports **`ingest`**, **`ask`**, and **`validate`**.

### Save five complete question-and-answer pairs

If `scripts/export_five_answers.py` is included, use:

```bash
python scripts/export_five_answers.py
```

It calls `answer()` for all five questions and writes `results/mp2_five_qa.md` without modifying the protected CLI. It makes **five additional live API calls**. 

## 7. Latest recorded validation results

**Validation date:** 13 December 2026  
**Method:** Dense retrieval, `k=3`  
**Evidence:** `results/mp2_validation.txt` (instructor harness output)

| Question ID | Topic | Expected source retrieved? | Literal facts matched |
|---|---|---|---|
| `q1_checkout_503` | Checkout HTTP 503 troubleshooting | Yes | 3/3 |
| `q2_rollback_rule` | Canary stop and rollback | Yes | 4/4 |
| `q3_secret_leak` | API token exposure | Yes | 3/4 |
| `q4_incident_comms` | Monitoring and status updates | Yes | 4/4 |
| `q5_dr_multihop` | RTO, RPO and failover validation | Yes | 4/4 |

- **Predefined source matches:** 2/2
- **Learner-question source matches:** 3/3
- **Total expected source matches:** 5/5
- **Literal expected fact phrases found:** 18/19
- **Mean reported latency:** approximately **4.03 seconds** per question

**Interpretation:** All five questions retrieved their expected source files. The API-token question matched **3 of 4** literal expected fact phrases, so its answer deserves closer review. Literal phrase checks can miss equivalent paraphrases; conversely, a source hit does not prove that the generated answer is complete or accurate. Manual evidence checking is required.

These are results from the uploaded final validation output, not claims about a separate hybrid or reranking experiment.

## 8. Learning observations and limitations

- **Source hit ≠ complete answer.** A correct file can be retrieved even if a required detail is missing from the response.
- **Top-K trade-off.** Retrieving more chunks might improve completeness but can increase latency, token usage, and irrelevant context.
- **Basic PII protection.** The current regex pass covers common email addresses and telephone patterns only; it is not comprehensive sensitive-data detection.
- **No live infrastructure access.** The assistant reads synthetic training documents; it does not inspect a live Kubernetes cluster or CloudShop production system.
- **Optional future experiments.** Compare dense retrieval against BM25 + RRF hybrid search, evaluate the same question set, and measure answer quality and response time before keeping the change.

The detailed personal learning reflection is in [`mp2_reflection.md`](mp2_reflection.md).

## 


