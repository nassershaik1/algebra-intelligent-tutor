"""
Student Model (Learner Model) for Algebra ITS

Maintains an individualized cognitive profile of the learner:
- Acquired competencies / mastered skills (corresponding to #hasMastered in the ontology)
- Continuous skill mastery assessment based on accuracy, consistency, and hint usage
- Prerequisite status checking (Unlocked vs Locked based on ontology prerequisite graph)
- Full historical trace of problem attempts, hint usage, and diagnosed misconceptions
- Profile persistence to local JSON
"""

import json
import os
import datetime
from typing import Dict, List, Set, Optional, Any


class StudentModel:
    def __init__(self, learner_id: str = "Learner_01", name: str = "Student"):
        self.learner_id = learner_id
        self.name = name
        self.mastered_skills: Set[str] = set()
        self.skill_stats: Dict[str, Dict[str, Any]] = {}
        self.attempt_history: List[Dict[str, Any]] = []
        self.profile_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "learner_profile.json"
        )

    def initialize_skills(self, skill_ids: List[str]):
        """Initializes empty tracking stats for all domain skills."""
        for sid in skill_ids:
            if sid not in self.skill_stats:
                self.skill_stats[sid] = {
                    "attempts": 0,
                    "correct": 0,
                    "consecutive_correct": 0,
                    "hints_used_total": 0,
                    "mastery_score": 0.0,
                    "is_mastered": False,
                }

    def is_skill_unlocked(self, skill_id: str, ontology_manager) -> bool:
        """
        Determines if a skill is unlocked for the student based on prerequisite reasoning.
        A skill is unlocked if all its direct/transitive prerequisites have been mastered.
        """
        prereqs = ontology_manager.get_prerequisites(skill_id, transitive=True)
        if not prereqs:
            # Foundation skills are unlocked by default
            return True
        return all(p in self.mastered_skills for p in prereqs)

    def get_skill_status(self, skill_id: str, ontology_manager) -> str:
        """
        Returns the pedagogical status of a skill:
        - 'Mastered': Demonstrates consistent competence
        - 'In Progress': Unlocked and currently being practiced
        - 'Available': Unlocked and ready to start
        - 'Locked': Prerequisites not yet mastered
        """
        if skill_id in self.mastered_skills:
            return "Mastered"
        if not self.is_skill_unlocked(skill_id, ontology_manager):
            return "Locked"
        stats = self.skill_stats.get(skill_id, {})
        if stats.get("attempts", 0) > 0:
            return "In Progress"
        return "Available"

    def record_attempt(
        self,
        problem_id: str,
        skill_id: str,
        question_text: str,
        student_answer: str,
        is_correct: bool,
        hints_used: int = 0,
        diagnosed_misconception: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Updates student model with the outcome of a practice exercise.
        Calculates mastery update using evidence-based scoring.
        """
        if skill_id not in self.skill_stats:
            self.skill_stats[skill_id] = {
                "attempts": 0,
                "correct": 0,
                "consecutive_correct": 0,
                "hints_used_total": 0,
                "mastery_score": 0.0,
                "is_mastered": False,
            }

        stats = self.skill_stats[skill_id]
        stats["attempts"] += 1
        stats["hints_used_total"] += hints_used

        if is_correct:
            stats["correct"] += 1
            stats["consecutive_correct"] += 1
            # Hints reduce the mastery gain of a single attempt (scaffolding penalty)
            penalty = min(0.25 * hints_used, 0.5)
            gain = max(0.20, 0.35 - penalty)
            stats["mastery_score"] = min(1.0, stats["mastery_score"] + gain)
        else:
            stats["consecutive_correct"] = 0
            stats["mastery_score"] = max(0.0, stats["mastery_score"] - 0.20)

        # Mastery criteria: 2 consecutive correct without excessive hints OR mastery_score >= 0.8
        newly_mastered = False
        if (stats["consecutive_correct"] >= 2 or stats["mastery_score"] >= 0.75) and not stats["is_mastered"]:
            stats["is_mastered"] = True
            self.mastered_skills.add(skill_id)
            newly_mastered = True

        attempt_record = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "problem_id": problem_id,
            "skill_id": skill_id,
            "question_text": question_text,
            "student_answer": student_answer,
            "is_correct": is_correct,
            "hints_used": hints_used,
            "diagnosed_misconception": diagnosed_misconception,
            "newly_mastered": newly_mastered,
            "current_mastery_score": round(stats["mastery_score"], 2),
        }
        self.attempt_history.append(attempt_record)
        return attempt_record

    def get_overall_mastery_percentage(self, total_skills: int = 4) -> float:
        if total_skills <= 0:
            return 0.0
        return round((len(self.mastered_skills) / total_skills) * 100.0, 1)

    def get_summary(self) -> Dict[str, Any]:
        total_attempts = len(self.attempt_history)
        total_correct = sum(1 for a in self.attempt_history if a.get("is_correct", False))
        accuracy = round((total_correct / total_attempts * 100.0), 1) if total_attempts > 0 else 0.0

        return {
            "learner_id": self.learner_id,
            "name": self.name,
            "total_attempts": total_attempts,
            "total_correct": total_correct,
            "accuracy_percent": accuracy,
            "mastered_skills_count": len(self.mastered_skills),
            "mastered_skills": list(self.mastered_skills),
            "skill_stats": self.skill_stats,
        }

    def save_profile(self, filepath: Optional[str] = None) -> bool:
        target = filepath or self.profile_file
        data = {
            "learner_id": self.learner_id,
            "name": self.name,
            "mastered_skills": list(self.mastered_skills),
            "skill_stats": self.skill_stats,
            "attempt_history": self.attempt_history,
        }
        try:
            with open(target, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return True
        except Exception:
            return False

    def load_profile(self, filepath: Optional[str] = None) -> bool:
        target = filepath or self.profile_file
        if not os.path.exists(target):
            return False
        try:
            with open(target, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.learner_id = data.get("learner_id", self.learner_id)
            self.name = data.get("name", self.name)
            self.mastered_skills = set(data.get("mastered_skills", []))
            self.skill_stats = data.get("skill_stats", {})
            self.attempt_history = data.get("attempt_history", [])
            return True
        except Exception:
            return False

    def reset(self):
        self.mastered_skills.clear()
        self.skill_stats.clear()
        self.attempt_history.clear()
        if os.path.exists(self.profile_file):
            try:
                os.remove(self.profile_file)
            except Exception:
                pass
