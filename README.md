# Java Upgrade Dependency Analyzer (LLM‑Ready)

This project is a **static analysis engine** designed to support **AI‑assisted Java version upgrades** (e.g., Java 8 → 11 → 17) using tools like **Ollama running locally**.

It scans a Java codebase, builds a **dependency matrix and graph**, detects **upgrade impact**, computes **rewrite priorities**, and generates **LLM‑ready context** — all **before** any code is modified.

This repository intentionally focuses on **core logic only** (no VS Code UI, no backend services) so it can be tested, iterated, and validated quickly.

---

## 🚀 What This Tool Does

1. Detects build tool (**Maven or Gradle**)
2. Detects current Java version automatically
3. Scans all Java source files
4. Parses Java imports
5. Builds a **dependency matrix** (internal + external)
6. Identifies **leaf nodes** (safe-to-change files)
7. Builds a **dependency graph**
8. Runs **Java upgrade impact analysis**
9. Computes **rewrite priority scores** (0–100)
10. Saves structured JSON reports
11. Produces **dry‑run upgrade summaries**

The output is optimized for **LLM prompt generation** and **safe incremental refactoring**.

---

## 📁 Project Structure

```
.
├── main.py
├── scanner/
│   ├── file_scanner.py
│   ├── java_import_parser.py
│   ├── dependency_matrix_builder.py
│   ├── dependency_matrix_serializer.py
│   ├── dependency_graph.py
│   ├── rewrite_priority_scorer.py
│   ├── impact_analyzer.py
│   ├── impact_report.py
│   ├── dry_run_report.py
│   ├── file_hasher.py
│   ├── build_tool_detector.py
│   ├── maven_parser.py
│   ├── gradle_parser.py
│   ├── gradle_dependency_parser.py
│   ├── gradle_version_catalog_parser.py
│   └── java_upgrade_rules_engine.py
├── java_rules/
│   ├── java_8.json
│   ├── java_11.json
│   ├── java_17.json
│   └── ...
└── README.md
```

---

## 🧠 Key Concepts

### Dependency Matrix

A structured view of each Java file:

* Internal dependencies (other project files)
* External dependencies (JDK / libraries)
* Leaf node indicator
* Rewrite priority score

Saved as: `dependency_matrix.json`

---

### Leaf Nodes

A Java file is a **leaf node** if:

* It has **no internal dependencies**
* External imports do **not** disqualify it

Leaf nodes are:

* Safest to rewrite
* Ideal starting points for LLM-driven changes

---

### Rewrite Priority Scoring (0–100)

Scores are computed deterministically using:

* Leaf status
* Upgrade impact
* Number of internal dependencies
* Number of dependents (blast radius)

| Score  | Meaning       |
| ------ | ------------- |
| 80–100 | Rewrite first |
| 50–79  | Rewrite next  |
| 20–49  | Rewrite later |
| 0–19   | Core / risky  |

---

## ☕ Java Version Upgrade Support

* Works for **any Java version → any higher version**
* Java rules are **data‑driven**, not hardcoded
* Rules are loaded dynamically from `java_rules/`

Each rule file defines:

* Removed packages
* Removed classes
* Migration notes (optional)

---

## 🧩 Gradle Support

Supports:

* `build.gradle`
* `build.gradle.kts`
* Gradle **version catalogs** (`libs.versions.toml`)

Uses:

* `toml` or Python 3.11+ `tomllib`

---

## ▶️ How to Run

### 1. Configure `main.py`

Edit the following variables:

```python
JAVA_PROJECT_ROOT = "/absolute/path/to/java/project"
BASE_PACKAGE = "com.myapp"
JAVA_TO = 17
RULES_DIR = "java_rules"
```

### 2. Run

```bash
python main.py
```

---

## 📄 Output Files

| File                     | Description                      |
| ------------------------ | -------------------------------- |
| `dependency_matrix.json` | Full dependency & priority model |
| Console output           | Dry‑run upgrade plan             |

---

## 🤖 Ollama Integration (Next Step)

This project is designed so you can:

* Select files by rewrite priority
* Send minimal dependency subgraphs to Ollama
* Rewrite files incrementally and safely

No architectural changes required.

---

## 🧪 Why This Design Works

✔ Deterministic (CI‑safe)
✔ Explainable (human‑readable decisions)
✔ Scales to large codebases
✔ LLM‑friendly
✔ Tooling‑agnostic

This mirrors how professional refactoring engines work (e.g., OpenRewrite).