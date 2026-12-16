"""
Intelligent Tutoring System (ITS) Core Package
"""

from .ontology_manager import OntologyManager
from .student_model import StudentModel
from .pedagogical_engine import PedagogicalEngine
from .ai_tutor import AITutor

__all__ = ["OntologyManager", "StudentModel", "PedagogicalEngine", "AITutor"]
