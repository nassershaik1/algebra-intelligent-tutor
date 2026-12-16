"""
Pedagogical Engine for Algebra ITS

Implements the Tutoring Intelligence layer:
1. Adaptive Curriculum Planner:
   - Navigates the ontology prerequisite hierarchy (Transitive hasPrerequisite)
   - Identifies the Zone of Proximal Development (ZPD)
   - Triggers dynamic remediation when prerequisite gaps are detected
2. Intelligent Problem Recommender:
   - Matches problem difficulty and skill targeting to current learner mastery state
3. Cognitive Diagnostic & Misconception Engine:
   - Pinpoints specific algebraic misconceptions (M_OneSideOnly, M_SignError, M_PartialDivide, M_BracketNotExpanded)
   - Retrieves formal pedagogical feedback from the ontology (hasFeedback)
"""

import math
from typing import Optional, Tuple, Dict, Any, List
from .ontology_manager import OntologyManager, ProblemData, MisconceptionData
from .student_model import StudentModel


class PedagogicalEngine:
    def __init__(self, ontology_manager: OntologyManager, student_model: StudentModel):
        self.ontology = ontology_manager
        self.student = student_model
        # Ensure student model is aware of all skills in the ontology
        all_skill_ids = [s.skill_id for s in self.ontology.get_all_skills()]
        self.student.initialize_skills(all_skill_ids)

    def get_current_learning_frontier(self) -> List[str]:
        """
        Determines the student's Zone of Proximal Development (ZPD).
        Returns a list of skill IDs that are unlocked but not yet mastered.
        """
        frontier = []
        for skill in self.ontology.get_all_skills():
            if skill.skill_id not in self.student.mastered_skills:
                if self.student.is_skill_unlocked(skill.skill_id, self.ontology):
                    frontier.append(skill.skill_id)
        # If all mastered or none unlocked, fallback to all skills
        return frontier or [s.skill_id for s in self.ontology.get_all_skills()]

    def recommend_next_problem(self, preferred_skill_id: Optional[str] = None) -> Optional[ProblemData]:
        """
        Intelligently recommends the most appropriate practice problem.
        - If preferred_skill_id is passed and unlocked, selects within that skill.
        - Otherwise, focuses on the earliest unmastered skill in the prerequisite sequence.
        - Prioritizes problems the learner has not yet solved correctly.
        - If learner had consecutive errors, recommends an easier problem or remediation.
        """
        target_skill_id = preferred_skill_id

        # Validate preferred skill
        if target_skill_id:
            if not self.student.is_skill_unlocked(target_skill_id, self.ontology):
                # Cannot practice locked skill; fall back to frontier
                target_skill_id = None

        if not target_skill_id:
            frontier = self.get_current_learning_frontier()
            target_skill_id = frontier[0] if frontier else "Skill_OneStep"

        skill_problems = self.ontology.get_problems_by_skill(target_skill_id)
        if not skill_problems:
            all_probs = self.ontology.get_all_problems()
            return all_probs[0] if all_probs else None

        # Check recent attempts to avoid immediate repetition and prioritize unsolved
        solved_problem_ids = {
            a["problem_id"] for a in self.student.attempt_history if a.get("is_correct", False)
        }
        unsolved_problems = [p for p in skill_problems if p.problem_id not in solved_problem_ids]

        if unsolved_problems:
            # Sort by difficulty rank
            unsolved_problems.sort(key=lambda p: p.difficulty_rank)
            return unsolved_problems[0]

        # If all problems in this skill have been solved, pick the one attempted longest ago
        attempt_counts = {p.problem_id: 0 for p in skill_problems}
        for a in self.student.attempt_history:
            pid = a["problem_id"]
            if pid in attempt_counts:
                attempt_counts[pid] += 1

        skill_problems.sort(key=lambda p: (attempt_counts[p.problem_id], p.difficulty_rank))
        return skill_problems[0]

    def check_answer(
        self,
        problem: ProblemData,
        raw_student_input: str,
        hints_used: int = 0
    ) -> Dict[str, Any]:
        """
        Evaluates the student's answer, runs cognitive diagnostics, and updates the student model.
        """
        cleaned_input = raw_student_input.strip()

        # Handle formatting such as 'x = 5' or just '5'
        if "=" in cleaned_input:
            parts = cleaned_input.split("=")
            student_val_str = parts[-1].strip()
        else:
            student_val_str = cleaned_input

        # Parse numeric values
        is_correct = False
        parsed_student_num = None
        parsed_target_num = None

        try:
            # Parse target answer (can be integer or fraction e.g. '5' or '7')
            parsed_target_num = float(eval(problem.correct_answer, {"__builtins__": None}, {}))
            parsed_student_num = float(eval(student_val_str, {"__builtins__": None}, {}))
            is_correct = math.isclose(parsed_student_num, parsed_target_num, rel_tol=1e-3, abs_tol=1e-3)
        except Exception:
            # Non-numeric or parsing error
            is_correct = (student_val_str.lower() == problem.correct_answer.lower())

        diagnosed_misconception = None
        feedback_message = ""
        remediation_suggested = False
        remediation_skill_id = None

        if is_correct:
            feedback_message = f"Correct! Well done! You solved {problem.question_text} accurately."
        else:
            # Diagnose cognitive misconception
            diagnosed_misconception, diagnostic_explanation = self._diagnose_misconception(
                problem, parsed_student_num, student_val_str
            )

            if diagnosed_misconception:
                misc_data = self.ontology.get_misconception(diagnosed_misconception)
                ont_feedback = misc_data.feedback if misc_data else ""
                feedback_message = (
                    f"Not quite. {diagnostic_explanation}\n\n"
                    f"**Tutor Insight ({misc_data.label if misc_data else 'Misconception'}):**\n"
                    f"{ont_feedback}"
                )
            else:
                # General corrective advice based on required inverse operation
                op_name = problem.required_operation
                feedback_message = (
                    f"Incorrect. The answer '{raw_student_input}' is not right for {problem.question_text}.\n"
                    f"Hint: Consider applying the inverse of the operation to both sides of the equation."
                )

            # Check if remediation is warranted (2+ consecutive errors on this skill)
            current_stats = self.student.skill_stats.get(problem.tested_skill, {})
            consecutive_misses = (
                current_stats.get("attempts", 0) - current_stats.get("correct", 0)
            )
            prereqs = self.ontology.get_prerequisites(problem.tested_skill, transitive=False)
            if consecutive_misses >= 2 and prereqs:
                remediation_suggested = True
                remediation_skill_id = prereqs[0]

        # Record in student model
        attempt_record = self.student.record_attempt(
            problem_id=problem.problem_id,
            skill_id=problem.tested_skill,
            question_text=problem.question_text,
            student_answer=raw_student_input,
            is_correct=is_correct,
            hints_used=hints_used,
            diagnosed_misconception=diagnosed_misconception
        )

        return {
            "is_correct": is_correct,
            "feedback_message": feedback_message,
            "diagnosed_misconception": diagnosed_misconception,
            "newly_mastered": attempt_record.get("newly_mastered", False),
            "remediation_suggested": remediation_suggested,
            "remediation_skill_id": remediation_skill_id,
            "worked_solution": problem.worked_solution,
            "current_mastery_score": attempt_record.get("current_mastery_score", 0.0),
        }

    def _diagnose_misconception(
        self,
        problem: ProblemData,
        student_num: Optional[float],
        student_val_str: str
    ) -> Tuple[Optional[str], str]:
        """
        Infers specific cognitive errors by analyzing mathematical patterns.
        """
        pid = problem.problem_id

        if student_num is not None:
            # 1. P01: x + 5 = 12 (Correct = 7)
            if pid == "P01":
                if math.isclose(student_num, 17):  # 12 + 5 instead of 12 - 5
                    return (
                        "M_OneSideOnly",
                        "It looks like you added 5 to 12 instead of subtracting 5."
                    )

            # 2. P02: x - 3 = 10 (Correct = 13)
            elif pid == "P02":
                if math.isclose(student_num, 7):  # 10 - 3 instead of 10 + 3
                    return (
                        "M_OneSideOnly",
                        "It looks like you subtracted 3 from 10 instead of adding 3."
                    )

            # 3. P03: 4x = 20 (Correct = 5)
            elif pid == "P03":
                if math.isclose(student_num, 80):  # 20 * 4 instead of 20 / 4
                    return (
                        "M_OneSideOnly",
                        "It looks like you multiplied 20 by 4 instead of dividing by 4."
                    )

            # 4. P04: 2x + 3 = 11 (Correct = 4)
            elif pid == "P04":
                if math.isclose(student_num, 2.5):  # 11 / 2 - 3 (divided first without dividing constant)
                    return (
                        "M_PartialDivide",
                        "It looks like you divided 11 by 2 before subtracting the constant 3."
                    )
                elif math.isclose(student_num, 7):  # 11 - 3 - 1 or partial divide
                    return (
                        "M_PartialDivide",
                        "Remember to subtract 3 first (leaving 2x = 8), then divide both sides by 2."
                    )

            # 5. P05: 3x - 4 = 11 (Correct = 5)
            elif pid == "P05":
                if math.isclose(student_num, 7.67, abs_tol=0.1) or math.isclose(student_num, 2.33, abs_tol=0.1):
                    return (
                        "M_PartialDivide",
                        "It looks like you divided by 3 before properly eliminating the constant term -4."
                    )

            # 6. P06: x/2 + 1 = 6 (Correct = 10)
            elif pid == "P06":
                if math.isclose(student_num, 11) or math.isclose(student_num, 12):
                    return (
                        "M_OneSideOnly",
                        "Make sure you subtract 1 first (giving x/2 = 5), then multiply both sides by 2."
                    )

            # 7. P07: 2(x + 3) = 16 (Correct = 5)
            elif pid == "P07":
                if math.isclose(student_num, 6.5):  # 2x + 3 = 16 -> 2x = 13 -> x = 6.5
                    return (
                        "M_BracketNotExpanded",
                        "Notice that 2 must multiply BOTH terms inside the bracket: 2 * x and 2 * 3 = 6."
                    )

            # 8. P08: 3(x - 2) + 4 = 19 (Correct = 7)
            elif pid == "P08":
                if math.isclose(student_num, 5.67, abs_tol=0.1):  # 3x - 2 + 4 = 19 -> 3x = 17 -> 5.67
                    return (
                        "M_BracketNotExpanded",
                        "Remember that 3 multiplies -2 to give -6. Did you forget to multiply the 2 inside?"
                    )

            # 9. P09: 5x + 2 - 2x = 14 (Correct = 4)
            elif pid == "P09":
                if math.isclose(student_num, 4.67, abs_tol=0.1):
                    return (
                        "M_PartialDivide",
                        "First collect like terms: 5x - 2x = 3x. Then subtract 2 before dividing."
                    )

            # 10. P10: 5x = 2x + 9 (Correct = 3)
            elif pid == "P10":
                if math.isclose(student_num, 1.28, abs_tol=0.1) or math.isclose(student_num, 7):
                    return (
                        "M_SignError",
                        "When moving 2x to the left side, you must subtract it: 5x - 2x = 3x, not add."
                    )

            # 11. P11: 4x + 1 = 2x + 9 (Correct = 4)
            elif pid == "P11":
                if math.isclose(student_num, 1.33, abs_tol=0.1) or math.isclose(student_num, 5):
                    return (
                        "M_SignError",
                        "Keep track of your signs when gathering variable terms on one side and numbers on the other."
                    )

            # 12. P12: 6x - 5 = 3x + 7 (Correct = 4)
            elif pid == "P12":
                if math.isclose(student_num, 0.67, abs_tol=0.1) or math.isclose(student_num, -4):
                    return (
                        "M_SignError",
                        "Check your signs: subtracting 3x gives 3x on the left, and adding 5 to 7 gives 12."
                    )

        # Fallback to the problem's predefined ontology misconception if linked
        if problem.linked_misconception:
            return (
                problem.linked_misconception,
                "Your steps suggest an error commonly seen with this type of problem."
            )

        return (None, "")
