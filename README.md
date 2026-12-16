# Algebra Intelligent Tutoring System (ITS)

**Topic:** Intelligent Tutoring System for Single-Variable Linear Equations  
**Knowledge Representation:** Web Ontology Language (OWL 2 DL) via Protégé & Python  

---

## 📖 Project Overview

The **Algebra Intelligent Tutoring System (ITS)** is an ontology-driven educational software application designed to teach secondary and introductory higher education students how to solve single-variable linear equations. 

The system narrows the broad mathematical domain to a structured four-stage curriculum:
1. **One-Step Linear Equations** (e.g., $x + 5 = 12$, $4x = 20$) — *Foundation Skill*
2. **Two-Step Linear Equations** (e.g., $2x + 3 = 11$, $\frac{x}{2} + 1 = 6$)
3. **Multi-Step Equations with Brackets & Combining Like Terms** (e.g., $2(x+3) = 16$)
4. **Equations with Variables on Both Sides** (e.g., $5x = 2x + 9$, $6x - 5 = 3x + 7$)

The tutoring engine is formally grounded in an OWL 2 ontology (`algebra_its.owl`), which models domain taxonomy, learnable competencies, cognitive misconceptions, and transitive prerequisite relationships.

---

## ✨ Key Features

This system incorporates several core features:

1. **Adaptive Learning Pathway Engine:**
   - Leverages Description Logic transitive reasoning over the `hasPrerequisite` hierarchy (`Skill_BothSides` $\rightarrow$ `Skill_MultiStep` $\rightarrow$ `Skill_TwoStep` $\rightarrow$ `Skill_OneStep`).
   - Dynamically unlocks higher-level concepts only when prerequisite competencies are mastered.
   - Automatically detects cognitive struggles and recommends remediation back to foundational skills.

2. **Cognitive Diagnostic & Misconception Engine:**
   - Evaluates learner responses against known algebraic bug patterns (`M_OneSideOnly`, `M_PartialDivide`, `M_BracketNotExpanded`, `M_SignError`).
   - Delivers targeted corrective feedback extracted directly from ontology individuals (`hasFeedback`).

3. **Tiered Hint Scaffolding & Explainable AI Worked Solutions:**
   - Delivers progressive, non-invasive hints (`hasHint`) to support learners without giving away answers immediately.
   - Offers full explainable AI worked solutions (`hasWorkedSolution`) detailing the didactic balance axiom.

4. **Dynamic Learner Model & Analytics Dashboard:**
   - Tracks mastery probability, consecutive correct completions, accuracy rate, and hint reliance.
   - Persists learner progress across sessions in `learner_profile.json`.

5. **Ontology-Grounded Conversational AI Tutor:**
   - An integrated dialogue assistant that provides explainable answers to algebraic questions grounded in the formal ontology rules and concepts.

---

## 🚀 How to Open and Run in PyCharm

### Step 1: Open the Project in PyCharm
1. Launch **PyCharm**.
2. Click **File -> Open...** (or **Open** from the welcome screen).
3. Browse to and select the extracted folder: `algebra_its_project`.
4. Choose **Open in this window**.

### Step 2: Configure Python Interpreter
1. Go to **File -> Settings** (on macOS: **PyCharm -> Preferences**).
2. Navigate to **Project: algebra_its_project -> Python Interpreter**.
3. Ensure a Python 3.8+ interpreter (e.g., Python 3.10 / 3.11 / 3.12) is selected.
4. *(Note: The application uses Python's built-in libraries like `tkinter`, `xml.etree`, `json`, and `math`, so no external packages are strictly required to start immediately!)*

### Step 3: Run the Application
1. In the PyCharm Project tool window (left side), locate `main.py`.
2. Right-click on `main.py` and click **Run 'main'** (or press `Shift + F10`).
3. The modern graphical user interface (GUI) will open immediately!

---

## 💻 Alternative Run Modes

### Running from Terminal:
```bash
# Launch Graphical Desktop Application (GUI):
python main.py

# Launch Interactive Terminal / Command-Line Interface (CLI):
python main.py --cli
```

### Running Automated Test Suite:
To execute the comprehensive automated unit test suite verifying ontology parsing, DL reasoning, cognitive diagnostics, and student modeling:
```bash
python -m unittest test_its.py
```
*(All 14 tests will execute and pass in < 0.1s)*.

---

## 📂 Project Architecture & Directory Structure

```
algebra_its_project/
│
├── algebra_its.owl             # Formal OWL 2 DL Domain Ontology (Protégé)
├── main.py                     # Primary Application Entry Point for PyCharm / Python
├── cli.py                      # Interactive Command-Line Tutor Interface
├── test_its.py                 # Automated Unit & Integration Test Suite (14 Tests)
├── requirements.txt            # Package metadata & optional semantic web dependencies
├── README.md                   # Complete Setup & Architecture Guide
│
├── its_core/                   # Knowledge, Reasoning & Tutoring Intelligence
│   ├── __init__.py
│   ├── ontology_manager.py     # Parses & reasons over OWL file (TBox, ABox, Transitivity)
│   ├── student_model.py        # Cognitive learner modeling, progress & JSON persistence
│   ├── pedagogical_engine.py   # Adaptive sequencer, problem recommender & diagnostic engine
│   └── ai_tutor.py             # Grounded Explainable AI conversational assistant
│
└── gui/                        # Presentation Layer (Tkinter / TTK Desktop GUI)
    ├── __init__.py
    ├── app.py                  # Full tabbed application (Practice, Pathway, Dashboard, etc.)
    └── styles.py               # Modern UI palette, typography & widget styles
```

---

## 🧠 Ontological Engineering Details

* **Base IRI:** `http://example.org/algebra-its`
* **Ontology Format:** W3C RDF/XML (OWL 2 DL)
* **Classes (25):** Core concepts (`AlgebraConcept`, `Equation`, `Term`), ITS structure (`Skill`, `Problem`, `DifficultyLevel`, `Misconception`, `Learner`), and Defined Classes (`FoundationSkill`, `EasyProblem`, `AdvancedProblem`, `OneStepProblem`).
* **Object Properties (7):** `hasPrerequisite` (Transitive), `hasDirectPrerequisite` (sub-property of `hasPrerequisite`), `testsSkill`, `hasDifficultyLevel`, `requiresOperation`, `hasMisconception`, `hasMastered`.
* **Datatype Properties (10):** `hasQuestionText`, `hasCorrectAnswer`, `hasVariableName`, `hasDifficultyRank`, `hasHint`, `hasWorkedSolution`, `hasFeedback`, `hasConceptDescription`, `hasRule`, `hasLearnerName`.
* **Individuals (28):** 12 complete problems (P01–P12), 4 skills, 4 misconceptions, 4 inverse operations, 3 difficulty levels, and 1 demo learner.
