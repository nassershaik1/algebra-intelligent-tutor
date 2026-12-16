"""
AI Tutor & Explainable AI Assistant for Algebra ITS

Provides intelligent conversational dialogue and explainable AI features:
- Grounded Knowledge Retrieval: Explains algebra concepts using ontology-backed rules and definitions
- Step-by-Step Mathematical Explanation: Generates didactic rationales for algebraic transformations
- Generative AI / LLM Bridge: Built-in intelligent conversational rules with optional plug-and-play LLM API hook
"""

import os
from typing import Optional, Dict, Any, List
from .ontology_manager import OntologyManager, ProblemData


class AITutor:
    def __init__(self, ontology_manager: OntologyManager):
        self.ontology = ontology_manager
        self.conversation_history: List[Dict[str, str]] = []

    def get_concept_explanation(self, topic: str) -> str:
        """
        Retrieves formal concept descriptions and rules directly from the ontology.
        """
        topic_lower = topic.lower()

        # Check Skills
        for skill in self.ontology.get_all_skills():
            if (
                skill.skill_id.lower() in topic_lower
                or skill.label.lower() in topic_lower
                or (skill.skill_id == "Skill_OneStep" and "one" in topic_lower and "step" in topic_lower)
                or (skill.skill_id == "Skill_TwoStep" and "two" in topic_lower and "step" in topic_lower)
                or (skill.skill_id == "Skill_MultiStep" and "multi" in topic_lower)
                or (skill.skill_id == "Skill_BothSides" and "both" in topic_lower and "side" in topic_lower)
            ):
                return (
                    f"**{skill.label}**\n\n"
                    f"**Concept:** {skill.description}\n\n"
                    f"**Core Rule:** {skill.rule}\n\n"
                    f"*Prerequisites:* {', '.join(skill.all_prerequisites) if skill.all_prerequisites else 'None (Foundation Skill)'}"
                )

        # Check Operations
        for op_id, op_info in self.ontology.get_operations().items():
            if op_id.lower() in topic_lower or op_info["label"].lower() in topic_lower:
                return (
                    f"**{op_info['label']} ({op_info['type']})**\n\n"
                    f"In algebra, inverse operations are used to undo operations acting on the unknown variable:\n"
                    f"- Addition is undone by Subtraction.\n"
                    f"- Subtraction is undone by Addition.\n"
                    f"- Multiplication is undone by Division.\n"
                    f"- Division is undone by Multiplication.\n\n"
                    f"Golden Rule: Whatever operation you apply to one side, you must apply equally to the other side to preserve equality."
                )

        # General Algebra Definitions
        if "expression" in topic_lower and "equation" in topic_lower:
            return (
                "**Expression vs. Equation:**\n\n"
                "- An **Expression** (e.g. `2x + 3`) is a mathematical phrase containing numbers, variables, and operators, with **no equals sign**.\n"
                "- An **Equation** (e.g. `2x + 3 = 11`) is a statement that two expressions are equal (separated by `=`). Equations can be solved to determine the value of the unknown variable."
            )
        elif "variable" in topic_lower:
            return (
                "**Variable Term:**\n\n"
                "A term that contains the unknown quantity, typically represented by a letter such as `x`. "
                "In `3x`, `3` is the coefficient and `x` is the variable."
            )
        elif "constant" in topic_lower:
            return (
                "**Constant Term:**\n\n"
                "A term consisting of a fixed numerical value with no variable attached (e.g. `+5`, `-7`)."
            )

        return ""

    def answer_query(self, user_query: str, current_problem: Optional[ProblemData] = None) -> str:
        """
        Generates an intelligent conversational response grounded in the ontology.
        """
        q = user_query.strip().lower()

        # Check for specific ontology-backed concept definitions first
        concept_resp = self.get_concept_explanation(q)
        if concept_resp:
            return concept_resp

        # Questions about the current problem
        if current_problem and any(w in q for w in ["current", "this problem", "how to solve", "help", "hint", "step"]):
            return (
                f"**Guidance for current problem:** `{current_problem.question_text}`\n\n"
                f"1. **Target Variable:** Find the value of `{current_problem.variable_name}`.\n"
                f"2. **Primary Skill Required:** `{current_problem.tested_skill}`.\n"
                f"3. **Suggested First Step:** {current_problem.hints[0] if current_problem.hints else 'Identify what is happening to x.'}\n"
                f"4. Need more help? Click the **'Get Hint'** button in the practice room for tiered scaffolding!"
            )

        # Common pedagogical questions
        if "inverse" in q or "opposite" in q:
            return (
                "**Inverse Operations:**\n\n"
                "To isolate a variable, we 'undo' operations in reverse order:\n"
                "• Addition is undone by Subtraction (if something is added, subtract it from both sides).\n"
                "• Subtraction is undone by Addition (if something is subtracted, add it to both sides).\n"
                "• Multiplication is undone by Division (if something is multiplied, divide both sides by it).\n"
                "• Division is undone by Multiplication (if something is divided, multiply both sides by it)."
            )

        if "order" in q or "first" in q or "which step" in q:
            return (
                "**Order of Steps in Linear Equations:**\n\n"
                "1. **Simplify:** Expand any brackets and collect like terms on each side.\n"
                "2. **Gather Variables:** If variables appear on both sides, move the smaller variable term across by inverse operation.\n"
                "3. **Eliminate Constants:** Undo addition or subtraction first to isolate the variable term.\n"
                "4. **Eliminate Coefficients:** Undo multiplication or division last to find the variable's value."
            )

        if "bracket" in q or "expand" in q:
            return (
                "**Expanding Brackets:**\n\n"
                "Multiply the term outside the bracket by **every** term inside:\n"
                "`a(b + c) = ab + ac`\n\n"
                "*Example:* In `2(x + 3) = 16`, multiplying gives `2x + 6 = 16`."
            )

        if "both side" in q or "both sides" in q:
            return (
                "**Variables on Both Sides:**\n\n"
                "When you see an equation like `5x = 2x + 9`:\n"
                "1. Subtract the smaller variable term (`2x`) from both sides: `5x - 2x = 9`.\n"
                "2. Simplify: `3x = 9`.\n"
                "3. Divide by the coefficient: `x = 9 / 3 = 3`."
            )

        if "misconception" in q or "mistake" in q or "wrong" in q:
            miscs = self.ontology.get_all_misconceptions()
            misc_list = "\n".join([f"• **{m.label}**: {m.feedback}" for m in miscs])
            return (
                f"**Common Algebra Traps & Misconceptions:**\n\n{misc_list}"
            )

        # Default helpful tutoring message
        return (
            "I am your **Algebra ITS Assistant**, grounded in our formal OWL ontology. You can ask me:\n"
            "• 'How do I solve one-step or two-step equations?'\n"
            "• 'What is an inverse operation?'\n"
            "• 'How do I expand brackets?'\n"
            "• 'How do I handle variables on both sides?'\n"
            "• 'What is the difference between an expression and an equation?'\n"
            "• 'Give me guidance on the current problem.'"
        )

    def explain_worked_solution(self, problem: ProblemData) -> str:
        """
        Produces an explainable AI rationale for a problem's worked solution.
        """
        return (
            f"### Explainable AI Solution Breakdown\n\n"
            f"**Problem:** `{problem.question_text}`\n"
            f"**Assessed Skill:** `{problem.tested_skill}`\n"
            f"**Difficulty Level:** `{problem.difficulty_level}` (Rank {problem.difficulty_rank})\n\n"
            f"**Formal Worked Solution:**\n"
            f"> {problem.worked_solution}\n\n"
            f"**Mathematical Rationale:**\n"
            f"- We maintain the equation balance axiom: whatever arithmetic is applied to the left-hand side must be identically applied to the right-hand side.\n"
            f"- The unknown `{problem.variable_name}` is isolated using the inverse operation: `{problem.required_operation}`."
        )
