# AI-Powered Candidate Ranking System

An intelligent candidate ranking application that evaluates and ranks job applicants based on their skills, experience, professional background, and relevance to a target job description.

## Overview

The Candidate Ranking System uses AI-powered semantic matching and multiple candidate evaluation features to identify suitable candidates for a specific job role.

It combines sentence embeddings, feature-based scoring, and optional cross-encoder reranking to generate a ranked list of candidates with evaluation scores and reasoning.

## Key Features

- **AI-Based Candidate Matching:** Matches candidate profiles against job requirements using semantic similarity.
- **Automated Candidate Ranking:** Calculates composite scores to rank candidates.
- **Skill and Experience Evaluation:** Evaluates professional experience, technical skills, and career background.
- **Semantic Search:** Uses sentence embeddings to measure relevance between candidate profiles and job requirements.
- **Cross-Encoder Reranking:** Improves ranking accuracy through an optional two-stage reranking process.
- **Candidate Evaluation:** Generates scores and explanations for shortlisted candidates.
- **Interactive Interface:** Provides a simple interface for uploading candidate data and viewing ranking results.

## Technology Stack

- **Programming Language:** Python
- **Frontend:** Gradio
- **Machine Learning:** Sentence Transformers
- **NLP:** Semantic Similarity, Text Embeddings
- **Data Processing:** Pandas, NumPy
- **AI Models:** BAAI/bge-small-en-v1.5, Cross-Encoder Models

## Project Structure

```text
candidate-ranking-system/
│
├── features/
├── app.py
├── keywords.py
├── precompute.py
├── rank.py
├── reasoning.py
├── requirements.txt
├── stats.json
├── submission.csv
├── submission_metadata.yaml
└── .gitignore
```

## How It Works

1. **Candidate Data Upload:** Upload candidate profiles in JSONL format.
2. **Text Processing:** Extract relevant information from candidate profiles.
3. **Semantic Embeddings:** Convert candidate information into vector embeddings.
4. **Feature Evaluation:** Calculate multiple scores based on candidate relevance and professional qualifications.
5. **Candidate Ranking:** Generate composite scores and arrange candidates in descending order.
6. **Reranking:** Optionally apply cross-encoder models to improve the ranking of shortlisted candidates.
7. **Results:** Display the top 10 candidates with their scores, profile information, and evaluation reasoning.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/dinu-123/candidate-ranking-system.git
cd candidate-ranking-system
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python app.py
```

### 4. Access the Application

Open the local Gradio URL displayed in your terminal.

### Input Format

The application accepts candidate data in JSONL format (`.jsonl` or `.json`), with one candidate record per line.

The application supports up to 500 candidate records per batch.

## Ranking Methodology

The ranking pipeline combines multiple evaluation factors:

- Semantic similarity between candidate profiles and job requirements.
- Production machine learning experience.
- Candidate availability.
- Job description-matched skill assessments.
- Career progression and specialization.
- Notice period, GitHub profile, logistics, and market fit.

An optional cross-encoder ensemble performs additional reranking of shortlisted candidates.

## Future Enhancements

- Support for PDF and DOCX resume uploads.
- Job description customization.
- Advanced candidate filtering and search.
- Detailed candidate comparison dashboards.
- Exportable ranking reports.
- Enhanced evaluation and explainability.

## Author

**Dinesh Vatala**

GitHub: [@dinu-123](https://github.com/dinu-123)

---

*This repository builds upon an existing implementation. Original project attribution and applicable license terms are retained.*
