Grobot AI Campaign Studio
Overview

Grobot AI Campaign Studio is a Multi-Agent AI system that automatically generates personalized outbound sales campaigns using Retrieval-Augmented Generation (RAG) and Google Gemini.

Instead of relying solely on a large language model, the platform retrieves relevant high-performing historical campaigns, analyzes their successful patterns, and uses multiple AI agents to generate, validate, and structure new campaigns tailored to the user's requirements.

Features
🤖 Multi-Agent AI Architecture
🔍 Retrieval-Augmented Generation (RAG)
📊 Performance-based campaign retrieval and ranking
📝 AI-generated outbound campaigns
🌳 Smart branching campaign flows
📈 Campaign analysis and writing insights
💾 ChromaDB vector database
⚡ FastAPI backend
System Workflow
User enters campaign requirements:
Goal
Product / Service
Target Audience
Industry
Tone of Voice
Campaign Type
The Retriever Agent searches the vector database for similar successful campaigns.
The Ranking Engine selects the highest-quality campaigns based on:
Semantic similarity
Historical performance metrics
The Analyzer Agent extracts successful writing patterns and best practices.
The Planner Agent designs the campaign structure and messaging sequence.
The Generator Agent creates a new campaign using:
User requirements
Retrieved campaign context
Analyzer recommendations
The Evaluator Agent validates the generated campaign before returning the final result.
Project Structure
AI Agent/
│
├── agents/               # Multi-agent implementation
│   ├── planner.py
│   ├── retriever.py
│   ├── analyzer.py
│   ├── generator.py
│   └── evaluator.py
│
├── services/             # Core business logic
│   ├── campaign_builder.py
│   ├── rag_service.py
│   └── ranking.py
│
├── parser/               # Campaign parsing and cleaning
│
├── prompts/              # AI prompts for each agent
│
├── vector_store/         # ChromaDB integration
│
├── scripts/              # Data ingestion pipeline
│
├── data/                 # Campaign dataset and embeddings
│
├── app.py                # FastAPI application
└── requirements.txt
Technologies Used
Python
FastAPI
Google Gemini
ChromaDB
Retrieval-Augmented Generation (RAG)
Vector Embeddings
Multi-Agent AI Architecture
AI Architecture
User Input
      │
      ▼
Retriever Agent
      │
      ▼
Ranking Engine
      │
      ▼
Analyzer Agent
      │
      ▼
Planner Agent
      │
      ▼
Generator Agent
      │
      ▼
Evaluator Agent
      │
      ▼
Generated Campaign
Output

The system generates:

Personalized outbound campaigns
Simple or Smart (Branching) campaign flows
Campaign timeline
Visual flowchart
Retrieved knowledge sources
Campaign writing guidelines
Exportable campaign configuration

This project combines RAG, semantic search, and a multi-agent AI pipeline to produce context-aware, data-driven outbound sales campaigns based on successful historical examples.
