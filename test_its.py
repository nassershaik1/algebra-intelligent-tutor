"""
Automated Test Suite for Algebra Intelligent Tutoring System

Executes comprehensive verification across all ITS subsystems:
1. Ontology loading, DL axioms, and transitive prerequisite reasoning
2. Defined classes and reasoner inferences
3. Student cognitive modeling, unlock conditions, and mastery updates
4. Pedagogical recommendation and adaptive sequencing
5. Cognitive diagnostic engine and misconception pattern matching
6. Grounded Explainable AI responses
"""

import unittest
import os
import sys

# Add project root to sys.path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from its_core.ontology_manager import OntologyManager
from its_core.student_model import StudentModel
from its_core.pedagogical_engine import PedagogicalEngine
from its_core.ai_tutor import AITutor


class TestOntologyAndReasoner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = OntologyManager()

    def test_ontology_metadata_and_counts(self):
        self.assertGreaterEqual(len(self.ontology.skills), 4)
        self.assertEqual(len(self.ontology.problems), 12)
        self.assertGreaterEqual(len(self.ontology.misconceptions), 4)
        self.assertIn("Easy", self.ontology.difficulty_levels)
        self.assertIn("Medium", self.ontology.difficulty_levels)
        self.assertIn("Hard", self.ontology.difficulty_levels)

    def test_transitive_prerequisite_closure(self):
        """
        Tests Description Logic transitive reasoning over hasPrerequisite:
        Skill_BothSides -> Skill_MultiStep -> Skill_TwoStep -> Skill_OneStep
        """
        both_sides = self.ontology.get_skill("Skill_BothSides")
        self.assertIsNotNone(both_sides)
        self.assertIn("Skill_MultiStep", both_sides.all_prerequisites)
        self.assertIn("Skill_TwoStep", both_sides.all_prerequisites)
        self.assertIn("Skill_OneStep", both_sides.all_prerequisites)

        one_step = self.ontology.get_skill("Skill_OneStep")
        self.assertEqual(len(one_step.all_prerequisites), 0)

    def test_defined_class_foundation_skill(self):
        """
        Tests defined class: FoundationSkill equivalent to (Skill and hasDirectPrerequisite max 0)
        """
        foundation = [s.skill_id for s in self.ontology.get_foundation_skills()]
        self.assertIn("Skill_OneStep", foundation)
        self.assertNotIn("Skill_TwoStep", foundation)
        self.assertNotIn("Skill_BothSides", foundation)

    def test_defined_class_easy_and_advanced_problems(self):
        """
        Tests defined classes: EasyProblem and AdvancedProblem
        """
        self.assertIn("P01", self.ontology.easy_problems)
        self.assertIn("P02", self.ontology.easy_problems)
        self.assertIn("P03", self.ontology.easy_problems)

        self.assertIn("P07", self.ontology.advanced_problems)
        self.assertIn("P10", self.ontology.advanced_problems)


class TestStudentModel(unittest.TestCase):
    def setUp(self):
        self.ontology = OntologyManager()
        self.student = StudentModel("test_user", "Test Student")
        self.student.initialize_skills([s.skill_id for s in self.ontology.get_all_skills()])

    def test_initial_skill_unlock_states(self):
        """Skill_OneStep must be unlocked; higher skills must be locked initially."""
        self.assertTrue(self.student.is_skill_unlocked("Skill_OneStep", self.ontology))
        self.assertFalse(self.student.is_skill_unlocked("Skill_TwoStep", self.ontology))
        self.assertFalse(self.student.is_skill_unlocked("Skill_BothSides", self.ontology))

    def test_mastery_progression_and_unlocking(self):
        """Mastering Skill_OneStep should unlock Skill_TwoStep."""
        p01 = self.ontology.get_problem("P01")
        # Solve twice correctly to achieve mastery
        self.student.record_attempt(p01.problem_id, p01.tested_skill, p01.question_text, "7", True, 0)
        self.student.record_attempt(p01.problem_id, p01.tested_skill, p01.question_text, "7", True, 0)

        self.assertIn("Skill_OneStep", self.student.mastered_skills)
        self.assertTrue(self.student.is_skill_unlocked("Skill_TwoStep", self.ontology))
        self.assertFalse(self.student.is_skill_unlocked("Skill_BothSides", self.ontology))


class TestPedagogicalEngine(unittest.TestCase):
    def setUp(self):
        self.ontology = OntologyManager()
        self.student = StudentModel("pedagogy_test", "Pedagogy Learner")
        self.pedagogy = PedagogicalEngine(self.ontology, self.student)

    def test_adaptive_recommendation_starts_at_foundation(self):
        rec_problem = self.pedagogy.recommend_next_problem()
        self.assertIsNotNone(rec_problem)
        self.assertEqual(rec_problem.tested_skill, "Skill_OneStep")
        self.assertEqual(rec_problem.difficulty_level.lower(), "easy")

    def test_misconception_diagnosis_one_side_only(self):
        p01 = self.ontology.get_problem("P01")  # x + 5 = 12
        # Student enters 17 (12 + 5 instead of 12 - 5)
        res = self.pedagogy.check_answer(p01, "17")
        self.assertFalse(res["is_correct"])
        self.assertEqual(res["diagnosed_misconception"], "M_OneSideOnly")
        self.assertIn("Operation applied to one side only", res["feedback_message"])

    def test_misconception_diagnosis_partial_divide(self):
        p04 = self.ontology.get_problem("P04")  # 2x + 3 = 11
        # Student divides first: 11 / 2 = 5.5 - 3 = 2.5
        res = self.pedagogy.check_answer(p04, "2.5")
        self.assertFalse(res["is_correct"])
        self.assertEqual(res["diagnosed_misconception"], "M_PartialDivide")
        self.assertIn("divided", res["feedback_message"].lower())

    def test_misconception_diagnosis_bracket_not_expanded(self):
        p07 = self.ontology.get_problem("P07")  # 2(x + 3) = 16
        # Student fails to multiply 3 by 2: 2x + 3 = 16 -> 2x = 13 -> 6.5
        res = self.pedagogy.check_answer(p07, "6.5")
        self.assertFalse(res["is_correct"])
        self.assertEqual(res["diagnosed_misconception"], "M_BracketNotExpanded")

    def test_misconception_diagnosis_sign_error(self):
        p10 = self.ontology.get_problem("P10")  # 5x = 2x + 9
        # Student adds 2x: 7x = 9 -> 1.28
        res = self.pedagogy.check_answer(p10, "1.28")
        self.assertFalse(res["is_correct"])
        self.assertEqual(res["diagnosed_misconception"], "M_SignError")

    def test_correct_solution_scoring(self):
        p01 = self.ontology.get_problem("P01")
        res = self.pedagogy.check_answer(p01, "7")
        self.assertTrue(res["is_correct"])
        self.assertGreater(res["current_mastery_score"], 0.0)


class TestAITutor(unittest.TestCase):
    def setUp(self):
        self.ontology = OntologyManager()
        self.ai_tutor = AITutor(self.ontology)

    def test_concept_explanation_grounding(self):
        resp = self.ai_tutor.get_concept_explanation("one-step equations")
        self.assertIn("Solve one-step linear equations", resp)
        self.assertIn("inverse", resp.lower())

    def test_conversational_query_handling(self):
        resp = self.ai_tutor.answer_query("What is an inverse operation?")
        self.assertIn("undo", resp.lower())
        self.assertIn("Addition", resp)
        self.assertIn("Subtraction", resp)


if __name__ == "__main__":
    unittest.main()
