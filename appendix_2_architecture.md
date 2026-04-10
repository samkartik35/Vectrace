```mermaid
graph TD
    classDef main fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    classDef state fill:#fff3e0,stroke:#e65100,stroke-width:2px;
    classDef logic fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px;
    classDef data fill:#f3e5f5,stroke:#4a148c,stroke-width:2px;

    %% Components
    StudentInput["Student Multimodal Input<br/>(Answer + Confidence [1-5])"]:::main
    
    subgraph Agent Architecture
        Interface["Agent Interface Layer"]:::main
        InferenceEngine["Diagnostic Inference Engine"]:::logic
        StateManager["Student State Manager"]:::state
        KnowledgeGraph[("Physics Concept<br/>Knowledge Graph<br/>(20 Nodes)")]:::data
        ContentRepo[("Content Repository<br/>(30 Questions)")]:::data
    end
    
    TeacherDashboard["Teacher Diagnostic Dashboard<br/>(Cognitive Profile View)"]:::main

    %% Data Flow
    StudentInput -->|JSON Payload| Interface
    Interface -->|Parse/Validate| InferenceEngine
    
    InferenceEngine -->|Query Question Rules| ContentRepo
    InferenceEngine -->|Query Dependent Concepts| KnowledgeGraph
    
    InferenceEngine -->|Apply Confidence Penalty<br/>& Outcome Rule| StateManager
    
    StateManager -->|Update Mastery Vector<br/>[Concept A: 0.8, Concept B: 0.3]| StateManager
    
    StateManager -->|Persist Profile| TeacherDashboard
    
    TeacherDashboard -.->|Identifies Misconceptions| ActionableInsights["Pedagogical Interventions"]
```
