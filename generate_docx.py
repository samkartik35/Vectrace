from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re

def set_style(paragraph, font_name='Times New Roman', font_size=12, bold=False, italic=False, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=Pt(12)):
    for run in paragraph.runs:
        run.font.name = font_name
        # run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
        run.font.size = Pt(font_size)
        run.bold = bold
        run.italic = italic
    paragraph.alignment = alignment
    paragraph.paragraph_format.space_after = space_after
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0

doc = Document()

# Set Margins to 1 inch
sections = doc.sections
for section in sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

# Title
p_title = doc.add_paragraph('Cognitive Diagnostic Physics Agent for Kinematics and Projectile Motion')
p_title.add_run()
set_style(p_title, font_size=16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER)

# Extended Abstract Heading
p_ea_head = doc.add_paragraph('EXTENDED ABSTRACT')
p_ea_head.add_run()
set_style(p_ea_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER)

# Abstract Body
abstract_text = (
    "This extended abstract proposes a domain-restricted Cognitive Diagnostic System tailored "
    "specifically for physics education, focusing on kinematics and projectile motion. We aim to address "
    "theoretical and empirical gaps in existing Intelligent Tutoring Systems (ITS) by moving beyond binary "
    "correctness to evaluate underlying cognitive and procedural misconceptions. A literature review highlights the "
    "limitations of generalized Large Language Models in pinpointing specific conceptual errors. Our methodology "
    "integrates rule-based Mastery Updates with Confidence-Weighted signaling, relying on a localized 20-node "
    "knowledge graph. The expected contribution to educational practice is a highly reliable, explainable tutoring "
    "agent that enhances diagnostic accuracy and metacognitive awareness without the resource overhead "
    "of massive AI architecture. In this document, we outline the theoretical foundation, technical development approach, "
    "proposed validation methodology, and specific value propositions of our proposed framework for multimodal cognitive insights."
)
p_ab = doc.add_paragraph(abstract_text)
set_style(p_ab, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)

# 1. Introduction
p_intro_head = doc.add_paragraph('1. Introduction')
p_intro_head.add_run()
set_style(p_intro_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

intro_text = (
    "The modern education landscape is rapidly evolving with artificial intelligence, but a critical empirical and theoretical gap remains: "
    "current AI tutoring systems primarily evaluate students on correctness rather than understanding their underlying cognitive processes. "
    "When a student answers a multi-step physics problem incorrectly, existing generalized models often fail to pinpoint the exact semantic "
    "misconception that occurred. This results in generic, repetitive, and often unhelpful feedback loops that frustrate learners rather than "
    "guiding them. Our proposed solution is a Cognitive Diagnostic System (CDS) aimed specifically at the physics domains of kinematics and "
    "projectile motion. The significance of this work lies in moving educational AI beyond simple grading towards true diagnostic pedagogy. \n\n"
    "By employing localized cognitive diagnostic models (CDMs), we can categorize errors into specific 'misconceptions' mapped onto an expert-curated "
    "knowledge framework. To bridge the theoretical gap regarding student metacognition, our system implements a multimodal approach that synthesizes "
    "the student's textual reasoning, mathematical steps, and most importantly, self-reported confidence ratings. Recent physiological and cognitive "
    "studies emphasize that incorporating student confidence significantly improves the accuracy of skill mastery estimation, allowing systems to "
    "distinguish between lucky guesses, careless calculation errors, and deeply held conceptual misunderstandings. \n\n"
    "The scope of this study is intentionally narrowed to 20 core concepts within kinematics and projectile motion, tested across 30 diagnostic "
    "items. This limitation ensures a highly explainable and deterministic rule-based engine, avoiding the hallucination risks associated with "
    "broad scope generative models. Both theoretical and practical contributions are expected, providing educators with actionable cognitive "
    "profiles rather than generalized grades."
)

for para in intro_text.split("\n\n"):
    p = doc.add_paragraph(para)
    set_style(p, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)

# 2. Main Body Text
p_body_head = doc.add_paragraph('2. Main Body Text')
p_body_head.add_run()
set_style(p_body_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

# 2.1 Literature Review
p_lit_head = doc.add_paragraph('2.1 Literature Review')
p_lit_head.add_run()
set_style(p_lit_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

lit_text = (
    "Intelligent Tutoring Systems (ITS) have constituted a foundational objective in educational technology for over three decades. Early systems "
    "such as AutoTutor (Graesser et al., 1999) established the groundwork for dialogue-based conversational agents capable of scaffolding student "
    "learning through Socratic questioning. However, these foundational systems struggled with domain adaptability and high authoring costs. "
    "More recently, educational data mining has leveraged Cognitive Diagnostic Models (CDMs)—such as the Deterministic Input, Noisy 'And' gate "
    "(DINA) model (de la Torre, 2011)—for granular, fine-grained skill assessment. While CDMs conceptually map overt item responses to latent "
    "knowledge components, embedding them within real-time, interactive dialog agents remains a pressing challenge. \n\n"
    "The principal gap identified in the contemporary literature is the absence of domain-constrained, rule-based diagnostic agents that seamlessly "
    "fuse explicit confidence-weighting straight into the computational student model. Though Large Language Models (LLMs) have demonstrated remarkable "
    "natural language processing, they frequently operate as opaque neural networks lacking trace-able pedagogical reasoning for specific incorrect "
    "inferences. Consequently, our work builds off existing ITS frameworks but pivots by deliberately restricting the operational scope. By modeling "
    "a tight, manageable network of physical concepts, we aim to deliver the deep, robust, and mathematically sound diagnostic capability that "
    "general-purpose generative models cannot reliably furnish."
)
for para in lit_text.split("\n\n"):
    p = doc.add_paragraph(para)
    set_style(p, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)


# 2.2 Proposed Solution & Value Proposition
p_sol_head = doc.add_paragraph('2.2 Proposed Solution & Value Proposition')
p_sol_head.add_run()
set_style(p_sol_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

sol_text = (
    "We propose a specialized multimodal AI tutor restricted functionally to introductory Newtonian kinematics. It is anchored by a formal ~20-concept "
    "knowledge graph that defines relationships between interrelated nodes (e.g., distinguishing one-dimensional acceleration from horizontal/vertical "
    "independence). The solution operates alongside a database of ~30 highly calibrated questions designed specifically to bait common misconceptions. \n\n"
    "The primary novelty and value proposition resides in the system's integration of Confidence-Weighted Mastery Updates with structured Cognitive "
    "Diagnostic Signals. Before an answer is procedurally scored, the student must self-report their confidence on a 5-point Likert scale ranging "
    "from 'Complete Guessing' to '100% Certain'. This metric acts as a crucial computational multiplier. For instance, if a student harbors a severe, "
    "deeply ingrained physics misconception, they typically answer incorrectly with maximized confidence. In such scenarios, our architecture triggers a "
    "distinct heuristic penalty mapped squarely to the flawed concept, generating an alert far more significant than a standard incorrect mark. \n\n"
    "This deterministic, heuristic penalization guarantees that educators receive highly reliable tutoring software. The resulting diagnostic dashboard "
    "acts as an explainable 'x-ray' into the student's cognitive framework, exposing exactly which nodes require urgent intervention."
)
for para in sol_text.split("\n\n"):
    p = doc.add_paragraph(para)
    set_style(p, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)


# 2.3 Methodology
p_meth_head = doc.add_paragraph('2.3 Methodology')
p_meth_head.add_run()
set_style(p_meth_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

meth_text = (
    "To build and evaluate the prototype systematically, our methodology comprises a structured, multi-tiered validation approach designed to test both "
    "the mathematical efficacy of the student state manager and the pedagogical utility of the user interface. \n\n"
    "Phase 1 involves Unit Validation, focusing on algorithmic verification. We construct simulated student profiles (e.g., 'The Random Guesser' or "
    "'The Overconfident Misconceiver') and script automated testing arrays against the inference engine. This ensures the numerical mastery updates "
    "and confidence penalization behave as mathematically intended without edge-case boundary failures. \n\n"
    "Phase 2 consists of User Testing (Beta Validation) in empirical environments. A specialized cohort of 50 high-school or freshman-level physics "
    "students will actively engage with the multimodal interface. During this period, the system's autonomous 'cognitive profile' generation will be "
    "blindly cross-validated against independent manual assessments conducted by expert human instructors. \n\n"
    "Finally, Phase 3 implements Feedback Mechanisms through continuous telemetry logging. By recording every interaction triad—the initial prompt "
    "stimulus, the cognitive confidence state, and the resultant behavioral output—we can iteratively optimize our diagnostic matrices, adjusting "
    "penalty weighting to better match human baseline evaluations."
)
for para in meth_text.split("\n\n"):
    p = doc.add_paragraph(para)
    set_style(p, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)


# 2.4 Expected Results and Discussion
p_res_head = doc.add_paragraph('2.4 Expected Results and Discussion')
p_res_head.add_run()
set_style(p_res_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

res_text = (
    "We hypothesize that implementing confidence-weighted mastery mechanics will generate substantially more accurate semantic student modeling profiles "
    "compared to legacy baseline scoring frameworks. By explicitly isolating conceptual faults (e.g., erroneously conflating horizontal velocity with "
    "gravitational acceleration) rather than penalizing broad mathematical execution, we expect teachers utilizing our CTO-focused dashboards to record "
    "drastic reductions in individualized intervention time. \n\n"
    "Crucially, we also predict a secondary psychosocial result: the recurring multimodal prompt requiring students to actively calibrate their internal "
    "certainty will foster enhanced sustained metacognitive awareness. Early indicators suggest that forcing students to evaluate their own belief states "
    "prior to submission inherently lowers the rate of rapid, impulsive guessing. Future iterations of this architecture aim to scale the constrained "
    "20-node graph across broader STEM domains."
)

for para in res_text.split("\n\n"):
    p = doc.add_paragraph(para)
    set_style(p, font_size=12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)


# Keywords
doc.add_paragraph('')
p_kw = doc.add_paragraph('Keywords: ')
p_kw.add_run('Cognitive Diagnostic Models, Intelligent Tutoring Systems, Physics Education, Confidence-Weighted Scoring, Multimodal AI, Student Modeling')
set_style(p_kw, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)
p_kw.runs[1].bold = False

# 3. References
doc.add_paragraph('')
p_ref_head = doc.add_paragraph('3. References')
p_ref_head.add_run()
set_style(p_ref_head, font_size=12, bold=True, alignment=WD_ALIGN_PARAGRAPH.LEFT)

ref_text = (
    "Graesser, A. C., Wiemer-Hastings, K., Wiemer-Hastings, P., Kreuz, R., & Tutoring Research Group. (1999). AutoTutor: A simulation of a human tutor. Journal of Cognitive Systems Research, 1(1), 35-51.\n"
    "de la Torre, J. (2011). The generalized DINA model framework. Psychometrika, 76(2), 179-199.\n"
    "Pelánek, R. (2015). Applications of the Elo rating system in educational data mining. Computers & Education, 98, 169-179.\n"
    "Dweck, C. S. (1986). Motivational processes affecting learning. American psychologist, 41(10), 1040."
)
for para in ref_text.split("\n"):
    p = doc.add_paragraph(para)
    set_style(p, font_size=12, alignment=WD_ALIGN_PARAGRAPH.LEFT)

doc.save(r'c:\Users\samka\OneDrive\Desktop\DAIDP\Extended_Abstract.docx')
print("Document generated successfully.")
