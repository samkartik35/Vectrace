"""
VecTrace — Modular Agentic Diagnostic Engine
=============================================

Four autonomous agents collaborate on a shared knowledge graph:

  1. InitializationAgent   – builds initial student state from skill self-ratings
  2. AssessmentAgent       – interprets diagnostic answer signals, applies mastery updates
  3. GraphReasoningAgent   – propagates weaknesses across prerequisite edges
  4. SchedulerAgent        – generates adaptive revision paths & selects next questions
"""

import random
from datetime import datetime, timezone
from models import (
    StudentAnswer, MasteryProfile, DiagnosticResult, Question,
    ConceptNode, OPTION_TYPE_WEIGHTS,
    ConceptRecommendation, LearningPathResponse,
    MomentumResponse,
)

DIFFICULTY_DELTA = {"easy": 0.07, "medium": 0.10, "hard": 0.14}


# ════════════════════════════════════════════════════════════════════════════
# Agent 1 — Initialization Agent
# ════════════════════════════════════════════════════════════════════════════

class InitializationAgent:
    """Collects skill self-ratings and builds the initial knowledge graph state.

    Agentic behaviour:
    • Autonomously maps cluster ratings to individual concept mastery values
    • Initialises all 20 concept nodes in the DAG
    • Caps initial mastery at 0.8 (practical mastery threshold)
    """

    def __init__(self, db: dict):
        self.db = db

    def initialize_profile(self, student_id: str, cluster_ratings: dict[str, int] | None = None) -> MasteryProfile:
        """Create a fresh profile, optionally seeded with cluster skill ratings.

        Args:
            student_id: unique student identifier
            cluster_ratings: e.g. {"Vectors": 4, "Velocity": 2, ...} — scale 0–5
        """
        nodes: dict[str, ConceptNode] = {}
        clusters = self.db.get("concept_clusters", {})

        # Build a concept → cluster lookup
        concept_to_cluster: dict[str, str] = {}
        for cluster_name, concept_ids in clusters.items():
            for cid in concept_ids:
                concept_to_cluster[cid] = cluster_name

        for cid, meta in self.db.get("concepts", {}).items():
            initial_mastery = 0.5  # default prior

            if cluster_ratings:
                cluster = concept_to_cluster.get(cid)
                if cluster and cluster in cluster_ratings:
                    rating = max(0, min(5, cluster_ratings[cluster]))
                    # Convert 0–5 → 0–0.8 mastery
                    initial_mastery = (rating / 5) * 0.8

            nodes[cid] = ConceptNode(
                concept_id=cid,
                name=meta.get("name", cid),
                mastery=initial_mastery,
                prerequisites=meta.get("prerequisites", []),
                dependents=meta.get("dependents", []),
            )

        return MasteryProfile(student_id=student_id, concept_nodes=nodes)


# ════════════════════════════════════════════════════════════════════════════
# Agent 2 — Assessment Agent
# ════════════════════════════════════════════════════════════════════════════

class AssessmentAgent:
    """Interprets diagnostic answer signals and applies mastery updates.

    Agentic behaviour:
    • Classifies error type from the chosen option (correct / conceptual / procedural / guess)
    • If explicit option weights are provided, calculates a blended penalty based on four categories.
    • Applies difficulty-scaled mastery delta
    • Applies confidence-weighted penalty:  adjusted = base × (1 + 0.5 × confidence)
      where confidence = mastery / 0.8
    • Tracks error counters per concept
    """

    def __init__(self, db: dict):
        self.db = db

    def _get_or_create_node(self, profile: MasteryProfile, concept_id: str) -> ConceptNode:
        if concept_id not in profile.concept_nodes:
            meta = self.db.get("concepts", {}).get(concept_id, {})
            profile.concept_nodes[concept_id] = ConceptNode(
                concept_id=concept_id,
                name=meta.get("name", concept_id),
                prerequisites=meta.get("prerequisites", []),
                dependents=meta.get("dependents", []),
            )
        return profile.concept_nodes[concept_id]

    def evaluate(self, answer: StudentAnswer, profile: MasteryProfile) -> tuple[str, bool, dict, Question]:
        """Process an answer and update mastery in-place.

        Returns:
            (option_type, is_correct, penalties, question)
        """
        question_data = next(
            (q for q in self.db.get("questions", []) if q["id"] == answer.question_id), None
        )
        if not question_data:
            raise ValueError(f"Question '{answer.question_id}' not found.")

        question = Question(**question_data)
        chosen_opt = next((o for o in question.options if o.id == answer.selected_option), None)
        if not chosen_opt:
            raise ValueError(f"Option '{answer.selected_option}' not found.")

        option_type = chosen_opt.option_type
        is_correct = option_type == "correct"
        delta = DIFFICULTY_DELTA.get(question.difficulty, 0.10)
        now = datetime.now(timezone.utc)
        penalties: dict[str, float] = {}

        for concept_id in question.concept_tags:
            node = self._get_or_create_node(profile, concept_id)
            node.attempts += 1
            node.last_revision_time = now

            # Confidence-weighted penalty: higher mastery → stronger penalty
            confidence = node.mastery / 0.8 if node.mastery > 0 else 0
            confidence_mult = 1 + 0.5 * confidence

            # If option has explicit weights, use them
            if chosen_opt.weights:
                w = chosen_opt.weights
                if w.correct > 0:
                    node.mastery = min(1.0, node.mastery + delta * w.correct)
                
                pen = delta * confidence_mult * (
                    w.conceptual_error * 1.0 +
                    w.procedural_error * 0.4 +
                    w.guess * 0.1
                )
                if pen > 0:
                    node.mastery = max(0.0, node.mastery - pen)
                    penalties[concept_id] = -pen

                    if w.conceptual_error >= w.procedural_error and w.conceptual_error >= w.guess:
                        node.conceptual_error_count += 1
                        if concept_id not in profile.flagged_misconceptions:
                            profile.flagged_misconceptions.append(concept_id)
                    elif w.procedural_error >= w.conceptual_error and w.procedural_error >= w.guess:
                        node.procedural_error_count += 1
                    else:
                        node.guess_count += 1
            else:
                if option_type == "correct":
                    node.mastery = min(1.0, node.mastery + delta)
                elif option_type == "procedural_error":
                    pen = delta * 0.4 * confidence_mult
                    node.mastery = max(0.0, node.mastery - pen)
                    node.procedural_error_count += 1
                    penalties[concept_id] = -pen
                elif option_type == "conceptual_error":
                    pen = delta * 1.0 * confidence_mult
                    node.mastery = max(0.0, node.mastery - pen)
                    node.conceptual_error_count += 1
                    penalties[concept_id] = -pen
                    if concept_id not in profile.flagged_misconceptions:
                        profile.flagged_misconceptions.append(concept_id)
                elif option_type == "guess":
                    pen = delta * 0.1 * confidence_mult
                    node.mastery = max(0.0, node.mastery - pen)
                    node.guess_count += 1
                    penalties[concept_id] = -pen

        return option_type, is_correct, penalties, question


# ════════════════════════════════════════════════════════════════════════════
# Agent 3 — Graph Reasoning Agent
# ════════════════════════════════════════════════════════════════════════════

class GraphReasoningAgent:
    """Propagates conceptual weaknesses through prerequisite edges.

    Agentic behaviour:
    • On conceptual error: walks the DAG to propagate weakness to prerequisite nodes
    • On guess: softer propagation to immediate prerequisites
    • On procedural error: no propagation (localised mistake)
    • Maintains graph consistency and flags misconceptions
    """

    def __init__(self, db: dict):
        self.db = db

    def _get_or_create_node(self, profile: MasteryProfile, concept_id: str) -> ConceptNode:
        if concept_id not in profile.concept_nodes:
            meta = self.db.get("concepts", {}).get(concept_id, {})
            profile.concept_nodes[concept_id] = ConceptNode(
                concept_id=concept_id,
                name=meta.get("name", concept_id),
                prerequisites=meta.get("prerequisites", []),
                dependents=meta.get("dependents", []),
            )
        return profile.concept_nodes[concept_id]

    def propagate(
        self,
        profile: MasteryProfile,
        option_type: str,
        question: Question,
        selected_option: str,
        penalties: dict[str, float],
    ) -> dict[str, float]:
        """Propagate weakness through the DAG based on error type."""

        if option_type == "conceptual_error":
            # Strong propagation — walk prerequisites via diagnostic_rules flags
            diag = question.diagnostic_rules.get(selected_option)
            if diag:
                delta = DIFFICULTY_DELTA.get(question.difficulty, 0.10)
                for flag in diag.flags:
                    fn = self._get_or_create_node(profile, flag)
                    extra = delta * 0.5
                    fn.mastery = max(0.0, fn.mastery - extra)
                    fn.conceptual_error_count += 1
                    penalties[flag] = penalties.get(flag, 0) - extra
                    if flag not in profile.flagged_misconceptions:
                        profile.flagged_misconceptions.append(flag)

        elif option_type == "guess":
            # Soft propagation — nudge immediate prerequisites down slightly
            for concept_id in question.concept_tags:
                node = self._get_or_create_node(profile, concept_id)
                for prereq_id in node.prerequisites:
                    prereq = self._get_or_create_node(profile, prereq_id)
                    nudge = 0.01
                    prereq.mastery = max(0.0, prereq.mastery - nudge)
                    penalties[prereq_id] = penalties.get(prereq_id, 0) - nudge

        # procedural_error: no propagation (localised mistake)
        return penalties


# ════════════════════════════════════════════════════════════════════════════
# Agent 4 — Scheduler Agent
# ════════════════════════════════════════════════════════════════════════════

class SchedulerAgent:
    """Determines next concept to study and generates adaptive revision paths.

    Agentic behaviour:
    • Selects next question based on error-type ratios and mastery state
    • Triggers Recovery Mode after 3 consecutive wrong answers
    • Generates personalised learning path ranked by urgency
    • Blocks dependent concepts when prerequisites are weak
    """

    # Canonical concept path order + display metadata
    CONCEPT_META = [
        {"id": "K-08", "name": "Scalars vs Vectors",       "emoji": "📏"},
        {"id": "K-09", "name": "Vector Addition",          "emoji": "➕"},
        {"id": "K-10", "name": "Unit Vectors",             "emoji": "📍"},
        {"id": "K-11", "name": "Position Vector",          "emoji": "📌"},
        {"id": "K-12", "name": "Displacement",             "emoji": "↗️"},
        {"id": "K-02", "name": "Velocity & Acceleration",  "emoji": "⚡"},
        {"id": "K-13", "name": "Instantaneous Velocity",   "emoji": "⏱️"},
        {"id": "K-14", "name": "Average Acceleration",     "emoji": "📐"},
        {"id": "K-15", "name": "Instantaneous Acceleration","emoji": "🎯"},
        {"id": "K-16", "name": "Uniform Motion",           "emoji": "🚶"},
        {"id": "K-17", "name": "Uniformly Accelerated Motion","emoji":"🚀"},
        {"id": "K-01", "name": "SUVAT Equations",          "emoji": "📝"},
        {"id": "K-05", "name": "Motion Graphs",            "emoji": "📊"},
        {"id": "K-06", "name": "Relative Motion",          "emoji": "🚂"},
        {"id": "K-04", "name": "Free Fall",                "emoji": "🌍"},
        {"id": "K-03", "name": "H/V Independence",         "emoji": "↔️"},
        {"id": "K-18", "name": "Time of Flight",           "emoji": "⏰"},
        {"id": "K-19", "name": "Maximum Height",           "emoji": "⛰️"},
        {"id": "K-20", "name": "Horizontal Range",         "emoji": "📏"},
        {"id": "K-07", "name": "Projectile Motion",        "emoji": "🏹"},
    ]

    def __init__(self, db: dict):
        self.db = db

    def get_adaptive_next_question(self, profile: MasteryProfile, all_questions: list, current_q_id: str, in_recovery: bool) -> str | None:
        """Select the next question based on error-type ratios and mastery."""
        available = [q for q in all_questions if q["id"] != current_q_id]
        if not available:
            return None

        if in_recovery:
            easy = [q for q in available if q.get("difficulty") == "easy"]
            pool = easy if easy else available
            return random.choice(pool)["id"]

        # Target weakest concept, preferring concepts with high conceptual-error ratio
        nodes = profile.concept_nodes
        if nodes:
            # Score = low mastery + high conceptual-error ratio → prioritise review
            def urgency(node: ConceptNode) -> float:
                err_ratio = node.conceptual_error_count / max(1, node.attempts)
                return node.mastery - err_ratio * 0.3  # lower = more urgent

            weakest = min(nodes.values(), key=urgency)
            tagged = [q for q in available if weakest.concept_id in q.get("concept_tags", [])]
            if tagged:
                return random.choice(tagged)["id"]

        return random.choice(available)["id"]

    def recommend(self, profile: MasteryProfile) -> LearningPathResponse:
        """Generate a personalised, dependency-aware learning path."""
        nodes = profile.concept_nodes
        recs: list[ConceptRecommendation] = []

        for meta in self.CONCEPT_META:
            cid = meta["id"]
            node = nodes.get(cid)
            m   = node.mastery if node else 0.5
            ce  = node.conceptual_error_count if node else 0
            pe  = node.procedural_error_count if node else 0
            gc  = node.guess_count            if node else 0
            att = node.attempts               if node else 0

            prereqs = (node.prerequisites if node else
                       self.db.get("concepts", {}).get(cid, {}).get("prerequisites", []))
            unmet = [p for p in prereqs if (nodes.get(p) and nodes[p].mastery < 0.50)]

            # ── Classify ──
            if unmet:
                priority = 1; status = "blocked"
                pnames = [nodes[p].name if nodes.get(p) else p for p in unmet]
                reason = (f"You'll find this much easier after strengthening "
                          f"{', '.join(pnames[:2])} first — those concepts underpin this one.")
                approach = (f"Head back to {pnames[0]} and aim for 60%+ mastery — "
                            f"then this topic will click naturally.")
            elif ce >= 2:
                priority = 2; status = "needs_rework"
                reason = (f"You've hit {ce} conceptual gap{'s' if ce>1 else ''} here. "
                          f"This signals the underlying idea needs a fresh look, not just more practice.")
                approach = ("Re-read the concept definition, then try the easiest question on this topic "
                            "before moving to harder ones. Recovery Mode is your friend here.")
            elif m < 0.35 and att >= 3:
                priority = 3; status = "needs_rework"
                reason = (f"After {att} attempts, mastery is still at {round(m*100)}%. "
                          f"A different approach will help more than repetition.")
                approach = ("Try working through the explanation step-by-step before selecting an answer. "
                            "Look for the pattern in what's tripping you up.")
            elif pe >= 1:
                priority = 4; status = "polish"
                reason = (f"You understand the concept but have made {pe} procedural mistake"
                          f"{'s' if pe>1 else ''}. You're close — just refine the calculation steps.")
                approach = ("Slow down when solving: write each step explicitly. "
                            "The understanding is there; it's about method now.")
            elif att == 0:
                priority = 5; status = "not_started"
                reason = "You haven't explored this concept yet — it's a fresh opportunity."
                approach = "Start with the easiest question here and get a feel for the topic."
            elif 0.35 <= m < 0.65:
                priority = 6; status = "improving"
                reason = (f"You're at {round(m*100)}% — solid progress. "
                          f"A bit more practice will push you into mastery.")
                approach = ("Mix medium and hard questions to build confidence. "
                            "You're on the right track.")
            else:
                priority = 7; status = "maintain"
                reason = (f"Strong mastery at {round(m*100)}%! Keep this sharp "
                          f"with occasional practice.")
                approach = "Try the hard questions here to deepen your understanding further."

            recs.append(ConceptRecommendation(
                concept_id=cid, name=meta["name"], emoji=meta["emoji"],
                priority=priority, mastery=round(m, 3), status=status,
                reason=reason, approach=approach,
                error_breakdown={"conceptual": ce, "procedural": pe, "guess": gc},
            ))

        recs.sort(key=lambda r: (r.priority, r.mastery))

        urgent   = [r for r in recs if r.priority <= 3]
        mastered = [r for r in recs if r.status == "maintain"]

        if len(mastered) == len(recs):
            summary = "🌟 Incredible — you've mastered every Kinematics concept! Challenge yourself with the hardest questions."
        elif urgent:
            summary = (f"Your biggest opportunity right now is **{urgent[0].name}**. "
                       f"Strengthening it will unlock progress across related topics.")
        else:
            summary = ("You're progressing steadily across all concepts. "
                       "Keep focusing on whichever topic feels least comfortable.")

        top = recs[0].concept_id if recs else None
        return LearningPathResponse(
            student_id=profile.student_id,
            generated_at=datetime.now(timezone.utc).isoformat(),
            summary=summary,
            top_priority_concept=top,
            path=recs,
        )

    def compute_momentum(self, profile: MasteryProfile) -> MomentumResponse:
        """Calculate learning momentum (0–100) from recent activity."""
        nodes = profile.concept_nodes
        total_attempts = sum(n.attempts for n in nodes.values())
        total_correct = sum(max(0, n.attempts - n.conceptual_error_count - n.procedural_error_count - n.guess_count)
                           for n in nodes.values())

        # Momentum formula: weighted by recency and correctness
        if total_attempts == 0:
            momentum = 0
        else:
            accuracy = total_correct / total_attempts
            engagement = min(1.0, total_attempts / 30)  # normalised to 30 questions target
            momentum = round((accuracy * 60 + engagement * 40), 1)

        if momentum >= 70:
            label = "Strong"
        elif momentum >= 35:
            label = "Steady"
        else:
            label = "Building"

        return MomentumResponse(
            student_id=profile.student_id,
            momentum=momentum,
            label=label,
            recent_attempts=total_attempts,
            recent_correct=total_correct,
        )


# ════════════════════════════════════════════════════════════════════════════
# Orchestrator — Coordinates all agents
# ════════════════════════════════════════════════════════════════════════════

class CognitiveDiagnosticEngine:
    """Orchestrates the 4 agents on a shared knowledge graph (MasteryProfile).

    Flow:  StudentAnswer → AssessmentAgent → GraphReasoningAgent → SchedulerAgent → DiagnosticResult
    """

    def __init__(self, db: dict):
        self.db = db
        self.init_agent      = InitializationAgent(db)
        self.assess_agent    = AssessmentAgent(db)
        self.graph_agent     = GraphReasoningAgent(db)
        self.scheduler_agent = SchedulerAgent(db)

    def evaluate(self, answer: StudentAnswer, profile: MasteryProfile) -> DiagnosticResult:
        # Step 1: Assessment Agent — classify answer & update mastery
        option_type, is_correct, penalties, question = self.assess_agent.evaluate(answer, profile)

        # Step 2: Graph Reasoning Agent — propagate weakness through DAG
        penalties = self.graph_agent.propagate(
            profile, option_type, question, answer.selected_option, penalties
        )

        # Step 3: Build feedback
        if option_type == "correct":
            feedback = "Correct! You have a solid grasp of this concept."
        elif option_type in ("procedural_error", "conceptual_error"):
            diag = question.diagnostic_rules.get(answer.selected_option)
            feedback = diag.feedback if diag else f"Incorrect. Review the concepts: {', '.join(question.concept_tags)}."
        else:
            feedback = "That answer doesn't reflect a clear understanding — have a look at the concept again."

        q_data = next((q for q in self.db.get("questions", []) if q["id"] == answer.question_id), {})
        if explanation := q_data.get("explanation", ""):
            feedback = f"{feedback} — {explanation}"

        # Update consecutive_wrong
        if is_correct:
            profile.consecutive_wrong = 0
        else:
            profile.consecutive_wrong += 1

        # Step 4: Scheduler Agent — pick next question
        in_recovery = profile.consecutive_wrong >= 3
        next_q_id = self.scheduler_agent.get_adaptive_next_question(
            profile, self.db.get("questions", []), answer.question_id, in_recovery
        )

        return DiagnosticResult(
            is_correct=is_correct,
            feedback=feedback,
            option_type=option_type,
            updated_profile=profile,
            penalties_applied=penalties,
            consecutive_wrong=profile.consecutive_wrong,
            in_recovery=in_recovery,
            next_question_id=next_q_id,
        )

    def recommend(self, profile: MasteryProfile) -> LearningPathResponse:
        return self.scheduler_agent.recommend(profile)

    def momentum(self, profile: MasteryProfile) -> MomentumResponse:
        return self.scheduler_agent.compute_momentum(profile)

    def reflect(self, student_id: str, question_id: str, confusion_area: str, weights, profile: MasteryProfile) -> MasteryProfile:
        """Apply knowledge graph penalties using reflection weights."""
        q_data = next((q for q in self.db.get("questions", []) if q["id"] == question_id), None)
        if not q_data:
            return profile

        delta = DIFFICULTY_DELTA.get(q_data.get("difficulty", "medium"), 0.10)
        
        for concept_id in q_data.get("concept_tags", []):
            node = self.assess_agent._get_or_create_node(profile, concept_id)
            confidence = node.mastery / 0.8 if node.mastery > 0 else 0
            confidence_mult = 1 + 0.5 * confidence
            
            # Stronger reflection penalty for acknowledging confusion
            pen = delta * confidence_mult * (
                weights.conceptual_error * 1.0 +
                weights.procedural_error * 0.4 +
                weights.guess * 0.1
            )
            if pen > 0:
                node.mastery = max(0.0, node.mastery - pen)

                if weights.conceptual_error >= weights.procedural_error and weights.conceptual_error >= weights.guess:
                    node.conceptual_error_count += 1
                    if concept_id not in profile.flagged_misconceptions:
                        profile.flagged_misconceptions.append(concept_id)
                elif weights.procedural_error >= weights.conceptual_error and weights.procedural_error >= weights.guess:
                    node.procedural_error_count += 1
                elif weights.guess > 0:
                    node.guess_count += 1

        return profile
