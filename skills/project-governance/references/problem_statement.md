# Video-Driven Incident Search and Reporting

## Description


Large volumes of video are generated daily in public and shared environments. Extracting meaningful information from these videos, such as identifying incidents, understanding what happened, and producing clear summaries—remains largely manual and inefficient.


This project develops a video-driven incident search and reporting system that enables users to query video content using natural language and automatically generate concise incident summaries from relevant video segments.


The system leverages NVIDIA Video Search and Summarization (VSS) to index and retrieve semantically relevant video clips, and Nemotron-3 deployed via NVIDIA NIM to transform retrieved video context into structured, human-readable incident reports.


By converting unstructured video data into searchable and actionable information, this project demonstrates how vision-language AI can improve situational awareness, reduce manual review effort, and support responsible decision-making, aligning with AI-for-Social-Good objectives.


## Objective
- Build a semantic video search pipeline using NVIDIA VSS.
- Enable natural language incident queries over video content.
- Generate clear, structured incident summaries using Nemotron-3 via NVIDIA NIM.
- Deliver a working end-to-end prototype demonstrating video-to-text intelligence.
- Evaluate system effectiveness in terms of relevance, clarity, and usability.
1. Functional VSS Prototype (MVP) including Report Generation and GUI
2. Code & Technical Documentation
3. Final Report
4. Presentation, Video and Poster
Any other info
Project should utilise NVIDIA Technologies
- NVIDIA Video Search and Summarization (VSS) / VSS Blueprint
- NVIDIA NIM
- Nemotron-3


### Supporting Stack is up to the project team to decide. Suggestion:
- Backend: Python, FastAPI etc
- Frontend: Web UI (React or lightweight HTML/JS etc)
- Storage: Local or cloud object storage
- Compute: Via NVIDIA NIM API service

