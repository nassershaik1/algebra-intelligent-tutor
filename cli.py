"""
Command-Line Interface (CLI) for Algebra Intelligent Tutoring System

Interactive terminal interface demonstrating:
- Adaptive problem recommendation
- Real-time misconception diagnostics
- Progressive hint scaffolding
- Worked solutions
- Learner mastery tracking
"""

import sys
import os
from its_core.ontology_manager import OntologyManager
from its_core.student_model import StudentModel
from its_core.pedagogical_engine import PedagogicalEngine
from its_core.ai_tutor import AITutor


def print_banner():
    print("=" * 70)
    print("       ALGEBRA INTELLIGENT TUTORING SYSTEM (ITS) - CLI MODE")
    print("             Ontology-Driven Adaptive Algebra Tutor")
    print("=" * 70)


def main():
    print_banner()

    # Load Ontology
    print("\n[+] Loading OWL Ontology (algebra_its.owl)...")
    try:
        ontology = OntologyManager()
        print(f"[✓] Loaded {len(ontology.skills)} skills, {len(ontology.problems)} problems, and {len(ontology.misconceptions)} misconceptions.")
    except Exception as e:
        print(f"[!] Error loading ontology: {e}")
        sys.exit(1)

    student = StudentModel(learner_id="CLI_Learner", name="Student")
    student.load_profile()
    pedagogy = PedagogicalEngine(ontology, student)
    ai_tutor = AITutor(ontology)

    print("\nCommands available during practice:")
    print("  'hint'       : Request progressive hint")
    print("  'solution'   : Show step-by-step worked solution")
    print("  'pathway'    : View current learning pathway status")
    print("  'stats'      : View student progress dashboard")
    print("  'ask <text>' : Ask the AI Tutor a question")
    print("  'next'       : Skip to next problem")
    print("  'quit'       : Save and exit")

    while True:
        prob = pedagogy.recommend_next_problem()
        if not prob:
            print("\n[✓] All available problems completed! Congratulations!")
            break

        hints_used = 0
        print("\n" + "-" * 70)
        print(f"Problem {prob.problem_id} [{prob.difficulty_level.upper()}, Rank {prob.difficulty_rank}] | Skill: {prob.tested_skill}")
        print(f"  >>> {prob.question_text} <<<")
        print("-" * 70)

        while True:
            user_input = input(f"Enter answer for {prob.variable_name} (or command): ").strip()
            if not user_input:
                continue

            cmd_lower = user_input.lower()

            if cmd_lower in ["quit", "exit", "q"]:
                student.save_profile()
                print("\n[✓] Student progress saved to learner_profile.json. Goodbye!")
                return

            elif cmd_lower == "next":
                print("Skipping to next problem...")
                break

            elif cmd_lower == "hint":
                if prob.hints and hints_used < len(prob.hints):
                    print(f"\n💡 Hint {hints_used + 1}/{len(prob.hints)}: {prob.hints[hints_used]}")
                    hints_used += 1
                else:
                    print("\n💡 No more hints available. Enter your best answer or type 'solution'.")
                continue

            elif cmd_lower == "solution":
                print(f"\n📖 Worked Solution:\n{prob.worked_solution}\n")
                continue

            elif cmd_lower == "pathway":
                print("\n--- Current Learning Pathway Status ---")
                for s in ontology.get_all_skills():
                    status = student.get_skill_status(s.skill_id, ontology)
                    stats = student.skill_stats.get(s.skill_id, {})
                    print(f" • {s.label} [{status}] - Mastery: {int(stats.get('mastery_score', 0) * 100)}%")
                print("---------------------------------------")
                continue

            elif cmd_lower == "stats":
                summary = student.get_summary()
                print("\n--- Student Progress Summary ---")
                print(f" Total Attempts : {summary['total_attempts']}")
                print(f" Accuracy       : {summary['accuracy_percent']}%")
                print(f" Mastered Skills: {summary['mastered_skills_count']} / {len(ontology.skills)}")
                print(f" Mastered List  : {summary['mastered_skills']}")
                print("--------------------------------")
                continue

            elif cmd_lower.startswith("ask "):
                query = user_input[4:].strip()
                resp = ai_tutor.answer_query(query, current_problem=prob)
                print(f"\n🤖 AI Tutor:\n{resp}\n")
                continue

            # Evaluate Answer
            res = pedagogy.check_answer(prob, user_input, hints_used=hints_used)
            if res["is_correct"]:
                print(f"\n✅ {res['feedback_message']}")
                if res.get("newly_mastered"):
                    print(f"🎉 Fantastic milestone! You have officially mastered '{prob.tested_skill}'!")
                student.save_profile()
                break
            else:
                print(f"\n❌ {res['feedback_message']}\n")
                if res.get("remediation_suggested"):
                    print(f"💡 Recommendation: Review prerequisite skill: '{res['remediation_skill_id']}'")


if __name__ == "__main__":
    main()
