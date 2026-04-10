from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal
from datetime import datetime

OptionType = Literal["correct", "conceptual_error", "procedural_error", "guess"]

OPTION_TYPE_WEIGHTS: Dict[str, float] = {
    "correct":          1.0,
    "procedural_error": 0.5,
    "conceptual_error": 0.0,
    "guess":            0.25,
}

class ConceptNode(BaseModel):
    concept_id: str
    name: str
    mastery: float = Field(default=0.5, ge=0.0, le=1.0)
    conceptual_error_count: int = 0
    procedural_error_count: int = 0
    guess_count: int = 0
    attempts: int = 0
    last_revision_time: Optional[datetime] = None
    prerequisites: List[str] = Field(default_factory=list)
    dependents: List[str] = Field(default_factory=list)

class CategoryWeights(BaseModel):
    correct: float = 0.0
    conceptual_error: float = 0.0
    procedural_error: float = 0.0
    guess: float = 0.0

class QuestionOption(BaseModel):
    id: str
    text: str
    option_type: OptionType
    weights: Optional[CategoryWeights] = None

class DiagnosticRule(BaseModel):
    flags: List[str]
    feedback: str

class Question(BaseModel):
    id: str
    text: str
    options: List[QuestionOption]
    correct_option: str
    concept_tags: List[str]
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    diagnostic_rules: Dict[str, DiagnosticRule] = {}

class StudentAnswer(BaseModel):
    student_id: str
    question_id: str
    selected_option: str

class MasteryProfile(BaseModel):
    student_id: str
    concept_nodes: Dict[str, ConceptNode] = Field(default_factory=dict)
    flagged_misconceptions: List[str] = Field(default_factory=list)
    consecutive_wrong: int = 0
    ab_variant: Literal["A", "B"] = "B"

class DiagnosticResult(BaseModel):
    is_correct: bool
    feedback: str
    option_type: OptionType
    updated_profile: MasteryProfile
    penalties_applied: Dict[str, float] = Field(default_factory=dict)
    consecutive_wrong: int = 0
    in_recovery: bool = False
    next_question_id: Optional[str] = None

# ── AI Learning Path Recommendation ──────────────────────────────────────────

class ConceptRecommendation(BaseModel):
    concept_id: str
    name: str
    emoji: str
    priority: int           # 1 = most urgent
    mastery: float
    status: str             # "blocked" | "needs_rework" | "improving" | "not_started" | "polish" | "maintain"
    reason: str             # student-facing explanation
    approach: str           # concrete next step
    error_breakdown: Dict[str, int] = Field(default_factory=dict)

class LearningPathResponse(BaseModel):
    student_id: str
    generated_at: str
    summary: str
    top_priority_concept: Optional[str] = None
    path: List[ConceptRecommendation]

# ── Initialization (skill self-rating) ───────────────────────────────────────

class SkillRating(BaseModel):
    cluster_name: str
    rating: int = Field(ge=0, le=5)

class InitRequest(BaseModel):
    student_id: str
    ratings: List[SkillRating]

# ── Reflection Prompt ────────────────────────────────────────────────────────

class ReflectionSubmission(BaseModel):
    student_id: str
    question_id: str
    confusion_area: str     # "formula_selection" | "vector_direction" | "calculation" | "not_sure"
    weights: CategoryWeights# 4 categories weights

# ── Momentum ─────────────────────────────────────────────────────────────────

class MomentumResponse(BaseModel):
    student_id: str
    momentum: float         # 0-100
    label: str              # "Building" | "Steady" | "Strong"
    recent_attempts: int
    recent_correct: int
