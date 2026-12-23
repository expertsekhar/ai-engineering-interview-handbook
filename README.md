# The AI Engineering Interview Handbook
**Satya Sekhar Das Mandal**

Official educational code companion for the proofread December 2026 manuscript.

This repository contains all **50 hands-on labs (L01–L50)** and **38 additional executable coding examples and test scripts**, aligned with the book's numbered exercises. Two MCP server files are included as helper processes (90 Python exercise/support files in total). Related exercises cover the complete 30-chapter learning path; chapters without executable listings are listed in the contents.

The book contains 500 interview questions, 473 numbered figures and 10 case studies. Only the code companion is distributed here, not the complete manuscript or answer bank.

## Quick start

Use Python 3.12 (the validated baseline). Python 3.11 or later is required by the pinned dependencies; the full suite was locally tested on 3.12.16.

```bash
git clone https://github.com/expertsekhar/ai-engineering-interview-handbook.git
cd ai-engineering-interview-handbook
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell (instead of the source command):
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_all.py
```

Run a single exercise or a chapter:

```bash
python run_all.py --lab L32
python run_all.py --chapter 23
python chapter01/labs/lab01.py
python run_all.py --list
```

The harness uses the current Python interpreter, executes each entry point in its own directory, bounds execution time, and exits nonzero on failure. It runs sequentially by default; use `--workers 4` for modest parallelism. Use `--report results.json` for a local machine-readable report. Run without the Python `-O` flag because the teaching examples use assertions.

No cloud account, API key, model download or paid inference service is needed for these exercises. Installing the Python dependencies may require internet access. Exercises use local synthetic fixtures, bundled datasets, or local SQLite; they are not production deployments. MCP L32 uses the pinned Python SDK's legacy 2025-11-25 protocol, while L33 is a restricted educational 2026-07-28 wire fixture (not a production MCP server). Run the MCP client entry points, not the server helper files directly.

## Chapter guide
Book page numbers are the Arabic page numbers printed in the proofread manuscript, not the PDF viewer's physical page index.

| Chapter | Topic | Book page | Questions | Code |
|---:|---|---:|---|---|
| 01 | The AI Engineer’s Role and Career Roadmap | 1 | Q001–Q016 | [Open](chapter01/) |
| 02 | Python, SQL and Data Structures for AI | 21 | Q017–Q033 | [Open](chapter02/) |
| 03 | Mathematics and Statistics for AI Interviews | 43 | Q034–Q050 | [Open](chapter03/) |
| 04 | Supervised and Unsupervised Learning | 63 | Q051–Q067 | [Open](chapter04/) |
| 05 | Model Evaluation, Validation and Optimization | 87 | Q068–Q084 | [Open](chapter05/) |
| 06 | Feature Engineering and Data Preprocessing | 111 | Q085–Q101 | [Open](chapter06/) |
| 07 | Neural Networks and Deep Learning Fundamentals | 135 | Q102–Q118 | [Open](chapter07/) |
| 08 | Convolutional Neural Networks and Computer Vision | 159 | Q119–Q135 | [Open](chapter08/) |
| 09 | Recurrent Neural Networks and Sequence Modeling | 185 | Q136–Q152 | [Open](chapter09/) |
| 10 | Transformers and Attention Mechanisms | 213 | Q153–Q169 | [Open](chapter10/) |
| 11 | Large Language Models: Architecture, Training and Inference | 243 | Q170–Q186 | [Open](chapter11/) |
| 12 | Fine-Tuning LLMs: LoRA, QLoRA and Parameter-Efficient Adaptation | 275 | Q187–Q204 | [Open](chapter12/) |
| 13 | Prompt Engineering and Context Design | 309 | Q205–Q222 | [Open](chapter13/) |
| 14 | Retrieval-Augmented Generation (RAG) | 345 | Q223–Q240 | [Open](chapter14/) |
| 15 | Vector Databases and Semantic Search | 383 | Q241–Q258 | [Open](chapter15/) |
| 16 | AI Agents: Architecture and Orchestration | 421 | Q259–Q276 | [Open](chapter16/) |
| 17 | Model Context Protocol (MCP) | 459 | Q277–Q294 | [Open](chapter17/) |
| 18 | LLM Adaptation in Practice: Training and Preference Optimization | 499 | Q295–Q312 | [Open](chapter18/) |
| 19 | LLM Evaluation, Benchmarking and Responsible AI | 537 | Q313–Q330 | [Open](chapter19/) |
| 20 | Production LLMOps and MLOps | 575 | Q331–Q348 | [Open](chapter20/) |
| 21 | AI Security, Privacy and Governance | 615 | Q349–Q366 | [Open](chapter21/) |
| 22 | AI System Design Interviews: Foundations and Capacity Planning | 655 | Q367–Q386 | [Open](chapter22/) |
| 23 | AI Coding Interviews: Foundations and Algorithms | 697 | Q387–Q406 | [Open](chapter23/) |
| 24 | Data Engineering for AI Interviews | 735 | Q407–Q424 | [Open](chapter24/) |
| 25 | AI Cloud, GPU Infrastructure and Performance Engineering | 775 | Q425–Q442 | [Open](chapter25/) |
| 26 | Advanced AI System Design Interviews | 811 | Q443–Q456 | [Open](chapter26/) |
| 27 | Applied AI Coding Interviews: Retrieval and Reliability | 845 | Q457–Q470 | [Open](chapter27/) |
| 28 | AI Engineering Behavioral and Leadership Interviews | 873 | Q471–Q480 | Reading / interview practice |
| 29 | AI Engineering Mock Interviews | 901 | Q481–Q490 | [Open](chapter29/) |
| 30 | AI Engineering Interview Roadmap and Final Revision | 929 | Q491–Q500 | Reading / interview practice |

## Lab index

| Lab | Exercise | Chapter | Book page | Run file |
|---|---|---:|---:|---|
| L01 | Build a ticket-routing baseline | 1 | 15 | [Code](chapter01/labs/lab01.py) |
| L02 | Build an evidence-based release gate | 1 | 17 | [Code](chapter01/labs/lab02.py) |
| L03 | Validate and de-duplicate JSON records | 2 | 35 | [Code](chapter02/labs/lab03.py) |
| L04 | Measure model outcomes with SQL | 2 | 38 | [Code](chapter02/labs/lab04.py) |
| L05 | Train linear regression from scratch | 3 | 58 | [Code](chapter03/labs/lab05.py) |
| L06 | Compare supervised classifiers | 4 | 80 | [Code](chapter04/labs/lab06.py) |
| L07 | Discover segments with k-means | 4 | 83 | [Code](chapter04/labs/lab07.py) |
| L08 | Group-aware nested validation | 5 | 104 | [Code](chapter05/labs/lab08.py) |
| L09 | Tune a cost-sensitive threshold | 5 | 107 | [Code](chapter05/labs/lab09.py) |
| L10 | Build a mixed-type feature pipeline | 6 | 128 | [Code](chapter06/labs/lab10.py) |
| L11 | Point-in-time historical features | 6 | 131 | [Code](chapter06/labs/lab11.py) |
| L12 | Backpropagation from scratch | 7 | 152 | [Code](chapter07/labs/lab12.py) |
| L13 | Train a multiclass MLP with early stopping | 7 | 155 | [Code](chapter07/labs/lab13.py) |
| L14 | Implement a 2D convolution | 8 | 176 | [Code](chapter08/labs/lab14.py) |
| L15 | Train a compact CNN from scratch | 8 | 179 | [Code](chapter08/labs/lab15.py) |
| L16 | Implement masked recurrent cells | 9 | 203 | [Code](chapter09/labs/lab16.py) |
| L17 | Train a recurrent forecaster | 9 | 206 | [Code](chapter09/labs/lab17.py) |
| L18 | Build masked multi-head attention | 10 | 233 | [Code](chapter10/labs/lab18.py) |
| L19 | Verify a cached Transformer decoder | 10 | 236 | [Code](chapter10/labs/lab19.py) |
| L20 | Create a byte-pair tokenizer | 11 | 264 | [Code](chapter11/labs/lab20.py) |
| L21 | Train a tiny causal language model | 11 | 267 | [Code](chapter11/labs/lab21.py) |
| L22 | Train a LoRA update | 12 | 301 | [Code](chapter12/labs/lab22.py) |
| L23 | 4-bit base + LoRA | 12 | 304 | [Code](chapter12/labs/lab23.py) |
| L24 | Budgeted context compiler | 13 | 336 | [Code](chapter13/labs/lab24.py) |
| L25 | Prompt regression harness | 13 | 340 | [Code](chapter13/labs/lab25.py) |
| L26 | Scoped BM25 retrieval | 14 | 373 | [Code](chapter14/labs/lab26.py) |
| L27 | Hybrid search evaluation | 14 | 377 | [Code](chapter14/labs/lab27.py) |
| L28 | Persistent scoped vector store | 15 | 412 | [Code](chapter15/labs/lab28.py) |
| L29 | Build and benchmark IVF search | 15 | 416 | [Code](chapter15/labs/lab29.py) |
| L30 | Build a bounded tool loop | 16 | 450 | [Code](chapter16/labs/lab30.py) |
| L31 | Durable approval workflow | 16 | 454 | [Code](chapter16/labs/lab31.py) |
| L32 | Python SDK client and server | 17 | 488 | [Code](chapter17/labs/lab32_client.py) |
| L33 | Modern wire-level fixture | 17 | 492 | [Code](chapter17/labs/lab33_client.py) |
| L34 | Train a low-rank adapter | 18 | 529 | [Code](chapter18/labs/lab34.py) |
| L35 | Optimize preference pairs | 18 | 532 | [Code](chapter18/labs/lab35.py) |
| L36 | Evaluate RAG traces | 19 | 567 | [Code](chapter19/labs/lab36.py) |
| L37 | Paired bootstrap and judge checks | 19 | 571 | [Code](chapter19/labs/lab37.py) |
| L38 | Release integrity and canary gate | 20 | 606 | [Code](chapter20/labs/lab38.py) |
| L39 | Reliable async model gateway | 20 | 610 | [Code](chapter20/labs/lab39.py) |
| L40 | Tenant-safe retrieval and revocation | 21 | 646 | [Code](chapter21/labs/lab40.py) |
| L41 | Action-bound approval gate | 21 | 650 | [Code](chapter21/labs/lab41.py) |
| L42 | Capacity and cost worksheet | 22 | 687 | [Code](chapter22/labs/lab42.py) |
| L43 | Burst admission simulation | 22 | 691 | [Code](chapter22/labs/lab43.py) |
| L44 | Build a sparse search engine | 23 | 726 | [Code](chapter23/labs/lab44.py) |
| L45 | Logistic regression from scratch | 23 | 730 | [Code](chapter23/labs/lab45.py) |
| L46 | Transactional event replay | 24 | 766 | [Code](chapter24/labs/lab46.py) |
| L47 | Point-in-time SQL feature join | 24 | 770 | [Code](chapter24/labs/lab47.py) |
| L48 | Batching under a latency limit | 25 | 805 | [Code](chapter25/labs/lab48.py) |
| L49 | Tenant-aware answer cache | 26 | 838 | [Code](chapter26/labs/lab49.py) |
| L50 | Build a retrieval regression gate | 27 | 867 | [Code](chapter27/labs/lab50.py) |

## Additional coding practice

- [Chapter 23 coding foundations](chapter23/problems/) — Q387–Q406 plus two test scripts.
- [Chapter 27 applied coding](chapter27/snippets/) — Q457–Q470.
- [Chapter 29 mock interviews](chapter29/snippets/) — Q483 and Q484.

## Validation and usage

See [validation notes](docs/validation.md), [troubleshooting](docs/troubleshooting.md) and [catalog.json](catalog.json) for the structured index. The local reference run passed all 88 executable scripts (50 labs and 38 additional scripts); actual runtimes and floating-point output may vary by platform. No GitHub Actions workflow is enabled by this release.

The author has not yet selected a public open-source license. Repository visibility does not itself grant redistribution or other license rights; third-party dependencies remain subject to their own licenses. See [NOTICE](NOTICE.md).
