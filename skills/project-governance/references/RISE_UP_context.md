# AI-Powered Post-Incident Video Analysis and Reporting System

## Project Overview

A video analytics system that automates post-incident investigation by enabling natural language search of historical surveillance footage and generating structured incident reports from relevant video segments.

**Sponsor:** NVIDIA (NVAITC)

---

## Problem

Security and operations teams must manually review large volumes of surveillance footage to investigate incidents (trespassing, robbery, pickpocketing, suspicious behaviour, operational disruptions). This is labour-intensive, inconsistent, and slow.

---

## Solution

End-to-end pipeline:
1. Ingest and process surveillance video
2. Index video using NVIDIA VSS (generates summaries, embeddings, metadata)
3. Accept natural language queries to retrieve relevant clips via NVIDIA NIM
4. Generate structured incident reports using Nemotron-3
5. Aggregate reports into an analytics dashboard for triage, trend analysis, and operational insights

---

## Core Technology Stack

| Layer | Technology |
|---|---|
| Video indexing & retrieval | NVIDIA Video Search and Summarization (VSS) / VSS Blueprint |
| LLM inference | NVIDIA NIM |
| Report generation model | Nemotron-3 |
| Application layer | Python, FastAPI |
| Frontend | Streamlit (or lightweight web UI) |
| Storage | Cloud object storage + relational database |

---

## User Roles

**Security Analyst**
- Submits natural language incident queries
- Reviews AI-generated incident reports
- Refines and saves reports to incident database

**Operations Manager**
- Monitors aggregated incident trends via dashboard
- Filters by time, location, category
- Uses insights for patrol scheduling and resource allocation

---

## Functional Scope

**Must have:**
- Video ingestion and processing pipeline
- NVIDIA VSS integration for searchable video representations (summaries, embeddings, metadata)
- Natural language video search via NVIDIA NIM
- Structured incident report generation (timestamps, locations, incident description, supporting evidence)
- Web dashboard: video search, incident review, report generation, analytics, evaluation metrics

**Nice to have:**
- Incident classification and prioritisation for triage
- Performance evaluation (precision, recall, F1-score, report quality)
- Validation using public datasets (e.g., VIRAT) and synthetic scenarios
- Usability testing

---

## Incident Report Structure

Each report should contain:
- What happened
- When it occurred (timestamps)
- Where it occurred (location)
- Who was involved
- Supporting evidence (video segments)

---

## Use Cases

**Use Case 1 - Incident Investigation:**
Analyst submits a query (e.g., "suspicious activity near entrance between 6pm–8pm"). System retrieves relevant clips, analyses context, generates a structured report. Analyst reviews, refines, and saves report to database.

**Use Case 2 - Operational Monitoring:**
Operations manager views aggregated incident trends on dashboard, filters by time/location/category, uses insights for resource allocation and patrol planning.

---

## Key Assumptions

- Incidents are visually observable (physical interactions/actions)
- VSS segments video into meaningful "incident units"
- Users will describe queries with some specificity (not just "what happened here")
- Users will verify AI-generated reports before acting on them
- Dataset is representative of real-world scenarios (varied lighting, crowd density, camera angles)

---

## Key Risks

| Risk | Mitigation |
|---|---|
| AI reports don't match stakeholder interpretation | Define clear incident categories; standardise report format |
| Slow retrieval/report generation via API | Use short pre-processed clips |
| Integration complexity (VSS + NIM + Nemotron-3) | Iterative unit and integration testing |
| User over-reliance on AI outputs | Enforce human review step before reports are saved |

---

## Evaluation (Critical)

### Retrieval Quality
- Precision, recall, F1-score on video segment retrieval
- Goal: maximise both precision and recall for natural language queries

### Report Quality
- **Accuracy** - does the report correctly reflect what happened in the footage?
- **Completeness** - are all key fields present (what, when, where, who, evidence)?
- **Clarity** - is the report readable and unambiguous to a non-technical analyst?

### Component Contribution (Ablation Analysis)
- Evaluate the individual contribution of each component: VSS (retrieval), NIM (inference), Nemotron-3 (report generation)
- Determine which components most affect end-to-end quality

### Operational Impact (Use Case 2)
- Compare system-assigned incident priorities against human judgement
- Assess usefulness of dashboard insights for resource allocation decisions
- Measure investigation time reduction vs. manual review baseline

### Data Governance (Evaluation Foundation)
- Clear definitions of incident categories, keywords, and assumptions must be established before evaluation
- Consistent labelling is required for meaningful precision/recall computation
