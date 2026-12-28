# UML & Architecture Diagrams

## 1. System Architecture Flowchart
```mermaid
flowchart LR
    U["Entrepreneur / Analyst (React + Vite UI)"] -->|REST JSON| API["FastAPI Backend (/analyze-startup)"]
    API --> AI["AI Idea Analyzer (Configurable LLM / Graceful Notice)"]
    API --> ML["ML Predictor (Calibrated XGBoost + SHAP)"]
    API --> MKT["Market Validation Service"]
    API --> FIN["Financial Feasibility Engine"]
    API --> RISK["8-Dimension Risk Assessor"]
    API --> COMP["Competitor Analyzer"]
    API --> SWOT["SWOT & Recommendation Engine"]
    API --> DB["PostgreSQL / SQLite Fallback (SQLAlchemy ORM)"]
    API --> PDF["ReportLab PDF Generator"]
    PDF --> U
```

## 2. End-to-End Validation Sequence Diagram
```mermaid
sequenceDiagram
    participant User as User (React Dashboard)
    participant API as FastAPI (/analyze-startup)
    participant Orch as ValidationOrchestrator
    participant ML as Calibrated XGBoost + SHAP
    participant DB as PostgreSQL / SQLite
    participant PDF as ReportLab PDF

    User->>API: Submit Sections A-F StartupInputSchema
    API->>Orch: run_full_validation()
    Orch->>ML: predict(features)
    ML-->>Orch: success_probability, reliability, SHAP factors
    Orch->>Orch: Market, Financial, Risk, Competitor, SWOT, Recommendations
    Orch->>DB: save_full_analysis() across 7 normalized tables
    DB-->>Orch: analysis_id
    Orch->>PDF: generate_pdf_report()
    PDF-->>Orch: pdf_report_path
    Orch-->>API: ValidationResult JSON
    API-->>User: Render Results Dashboard + Download PDF
```

## 3. Database Entity-Relationship Diagram
```mermaid
erDiagram
    startup_submissions ||--o{ startup_analyses : "has"
    startup_analyses ||--|| prediction_results : "stores"
    startup_analyses ||--|| financial_results : "stores"
    startup_analyses ||--|| risk_assessments : "stores"
    startup_analyses ||--|| recommendations : "stores"
    startup_analyses ||--o{ analysis_history : "logs"
```

## 4. Core Domain Class Diagram
```mermaid
classDiagram
    class StartupSuccessPredictor {
        +bool is_ready
        +predict(startup_input) dict
        -_explain_instance(features_df) list
    }
    class ValidationOrchestrator {
        +run_full_validation(startup_input, db) dict
    }
    class StartupAnalysisRepository {
        +save_full_analysis(startup_input, result) int
        +list_history(limit) list
        +get_analysis_detail(analysis_id) dict
        +delete_analysis(analysis_id) bool
    }
    ValidationOrchestrator --> StartupSuccessPredictor
    ValidationOrchestrator --> StartupAnalysisRepository
```
