"""
VecTrace Backend Unit Tests
============================
Tests all 4 agentic modules: Initialization, Assessment, Graph Reasoning, Scheduler.
"""
import json
import os
import pytest
from models import StudentAnswer, MasteryProfile, ConceptNode
from engine import (
    CognitiveDiagnosticEngine,
    InitializationAgent,
    AssessmentAgent,
    GraphReasoningAgent,
    SchedulerAgent,
)

# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def db():
    db_path = os.path.join(os.path.dirname(__file__), "data.json")
    with open(db_path, encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def engine(db):
    return CognitiveDiagnosticEngine(db)


@pytest.fixture
def fresh_profile(db):
    return InitializationAgent(db).initialize_profile("test_student")


# ══════════════════════════════════════════════════════════════════════════════
# Agent 1 — Initialization Agent Tests
# ══════════════════════════════════════════════════════════════════════════════

class TestInitializationAgent:
    def test_creates_all_concept_nodes(self, db):
        agent = InitializationAgent(db)
        profile = agent.initialize_profile("s1")
        assert len(profile.concept_nodes) == len(db["concepts"])

    def test_default_mastery_is_half(self, db):
        agent = InitializationAgent(db)
        profile = agent.initialize_profile("s1")
        for node in profile.concept_nodes.values():
            assert node.mastery == 0.5

    def test_skill_ratings_set_mastery(self, db):
        agent = InitializationAgent(db)
        profile = agent.initialize_profile("s1", {"Vectors": 5, "Velocity": 0})
        # Vectors concepts should have mastery = 5/5 * 0.8 = 0.8
        for cid in db["concept_clusters"].get("Vectors", []):
            if cid in profile.concept_nodes:
                assert profile.concept_nodes[cid].mastery == pytest.approx(0.8, abs=0.01)
        # Velocity concepts should have mastery = 0/5 * 0.8 = 0.0
        for cid in db["concept_clusters"].get("Velocity", []):
            if cid in profile.concept_nodes:
                assert profile.concept_nodes[cid].mastery == pytest.approx(0.0, abs=0.01)

    def test_mastery_capped_at_08(self, db):
        agent = InitializationAgent(db)
        profile = agent.initialize_profile("s1", {"Vectors": 5})
        for cid in db["concept_clusters"].get("Vectors", []):
            if cid in profile.concept_nodes:
                assert profile.concept_nodes[cid].mastery <= 0.8


# ══════════════════════════════════════════════════════════════════════════════
# Agent 2 — Assessment Agent Tests
# ══════════════════════════════════════════════════════════════════════════════

class TestAssessmentAgent:
    def test_correct_answer_increases_mastery(self, db, fresh_profile):
        agent = AssessmentAgent(db)
        q = db["questions"][0]  # K-Q01, correct option A
        initial = fresh_profile.concept_nodes[q["concept_tags"][0]].mastery
        answer = StudentAnswer(student_id="test", question_id=q["id"], selected_option=q["correct_option"])
        option_type, is_correct, penalties, question = agent.evaluate(answer, fresh_profile)
        assert is_correct is True
        assert option_type == "correct"
        assert fresh_profile.concept_nodes[q["concept_tags"][0]].mastery > initial

    def test_conceptual_error_decreases_mastery(self, db, fresh_profile):
        agent = AssessmentAgent(db)
        # K-Q02: option D is conceptual_error
        initial = fresh_profile.concept_nodes["K-01"].mastery
        answer = StudentAnswer(student_id="test", question_id="K-Q02", selected_option="D")
        option_type, is_correct, penalties, _ = agent.evaluate(answer, fresh_profile)
        assert is_correct is False
        assert option_type == "conceptual_error"
        assert fresh_profile.concept_nodes["K-01"].mastery < initial

    def test_confidence_weighted_penalty_scales_with_mastery(self, db):
        # Higher mastery → stronger penalty
        agent = AssessmentAgent(db)

        # Profile with low mastery
        low_profile = InitializationAgent(db).initialize_profile("low", {"Equations of Motion": 1})
        m_before_low = low_profile.concept_nodes["K-01"].mastery

        # Profile with high mastery
        high_profile = InitializationAgent(db).initialize_profile("high", {"Equations of Motion": 5})
        m_before_high = high_profile.concept_nodes["K-01"].mastery

        # Same wrong answer on both
        ans = StudentAnswer(student_id="test", question_id="K-Q02", selected_option="D")
        agent.evaluate(ans, low_profile)
        low_drop = m_before_low - low_profile.concept_nodes["K-01"].mastery

        ans2 = StudentAnswer(student_id="test", question_id="K-Q02", selected_option="D")
        agent.evaluate(ans2, high_profile)
        high_drop = m_before_high - high_profile.concept_nodes["K-01"].mastery

        # Higher mastery student should get a bigger penalty
        assert high_drop > low_drop


# ══════════════════════════════════════════════════════════════════════════════
# Agent 3 — Graph Reasoning Agent Tests
# ══════════════════════════════════════════════════════════════════════════════

class TestGraphReasoningAgent:
    def test_conceptual_error_propagates_to_prerequisites(self, db, fresh_profile):
        agent = GraphReasoningAgent(db)
        from models import Question
        # K-Q02: conceptual error option D, flags K-01
        q_data = next(q for q in db["questions"] if q["id"] == "K-Q02")
        question = Question(**q_data)
        initial_k01 = fresh_profile.concept_nodes["K-01"].mastery
        penalties = {}
        agent.propagate(fresh_profile, "conceptual_error", question, "D", penalties)
        assert fresh_profile.concept_nodes["K-01"].mastery < initial_k01
        assert "K-01" in penalties

    def test_procedural_error_no_propagation(self, db, fresh_profile):
        agent = GraphReasoningAgent(db)
        from models import Question
        q_data = next(q for q in db["questions"] if q["id"] == "K-Q01")
        question = Question(**q_data)
        penalties = {}
        # Snapshot all mastery values
        snapshot = {cid: n.mastery for cid, n in fresh_profile.concept_nodes.items()}
        agent.propagate(fresh_profile, "procedural_error", question, "B", penalties)
        # No concept mastery should change from propagation
        for cid, m in snapshot.items():
            assert fresh_profile.concept_nodes[cid].mastery == m


# ══════════════════════════════════════════════════════════════════════════════
# Agent 4 — Scheduler Agent Tests
# ══════════════════════════════════════════════════════════════════════════════

class TestSchedulerAgent:
    def test_recovery_mode_selects_easy_questions(self, db, fresh_profile):
        agent = SchedulerAgent(db)
        easy_ids = {q["id"] for q in db["questions"] if q.get("difficulty") == "easy"}
        # In recovery mode, should prefer easy questions
        results = set()
        for _ in range(20):
            qid = agent.get_adaptive_next_question(fresh_profile, db["questions"], "K-Q03", True)
            if qid:
                results.add(qid)
        # At least one easy question should be selected
        assert results & easy_ids

    def test_recommend_returns_all_concepts(self, db, fresh_profile):
        agent = SchedulerAgent(db)
        resp = agent.recommend(fresh_profile)
        assert len(resp.path) == len(agent.CONCEPT_META)
        assert resp.top_priority_concept is not None

    def test_momentum_zero_for_fresh_profile(self, db, fresh_profile):
        agent = SchedulerAgent(db)
        m = agent.compute_momentum(fresh_profile)
        assert m.momentum == 0
        assert m.label == "Building"


# ══════════════════════════════════════════════════════════════════════════════
# Orchestrator Tests (Full Pipeline)
# ══════════════════════════════════════════════════════════════════════════════

class TestCognitiveDiagnosticEngine:
    def test_full_evaluate_pipeline(self, engine, fresh_profile):
        ans = StudentAnswer(student_id="test", question_id="K-Q01", selected_option="A")
        result = engine.evaluate(ans, fresh_profile)
        assert result.is_correct is True
        assert result.feedback
        assert result.next_question_id is not None

    def test_consecutive_wrong_triggers_recovery(self, engine, fresh_profile):
        # Submit 3 wrong answers in a row
        for _ in range(3):
            ans = StudentAnswer(student_id="test", question_id="K-Q01", selected_option="D")
            result = engine.evaluate(ans, fresh_profile)
        assert result.in_recovery is True
        assert result.consecutive_wrong >= 3

    def test_correct_answer_resets_consecutive_wrong(self, engine, fresh_profile):
        # Get 2 wrong, then 1 correct
        for _ in range(2):
            engine.evaluate(StudentAnswer(student_id="test", question_id="K-Q01", selected_option="D"), fresh_profile)
        engine.evaluate(StudentAnswer(student_id="test", question_id="K-Q01", selected_option="A"), fresh_profile)
        assert fresh_profile.consecutive_wrong == 0
