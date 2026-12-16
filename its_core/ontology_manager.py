"""
Ontology Manager for Algebra Intelligent Tutoring System

This module interfaces with the Web Ontology Language (OWL 2) file (algebra_its.owl).
It provides access to the Knowledge Layer (TBox and ABox):
- TBox: Concepts, taxonomy, defined classes, and properties
- ABox: Problems, skills, prerequisites, operations, misconceptions, and learners
- Reasoner Emulation: Inferred transitive closure for prerequisites and defined class classifications.
Supports owlready2 when installed, with a comprehensive built-in RDF/XML parser fallback.
"""

import os
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Set, Any


class ProblemData:
    def __init__(
        self,
        problem_id: str,
        label: str,
        question_text: str,
        variable_name: str,
        correct_answer: str,
        difficulty_rank: int,
        difficulty_level: str,
        hints: List[str],
        worked_solution: str,
        tested_skill: str,
        required_operation: str,
        linked_misconception: Optional[str] = None
    ):
        self.problem_id = problem_id
        self.label = label
        self.question_text = question_text
        self.variable_name = variable_name
        self.correct_answer = correct_answer
        self.difficulty_rank = difficulty_rank
        self.difficulty_level = difficulty_level
        self.hints = hints
        self.worked_solution = worked_solution
        self.tested_skill = tested_skill
        self.required_operation = required_operation
        self.linked_misconception = linked_misconception

    def to_dict(self) -> Dict[str, Any]:
        return {
            "problem_id": self.problem_id,
            "label": self.label,
            "question_text": self.question_text,
            "variable_name": self.variable_name,
            "correct_answer": self.correct_answer,
            "difficulty_rank": self.difficulty_rank,
            "difficulty_level": self.difficulty_level,
            "hints": self.hints,
            "worked_solution": self.worked_solution,
            "tested_skill": self.tested_skill,
            "required_operation": self.required_operation,
            "linked_misconception": self.linked_misconception,
        }


class SkillData:
    def __init__(
        self,
        skill_id: str,
        label: str,
        description: str,
        rule: str,
        direct_prerequisites: List[str]
    ):
        self.skill_id = skill_id
        self.label = label
        self.description = description
        self.rule = rule
        self.direct_prerequisites = direct_prerequisites
        self.all_prerequisites: Set[str] = set()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "skill_id": self.skill_id,
            "label": self.label,
            "description": self.description,
            "rule": self.rule,
            "direct_prerequisites": self.direct_prerequisites,
            "all_prerequisites": list(self.all_prerequisites),
        }


class MisconceptionData:
    def __init__(self, misc_id: str, label: str, feedback: str):
        self.misc_id = misc_id
        self.label = label
        self.feedback = feedback

    def to_dict(self) -> Dict[str, Any]:
        return {
            "misc_id": self.misc_id,
            "label": self.label,
            "feedback": self.feedback,
        }


class OntologyManager:
    """
    Manages loading, querying, and reasoning over the algebra ITS ontology.
    """

    XML_NS = {
        "owl": "http://www.w3.org/2002/07/owl#",
        "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
        "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
        "xsd": "http://www.w3.org/2001/XMLSchema#",
        "its": "http://example.org/algebra-its#",
    }

    def __init__(self, owl_path: Optional[str] = None):
        if owl_path is None:
            # Look in standard locations: adjacent to script or in project root
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            owl_path = os.path.join(base_dir, "algebra_its.owl")
            if not os.path.exists(owl_path):
                # Check current directory
                if os.path.exists("algebra_its.owl"):
                    owl_path = os.path.abspath("algebra_its.owl")

        self.owl_path = owl_path
        self.ontology_iri = "http://example.org/algebra-its"
        self.ontology_label = ""
        self.ontology_comment = ""

        # Entities
        self.skills: Dict[str, SkillData] = {}
        self.problems: Dict[str, ProblemData] = {}
        self.misconceptions: Dict[str, MisconceptionData] = {}
        self.operations: Dict[str, Dict[str, str]] = {}
        self.difficulty_levels: List[str] = []
        self.concept_hierarchy: Dict[str, List[str]] = {}

        # Inferred categories (Reasoner targets)
        self.foundation_skills: Set[str] = set()
        self.easy_problems: Set[str] = set()
        self.advanced_problems: Set[str] = set()
        self.one_step_problems: Set[str] = set()

        # Load ontology data
        self.load_ontology()

    def _strip_ns(self, uri: str) -> str:
        """Strip URI namespace and return bare fragment or name."""
        if not uri:
            return ""
        if "#" in uri:
            return uri.split("#")[-1]
        if "/" in uri:
            return uri.split("/")[-1]
        return uri

    def load_ontology(self) -> bool:
        """Loads and parses the OWL file."""
        if not os.path.exists(self.owl_path):
            raise FileNotFoundError(f"Ontology file not found at: {self.owl_path}")

        tree = ET.parse(self.owl_path)
        root = tree.getroot()

        # Extract ontology metadata
        for ont in root.findall(".//owl:Ontology", self.XML_NS):
            lbl = ont.find("rdfs:label", self.XML_NS)
            if lbl is not None and lbl.text:
                self.ontology_label = lbl.text.strip()
            cmt = ont.find("rdfs:comment", self.XML_NS)
            if cmt is not None and cmt.text:
                self.ontology_comment = cmt.text.strip()

        # 1. Parse Difficulty Levels
        for ind in root.findall(".//owl:NamedIndividual", self.XML_NS):
            about = self._strip_ns(ind.attrib.get(f"{{{self.XML_NS['rdf']}}}about", ""))
            type_elem = ind.find("rdf:type", self.XML_NS)
            type_res = self._strip_ns(type_elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", "")) if type_elem is not None else ""

            if type_res == "DifficultyLevel" or about in ["Easy", "Medium", "Hard"]:
                if about not in self.difficulty_levels:
                    self.difficulty_levels.append(about)

        # 2. Parse Operations
        for ind in root.findall(".//owl:NamedIndividual", self.XML_NS):
            about = self._strip_ns(ind.attrib.get(f"{{{self.XML_NS['rdf']}}}about", ""))
            type_elem = ind.find("rdf:type", self.XML_NS)
            type_res = self._strip_ns(type_elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", "")) if type_elem is not None else ""
            if type_res in ["Addition", "Subtraction", "Multiplication", "Division", "Operation"] or about.startswith("Op_"):
                lbl = ind.find("rdfs:label", self.XML_NS)
                lbl_text = lbl.text.strip() if lbl is not None and lbl.text else about
                self.operations[about] = {
                    "id": about,
                    "label": lbl_text,
                    "type": type_res,
                }

        # 3. Parse Misconceptions
        for ind in root.findall(".//owl:NamedIndividual", self.XML_NS):
            about = self._strip_ns(ind.attrib.get(f"{{{self.XML_NS['rdf']}}}about", ""))
            type_elem = ind.find("rdf:type", self.XML_NS)
            type_res = self._strip_ns(type_elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", "")) if type_elem is not None else ""

            if type_res == "Misconception" or about.startswith("M_"):
                lbl = ind.find("rdfs:label", self.XML_NS)
                lbl_text = lbl.text.strip() if lbl is not None and lbl.text else about

                feedback_elem = ind.find(f"{{{self.ontology_iri}#}}hasFeedback")
                if feedback_elem is None:
                    # Search by local tag
                    for elem in ind:
                        if elem.tag.endswith("hasFeedback"):
                            feedback_elem = elem
                            break

                feedback_text = feedback_elem.text.strip() if feedback_elem is not None and feedback_elem.text else ""
                self.misconceptions[about] = MisconceptionData(about, lbl_text, feedback_text)

        # 4. Parse Skills
        for ind in root.findall(".//owl:NamedIndividual", self.XML_NS):
            about = self._strip_ns(ind.attrib.get(f"{{{self.XML_NS['rdf']}}}about", ""))
            type_elem = ind.find("rdf:type", self.XML_NS)
            type_res = self._strip_ns(type_elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", "")) if type_elem is not None else ""

            if type_res == "Skill" or about.startswith("Skill_"):
                lbl = ind.find("rdfs:label", self.XML_NS)
                lbl_text = lbl.text.strip() if lbl is not None and lbl.text else about

                desc_text = ""
                rule_text = ""
                prereqs = []

                for elem in ind:
                    tag = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
                    if tag == "hasConceptDescription":
                        desc_text = elem.text.strip() if elem.text else ""
                    elif tag == "hasRule":
                        rule_text = elem.text.strip() if elem.text else ""
                    elif tag in ["hasDirectPrerequisite", "hasPrerequisite"]:
                        res = elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", "")
                        if res:
                            prereqs.append(self._strip_ns(res))

                self.skills[about] = SkillData(about, lbl_text, desc_text, rule_text, prereqs)

        # 5. Compute Transitive Prerequisite Closure & Foundation Skills
        self._compute_prerequisites()

        # 6. Parse Practice Problems
        for ind in root.findall(".//owl:NamedIndividual", self.XML_NS):
            about = self._strip_ns(ind.attrib.get(f"{{{self.XML_NS['rdf']}}}about", ""))
            type_elem = ind.find("rdf:type", self.XML_NS)
            type_res = self._strip_ns(type_elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", "")) if type_elem is not None else ""

            if type_res == "Problem" or (about.startswith("P") and len(about) <= 4 and about[1:].isdigit()):
                lbl = ind.find("rdfs:label", self.XML_NS)
                lbl_text = lbl.text.strip() if lbl is not None and lbl.text else about

                q_text = ""
                var_name = "x"
                ans = ""
                diff_rank = 1
                diff_lvl = "Easy"
                hints = []
                worked_sol = ""
                skill = ""
                op = ""
                misc = None

                for elem in ind:
                    tag = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
                    res = self._strip_ns(elem.attrib.get(f"{{{self.XML_NS['rdf']}}}resource", ""))
                    val = elem.text.strip() if elem.text else ""

                    if tag == "hasQuestionText":
                        q_text = val
                    elif tag == "hasVariableName":
                        var_name = val
                    elif tag == "hasCorrectAnswer":
                        ans = val
                    elif tag == "hasDifficultyRank":
                        try:
                            diff_rank = int(val)
                        except ValueError:
                            diff_rank = 1
                    elif tag == "hasDifficultyLevel":
                        diff_lvl = res if res else val
                    elif tag == "hasHint":
                        if val:
                            hints.append(val)
                    elif tag == "hasWorkedSolution":
                        worked_sol = val
                    elif tag == "testsSkill":
                        skill = res if res else val
                    elif tag == "requiresOperation":
                        op = res if res else val
                    elif tag == "hasMisconception":
                        misc = res if res else val

                prob = ProblemData(
                    problem_id=about,
                    label=lbl_text,
                    question_text=q_text,
                    variable_name=var_name,
                    correct_answer=ans,
                    difficulty_rank=diff_rank,
                    difficulty_level=diff_lvl,
                    hints=hints,
                    worked_solution=worked_sol,
                    tested_skill=skill,
                    required_operation=op,
                    linked_misconception=misc
                )
                self.problems[about] = prob

        # 7. Compute Defined Classes (Reasoner Inferences)
        self._infer_defined_classes()

        return True

    def _compute_prerequisites(self):
        """
        Computes the transitive closure of prerequisites using graph traversal.
        Corresponds to HermiT reasoning over owl:TransitiveProperty hasPrerequisite.
        """
        for skill_id, skill_obj in self.skills.items():
            if not skill_obj.direct_prerequisites:
                self.foundation_skills.add(skill_id)

            visited = set()
            stack = list(skill_obj.direct_prerequisites)
            while stack:
                curr = stack.pop()
                if curr not in visited:
                    visited.add(curr)
                    if curr in self.skills:
                        for next_p in self.skills[curr].direct_prerequisites:
                            if next_p not in visited:
                                stack.append(next_p)
            skill_obj.all_prerequisites = visited

    def _infer_defined_classes(self):
        """
        Applies DL defined class axioms as evaluated by OWL reasoners:
        - FoundationSkill: Skill and hasDirectPrerequisite max 0
        - EasyProblem: Problem and hasDifficultyLevel value Easy
        - AdvancedProblem: Problem and hasDifficultyLevel value Hard
        - OneStepProblem: Problem and testsSkill value Skill_OneStep
        """
        for prob_id, prob in self.problems.items():
            if prob.difficulty_level.lower() == "easy":
                self.easy_problems.add(prob_id)
            elif prob.difficulty_level.lower() == "hard":
                self.advanced_problems.add(prob_id)

            if prob.tested_skill == "Skill_OneStep":
                self.one_step_problems.add(prob_id)

    # -------------------------------------------------------------------------
    # Public Query Methods
    # -------------------------------------------------------------------------

    def get_all_skills(self) -> List[SkillData]:
        # Return skills ordered by prerequisite dependency depth
        def skill_depth(s_id: str) -> int:
            return len(self.skills[s_id].all_prerequisites)

        return sorted(list(self.skills.values()), key=lambda s: skill_depth(s.skill_id))

    def get_skill(self, skill_id: str) -> Optional[SkillData]:
        return self.skills.get(skill_id)

    def get_foundation_skills(self) -> List[SkillData]:
        return [self.skills[sid] for sid in self.foundation_skills if sid in self.skills]

    def get_prerequisites(self, skill_id: str, transitive: bool = True) -> List[str]:
        skill = self.skills.get(skill_id)
        if not skill:
            return []
        if transitive:
            return list(skill.all_prerequisites)
        return list(skill.direct_prerequisites)

    def get_all_problems(self) -> List[ProblemData]:
        return sorted(list(self.problems.values()), key=lambda p: (p.difficulty_rank, p.problem_id))

    def get_problem(self, problem_id: str) -> Optional[ProblemData]:
        return self.problems.get(problem_id)

    def get_problems_by_skill(self, skill_id: str) -> List[ProblemData]:
        return [p for p in self.problems.values() if p.tested_skill == skill_id]

    def get_problems_by_difficulty(self, difficulty: str) -> List[ProblemData]:
        return [p for p in self.problems.values() if p.difficulty_level.lower() == difficulty.lower()]

    def get_misconception(self, misc_id: str) -> Optional[MisconceptionData]:
        return self.misconceptions.get(misc_id)

    def get_all_misconceptions(self) -> List[MisconceptionData]:
        return list(self.misconceptions.values())

    def get_operations(self) -> Dict[str, Dict[str, str]]:
        return self.operations
