# 🚀 Grobot AI Campaign Studio

[![Python](https://shields.io)](https://python.org)
[![FastAPI](https://shields.io)](https://tiangolo.com)
[![Google Gemini](https://shields.io)](https://deepmind.google)
[![Vector DB](https://shields.io)](https://trychroma.com)

**Grobot AI Campaign Studio** is a state-of-the-art Multi-Agent AI system that automatically generates highly personalized outbound sales campaigns using Retrieval-Augmented Generation (RAG) and Google Gemini.

Instead of relying solely on a baseline large language model, this platform retrieves relevant high-performing historical campaigns, analyzes their successful patterns, and deploys multiple specialized AI agents to generate, validate, and structure new conversion-optimized campaigns tailored to your exact requirements.

---

## ✨ Features

*   🤖 **Multi-Agent AI Architecture** – Specialized agents handling planning, generation, and quality evaluation.
*   🔍 **Advanced RAG Pipeline** – Context-aware campaign generation using historical top-performing data.
*   📊 **Performance-Based Ranking** – Semantic search paired with historical metrics to fetch the best source material.
*   🌳 **Smart Branching Flows** – Generates multi-step, conditional campaign messaging sequences.
*   📈 **Deep Analytics** – Extracts actionable writing patterns and insights from past successes.
*   💾 **Vector Store Integration** – Powered by ChromaDB for ultra-fast embedding storage and retrieval.
*   ⚡ **Modern Backend** – Built with FastAPI for high-performance, asynchronous API execution.

---

## ⚙️ AI Architecture & Workflow

```text
 ┌───────────────┐
 │  User Input   │
 └───────┬───────┘
         ▼
 ┌───────────────┐      ┌───────────────┐
 │   Retriever   │◄────►│   ChromaDB    │
 │     Agent     │      │ (Vector Store)│
 └───────┬───────┘      └───────────────┘
         ▼
 ┌───────────────┐
 │Ranking Engine │ (Filters by performance & similarity)
 └───────┬───────┘
         ▼
 ┌───────────────┐
 │Analyzer Agent │ (Extracts successful writing patterns)
 └───────┬───────┘
         ▼
 ┌───────────────┐
 │ Planner Agent │ (Designs structural messaging sequences)
 └───────┬───────┘
         ▼
 ┌───────────────┐
 │Generator Agent│ (Compiles input + patterns + guidelines)
 └───────┬───────┘
         ▼
 ┌───────────────┐
 │Evaluator Agent│ (Validates quality and alignment)
 └───────┬───────┘
         ▼
 ┌────────────────────────────────┐
 │ 🎉 Final Generated Campaign UI │
 └────────────────────────────────┘
```

### Detailed System Workflow
1.  **User Input:** You provide the foundational requirements: *Goal, Product/Service, Target Audience, Industry, Tone of Voice, and Campaign Type.*
2.  **Context Retrieval:** The **Retriever Agent** queries ChromaDB for relevant historical campaigns.
3.  **Algorithmic Filtering:** The **Ranking Engine** selects the gold-standard reference campaigns based on semantic similarity and historical conversion metrics.
4.  **Pattern Analysis:** The **Analyzer Agent** dissects the retrieved campaigns to extract successful hooks, frameworks, and writing styles.
5.  **Sequence Design:** The **Planner Agent** maps out the optimal messaging timeline and logic gates.
6.  **Contextual Synthesis:** The **Generator Agent** leverages Google Gemini to draft the net-new copy.
7.  **Quality Assurance:** The **Evaluator Agent** reviews the generated assets against compliance and original user goals before delivering the output.

---

## 📦 Project Structure

```bash
AI Agent/
├── agents/               # Multi-agent core implementation
│   ├── planner.py        # Sequence & strategy planning
│   ├── retriever.py      # Vector DB interface
│   ├── analyzer.py       # Pattern and insight extraction
│   ├── generator.py      # Copywriting and LLM orchestration
│   └── evaluator.py      # Quality assurance guardrails
│
├── services/             # Core business logic
│   ├── campaign_builder.py
│   ├── rag_service.py
│   └── ranking.py
│
├── parser/               # Data cleaning and campaign parsing modules
├── prompts/              # System & engineering prompts for each agent
├── vector_store/         # ChromaDB embedding configurations
├── scripts/              # Data ingestion and ETL pipeline
├── data/                 # Raw campaign datasets and local embeddings
├── app.py                # FastAPI entry point application
└── requirements.txt      # Project dependencies
```

---

## 🛠️ Technologies Used

*   **Language:** Python 3.9+
*   **Framework:** FastAPI
*   **LLM Provider:** Google Gemini API
*   **Database:** ChromaDB (Vector Database)
*   **Architecture:** Retrieval-Augmented Generation (RAG) & Multi-Agent Orchestration

---

## 📤 Output Artifacts

The system constructs a comprehensive campaign package containing:
*   🎯 Personalized outbound sales copy
*   🌿 Simple or Smart (Branching) sequence logical steps
*   📅 Visual campaign schedule and timeline
*   📊 Flowchart structures mapping customer journeys
*   📖 References to retrieved knowledge sources
*   📝 Extracted writing guidelines and style sheets
*   💾 Exportable campaign JSON configurations
