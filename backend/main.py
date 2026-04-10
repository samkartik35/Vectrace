from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List
import json, os, random

from models import (
    StudentAnswer, MasteryProfile, DiagnosticResult, ConceptNode,
    LearningPathResponse, MomentumResponse,
    InitRequest, SkillRating, ReflectionSubmission,
)
from engine import CognitiveDiagnosticEngine, InitializationAgent

app = FastAPI(title="VecTrace – Kinematics Cognitive Diagnostic Agent")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

student_profiles: Dict[str, MasteryProfile] = {}
reflections: Dict[str, List[dict]] = {}  # student_id → list of reflection data
db: dict = {}


@app.on_event("startup")
async def startup_event():
    global db
    db_path = os.path.join(os.path.dirname(__file__), "data.json")
    with open(db_path, encoding="utf-8") as f:
        db = json.load(f)


def _engine() -> CognitiveDiagnosticEngine:
    return CognitiveDiagnosticEngine(db)


def _init_profile(student_id: str) -> MasteryProfile:
    return InitializationAgent(db).initialize_profile(student_id)


# ── Core Endpoints ───────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "VecTrace – Kinematics Diagnostic API"}


@app.get("/questions")
def get_questions():
    return db.get("questions", [])


@app.get("/concepts")
def get_concepts():
    return db.get("concepts", {})


@app.get("/concept_clusters")
def get_clusters():
    return db.get("concept_clusters", {})


# ── Initialization Agent Endpoint ────────────────────────────────────────────

@app.post("/initialize")
def initialize_student(req: InitRequest):
    """Initialization Agent: create a profile seeded with skill self-ratings."""
    cluster_ratings = {r.cluster_name: r.rating for r in req.ratings}
    profile = InitializationAgent(db).initialize_profile(req.student_id, cluster_ratings)

    # Assign A/B variant randomly on first init
    profile.ab_variant = random.choice(["A", "B"])
    student_profiles[req.student_id] = profile

    return {
        "message": "Profile initialised with skill ratings",
        "student_id": req.student_id,
        "ab_variant": profile.ab_variant,
        "concept_count": len(profile.concept_nodes),
    }


# ── Profile ──────────────────────────────────────────────────────────────────

@app.get("/profile/{student_id}", response_model=MasteryProfile)
def get_profile(student_id: str):
    if student_id not in student_profiles:
        raise HTTPException(404, "Profile not found")
    return student_profiles[student_id]


# ── Assessment Agent Endpoint ────────────────────────────────────────────────

class SubmitRequest(BaseModel):
    student_id: str
    question_id: str
    selected_option: str


@app.post("/submit_answer", response_model=DiagnosticResult)
def submit_answer(req: SubmitRequest):
    """Assessment + Graph Reasoning + Scheduler Agents: full diagnostic pipeline."""
    if req.student_id not in student_profiles:
        student_profiles[req.student_id] = _init_profile(req.student_id)

    answer = StudentAnswer(
        student_id=req.student_id,
        question_id=req.question_id,
        selected_option=req.selected_option,
    )
    try:
        result = _engine().evaluate(answer, student_profiles[req.student_id])
    except ValueError as e:
        raise HTTPException(404, str(e))

    student_profiles[req.student_id] = result.updated_profile
    return result


# ── Scheduler Agent: Learning Path ───────────────────────────────────────────

@app.get("/recommend/{student_id}", response_model=LearningPathResponse)
def recommend(student_id: str):
    """Scheduler Agent: analyse the student's graph and return a
    prioritised, personalised learning path with reasons and approaches."""
    if student_id not in student_profiles:
        student_profiles[student_id] = _init_profile(student_id)
    return _engine().recommend(student_profiles[student_id])


# ── Scheduler Agent: Momentum ────────────────────────────────────────────────

@app.get("/momentum/{student_id}", response_model=MomentumResponse)
def momentum(student_id: str):
    """Scheduler Agent: compute learning momentum from recent activity."""
    if student_id not in student_profiles:
        student_profiles[student_id] = _init_profile(student_id)
    return _engine().momentum(student_profiles[student_id])


# ── Reflection Prompt Endpoint ───────────────────────────────────────────────

@app.post("/reflect")
def submit_reflection(req: ReflectionSubmission):
    """Receive student reflection data after a wrong answer and update knowledge graph."""
    if req.student_id not in reflections:
        reflections[req.student_id] = []
    reflections[req.student_id].append({
        "question_id": req.question_id,
        "confusion_area": req.confusion_area,
    })
    
    # Update knowledge graph with these reflection weights
    if req.student_id in student_profiles:
        profile = student_profiles[req.student_id]
        updated_profile = _engine().reflect(req.student_id, req.question_id, req.confusion_area, req.weights, profile)
        student_profiles[req.student_id] = updated_profile

    return {"message": "Reflection recorded and graph updated", "total_reflections": len(reflections[req.student_id])}


# ── Reset ────────────────────────────────────────────────────────────────────

@app.delete("/profile/{student_id}")
def reset_profile(student_id: str):
    student_profiles.pop(student_id, None)
    reflections.pop(student_id, None)
    return {"message": "Reset."}
