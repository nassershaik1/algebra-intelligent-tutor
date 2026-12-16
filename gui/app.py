"""
Main GUI Application for Algebra Intelligent Tutoring System

A modern, responsive desktop interface implemented with Tkinter and ttk:
- Practice & Tutoring Room with equation display, input, and real-time feedback
- Misconception Diagnostic Panel displaying targeted pedagogical feedback
- Tiered Hint Scaffolding and Step-by-Step Worked Solutions
- Adaptive Learning Pathway Visualizer (Prerequisite Dependency Graph)
- Progress & Cognitive Analytics Dashboard with persistence
- Concept Encyclopedia (Ontology Explorer)
- Conversational AI Tutor Assistant
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Optional, List, Dict, Any

from its_core.ontology_manager import OntologyManager, ProblemData, SkillData
from its_core.student_model import StudentModel
from its_core.pedagogical_engine import PedagogicalEngine
from its_core.ai_tutor import AITutor
from .styles import (
    setup_ttk_styles,
    BG_MAIN, BG_CARD, BG_HEADER, PRIMARY, PRIMARY_HOVER, PRIMARY_LIGHT,
    SUCCESS, SUCCESS_LIGHT, SUCCESS_BORDER, WARNING, WARNING_LIGHT, WARNING_BORDER,
    DANGER, DANGER_LIGHT, TEXT_MAIN, TEXT_MUTED, BORDER_COLOR,
    FONT_TITLE, FONT_SUBTITLE, FONT_HEADING, FONT_BODY, FONT_BOLD,
    FONT_EQUATION, FONT_BADGE, FONT_SMALL
)


class AlgebraITSApp:
    def __init__(self, root: tk.Tk, owl_path: Optional[str] = None):
        self.root = root
        self.root.title("Algebra Intelligent Tutoring System (ITS)")
        self.root.geometry("1100x750")
        self.root.minsize(980, 680)
        self.root.configure(bg=BG_MAIN)

        # Setup TTK Styles
        setup_ttk_styles(self.root)

        # Initialize ITS Core Subsystems
        self.ontology = OntologyManager(owl_path=owl_path)
        self.student = StudentModel(learner_id="Learner_01", name="Student")
        self.student.load_profile()  # Load saved profile if available
        self.pedagogy = PedagogicalEngine(self.ontology, self.student)
        self.ai_tutor = AITutor(self.ontology)

        # Session State for Current Problem
        self.current_problem: Optional[ProblemData] = None
        self.hints_revealed: int = 0
        self.selected_skill_filter: Optional[str] = None

        # Build Interface
        self._build_header()
        self._build_notebook()

        # Load Initial Problem
        self.load_next_problem()

    # -------------------------------------------------------------------------
    # Layout Builders
    # -------------------------------------------------------------------------

    def _build_header(self):
        """Builds top header bar with branding and student mastery badge."""
        header_frame = tk.Frame(self.root, bg=BG_HEADER, height=75)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)

        # Left branding
        title_frame = tk.Frame(header_frame, bg=BG_HEADER)
        title_frame.pack(side=tk.LEFT, padx=20, pady=12)

        lbl_title = tk.Label(
            title_frame,
            text="Algebra Intelligent Tutoring System",
            font=FONT_TITLE,
            bg=BG_HEADER,
            fg="#FFFFFF"
        )
        lbl_title.pack(anchor="w")

        lbl_sub = tk.Label(
            title_frame,
            text="Ontology-Driven Adaptive Intelligent Tutoring System",
            font=FONT_SUBTITLE,
            bg=BG_HEADER,
            fg="#94A3B8"
        )
        lbl_sub.pack(anchor="w")

        # Right Student Status Widget
        self.status_frame = tk.Frame(header_frame, bg="#1E293B", padx=15, pady=8)
        self.status_frame.pack(side=tk.RIGHT, padx=20, pady=10)

        self.lbl_student_info = tk.Label(
            self.status_frame,
            text="Learner: Student",
            font=FONT_BOLD,
            bg="#1E293B",
            fg="#FFFFFF"
        )
        self.lbl_student_info.pack(anchor="e")

        self.lbl_mastery_stat = tk.Label(
            self.status_frame,
            text="Mastery: 0% | 0/4 Skills",
            font=FONT_SMALL,
            bg="#1E293B",
            fg="#38BDF8"
        )
        self.lbl_mastery_stat.pack(anchor="e")

        self.update_header_stats()

    def update_header_stats(self):
        """Updates header summary indicators."""
        mastered_cnt = len(self.student.mastered_skills)
        total_skills = len(self.ontology.skills) or 4
        pct = self.student.get_overall_mastery_percentage(total_skills)
        self.lbl_mastery_stat.config(
            text=f"Mastery: {pct}% | {mastered_cnt}/{total_skills} Skills Mastered"
        )

    def _build_notebook(self):
        """Builds multi-tab notebook."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        # Tabs
        self.tab_practice = ttk.Frame(self.notebook)
        self.tab_pathway = ttk.Frame(self.notebook)
        self.tab_dashboard = ttk.Frame(self.notebook)
        self.tab_encyclopedia = ttk.Frame(self.notebook)
        self.tab_ai_tutor = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_practice, text=" 📝 Practice & Tutoring ")
        self.notebook.add(self.tab_pathway, text=" 🗺️ Learning Pathway ")
        self.notebook.add(self.tab_dashboard, text=" 📊 Progress Dashboard ")
        self.notebook.add(self.tab_encyclopedia, text=" 📚 Concept Guide ")
        self.notebook.add(self.tab_ai_tutor, text=" 🤖 AI Tutor Assistant ")

        # Populate Tab Content
        self._init_practice_tab()
        self._init_pathway_tab()
        self._init_dashboard_tab()
        self._init_encyclopedia_tab()
        self._init_ai_tutor_tab()

        # Tab change event to refresh tabs
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _on_tab_changed(self, event):
        selected = self.notebook.tab(self.notebook.select(), "text").strip()
        if "Learning Pathway" in selected:
            self._refresh_pathway_tab()
        elif "Progress Dashboard" in selected:
            self._refresh_dashboard_tab()

    # -------------------------------------------------------------------------
    # Tab 1: Practice & Tutoring Room
    # -------------------------------------------------------------------------

    def _init_practice_tab(self):
        parent = self.tab_practice
        parent.configure(style="TFrame")

        # Top Filter Bar
        filter_bar = tk.Frame(parent, bg=BG_MAIN, pady=6)
        filter_bar.pack(fill=tk.X, padx=10)

        lbl_filter = tk.Label(filter_bar, text="Target Skill:", font=FONT_BOLD, bg=BG_MAIN, fg=TEXT_MAIN)
        lbl_filter.pack(side=tk.LEFT, padx=(0, 8))

        self.skill_combo_values = ["Adaptive (Automatic Recommender)"] + [
            f"{s.label} ({s.skill_id})" for s in self.ontology.get_all_skills()
        ]
        self.skill_combo_var = tk.StringVar(value=self.skill_combo_values[0])
        self.skill_combo = ttk.Combobox(
            filter_bar,
            textvariable=self.skill_combo_var,
            values=self.skill_combo_values,
            state="readonly",
            width=40
        )
        self.skill_combo.pack(side=tk.LEFT, padx=5)
        self.skill_combo.bind("<<ComboboxSelected>>", self._on_skill_filter_selected)

        btn_next = ttk.Button(
            filter_bar,
            text="Next Problem ➡️",
            style="Primary.TButton",
            command=self.load_next_problem
        )
        btn_next.pack(side=tk.RIGHT, padx=5)

        # Scrollable container for main practice area
        content_frame = tk.Frame(parent, bg=BG_MAIN)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Problem Card
        self.problem_card = tk.Frame(content_frame, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=20, pady=16)
        self.problem_card.pack(fill=tk.X, pady=(0, 10))

        # Card header (Badges)
        badge_row = tk.Frame(self.problem_card, bg=BG_CARD)
        badge_row.pack(fill=tk.X, pady=(0, 8))

        self.lbl_prob_id = tk.Label(
            badge_row,
            text="Problem: P01",
            font=FONT_BADGE,
            bg=PRIMARY_LIGHT,
            fg=PRIMARY,
            padx=8,
            pady=3
        )
        self.lbl_prob_id.pack(side=tk.LEFT, padx=(0, 6))

        self.lbl_prob_diff = tk.Label(
            badge_row,
            text="Difficulty: Easy (Rank 1)",
            font=FONT_BADGE,
            bg=SUCCESS_LIGHT,
            fg=SUCCESS,
            padx=8,
            pady=3
        )
        self.lbl_prob_diff.pack(side=tk.LEFT, padx=(0, 6))

        self.lbl_prob_skill = tk.Label(
            badge_row,
            text="Skill: Solve one-step equations",
            font=FONT_BADGE,
            bg="#F1F5F9",
            fg=TEXT_MUTED,
            padx=8,
            pady=3
        )
        self.lbl_prob_skill.pack(side=tk.LEFT)

        # Equation Text Display
        self.lbl_equation = tk.Label(
            self.problem_card,
            text="Solve for x:  x + 5 = 12",
            font=FONT_EQUATION,
            bg=BG_CARD,
            fg=TEXT_MAIN,
            pady=12
        )
        self.lbl_equation.pack()

        # Input Row
        input_row = tk.Frame(self.problem_card, bg=BG_CARD)
        input_row.pack(pady=10)

        self.lbl_input_prompt = tk.Label(
            input_row,
            text="Value for x =",
            font=FONT_HEADING,
            bg=BG_CARD,
            fg=TEXT_MAIN
        )
        self.lbl_input_prompt.pack(side=tk.LEFT, padx=8)

        self.entry_answer = tk.Entry(
            input_row,
            font=("Consolas", 14),
            width=12,
            bd=2,
            relief=tk.GROOVE,
            justify=tk.CENTER
        )
        self.entry_answer.pack(side=tk.LEFT, padx=8)
        self.entry_answer.bind("<Return>", lambda e: self.submit_answer())
        self.entry_answer.focus_set()

        self.btn_submit = ttk.Button(
            input_row,
            text="Submit Answer",
            style="Primary.TButton",
            command=self.submit_answer
        )
        self.btn_submit.pack(side=tk.LEFT, padx=8)

        # Scaffolding Action Row (Hints & Worked Solution)
        action_row = tk.Frame(self.problem_card, bg=BG_CARD)
        action_row.pack(fill=tk.X, pady=(10, 0))

        self.btn_hint = ttk.Button(
            action_row,
            text="💡 Get Hint",
            style="Outline.TButton",
            command=self.reveal_next_hint
        )
        self.btn_hint.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_solution = ttk.Button(
            action_row,
            text="📖 Show Worked Solution",
            style="Outline.TButton",
            command=self.toggle_worked_solution
        )
        self.btn_solution.pack(side=tk.LEFT)

        # Feedback & Diagnostic Display Card
        self.feedback_card = tk.Frame(content_frame, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=16, pady=12)
        self.feedback_card.pack(fill=tk.BOTH, expand=True)

        self.lbl_feedback_title = tk.Label(
            self.feedback_card,
            text="Pedagogical Feedback & Cognitive Diagnostics",
            font=FONT_HEADING,
            bg=BG_CARD,
            fg=TEXT_MAIN
        )
        self.lbl_feedback_title.pack(anchor="w", pady=(0, 6))

        self.txt_feedback = scrolledtext.ScrolledText(
            self.feedback_card,
            font=FONT_BODY,
            height=7,
            bg="#F8FAFC",
            fg=TEXT_MAIN,
            bd=0,
            padx=10,
            pady=8,
            wrap=tk.WORD
        )
        self.txt_feedback.pack(fill=tk.BOTH, expand=True)
        self.txt_feedback.insert(
            tk.END,
            "Welcome! Solve the equation above and submit your answer.\n"
            "The ITS evaluates your response in real-time, diagnoses any misconceptions based on the OWL ontology, "
            "and adapts your learning pathway accordingly."
        )
        self.txt_feedback.config(state=tk.DISABLED)

    def _on_skill_filter_selected(self, event=None):
        val = self.skill_combo_var.get()
        if "Adaptive" in val:
            self.selected_skill_filter = None
        else:
            # Extract skill_id from parentheses
            sid = val.split("(")[-1].replace(")", "").strip()
            self.selected_skill_filter = sid
        self.load_next_problem()

    def load_next_problem(self):
        """Fetches and displays the next problem recommended by Pedagogical Engine."""
        problem = self.pedagogy.recommend_next_problem(preferred_skill_id=self.selected_skill_filter)
        if not problem:
            messagebox.showinfo("Information", "No suitable problems found.")
            return

        self.current_problem = problem
        self.hints_revealed = 0

        # Update Card Display
        self.lbl_prob_id.config(text=f"Problem: {problem.problem_id}")
        diff_color = SUCCESS if problem.difficulty_level.lower() == "easy" else (WARNING if problem.difficulty_level.lower() == "medium" else DANGER)
        diff_bg = SUCCESS_LIGHT if problem.difficulty_level.lower() == "easy" else (WARNING_LIGHT if problem.difficulty_level.lower() == "medium" else DANGER_LIGHT)
        self.lbl_prob_diff.config(
            text=f"Difficulty: {problem.difficulty_level} (Rank {problem.difficulty_rank})",
            fg=diff_color,
            bg=diff_bg
        )

        skill_obj = self.ontology.get_skill(problem.tested_skill)
        skill_lbl = skill_obj.label if skill_obj else problem.tested_skill
        self.lbl_prob_skill.config(text=f"Skill: {skill_lbl}")

        self.lbl_equation.config(text=problem.question_text)
        self.lbl_input_prompt.config(text=f"Value for {problem.variable_name} =")

        # Reset Input & Feedback
        self.entry_answer.delete(0, tk.END)
        self.entry_answer.focus_set()

        self._set_feedback(
            f"Ready for {problem.problem_id}. Apply the required operation to isolate '{problem.variable_name}'.",
            status="info"
        )

    def _set_feedback(self, text: str, status: str = "info"):
        """Displays formatted feedback with color themes."""
        self.txt_feedback.config(state=tk.NORMAL)
        self.txt_feedback.delete("1.0", tk.END)
        self.txt_feedback.insert(tk.END, text)
        self.txt_feedback.config(state=tk.DISABLED)

        if status == "success":
            self.feedback_card.config(bg=SUCCESS_LIGHT, highlightbackground=SUCCESS_BORDER, highlightthickness=1)
            self.lbl_feedback_title.config(bg=SUCCESS_LIGHT, fg=SUCCESS, text="✅ Correct Answer!")
        elif status == "warning":
            self.feedback_card.config(bg=WARNING_LIGHT, highlightbackground=WARNING_BORDER, highlightthickness=1)
            self.lbl_feedback_title.config(bg=WARNING_LIGHT, fg=WARNING, text="⚠️ Cognitive Misconception Diagnosed")
        elif status == "error":
            self.feedback_card.config(bg=DANGER_LIGHT, highlightthickness=1)
            self.lbl_feedback_title.config(bg=DANGER_LIGHT, fg=DANGER, text="❌ Incorrect Answer")
        else:
            self.feedback_card.config(bg=BG_CARD, highlightthickness=0)
            self.lbl_feedback_title.config(bg=BG_CARD, fg=TEXT_MAIN, text="Pedagogical Feedback & Cognitive Diagnostics")

    def submit_answer(self):
        """Processes answer submission through Pedagogical Engine."""
        if not self.current_problem:
            return

        raw_ans = self.entry_answer.get().strip()
        if not raw_ans:
            messagebox.showwarning("Empty Input", "Please enter your answer before submitting.")
            return

        res = self.pedagogy.check_answer(
            problem=self.current_problem,
            raw_student_input=raw_ans,
            hints_used=self.hints_revealed
        )

        self.update_header_stats()

        if res["is_correct"]:
            msg = res["feedback_message"]
            if res.get("newly_mastered", False):
                msg += f"\n\n🎉 CONGRATULATIONS! You have mastered skill: '{self.current_problem.tested_skill}'!"
            self._set_feedback(msg, status="success")
        elif res.get("diagnosed_misconception"):
            msg = res["feedback_message"]
            if res.get("remediation_suggested"):
                remed_skill = res.get("remediation_skill_id")
                msg += (
                    f"\n\n💡 Adaptive Guidance: The system noticed repeated difficulty with this skill. "
                    f"It is recommended to review prerequisite skill: '{remed_skill}'."
                )
            self._set_feedback(msg, status="warning")
        else:
            self._set_feedback(res["feedback_message"], status="error")

    def reveal_next_hint(self):
        """Scaffolding: Reveals progressive hints from the ontology."""
        if not self.current_problem or not self.current_problem.hints:
            self._set_feedback("No specific hints available for this problem.", status="info")
            return

        total_hints = len(self.current_problem.hints)
        if self.hints_revealed < total_hints:
            self.hints_revealed += 1
            hint_txt = self.current_problem.hints[self.hints_revealed - 1]
            current_fb = self.txt_feedback.get("1.0", tk.END).strip()
            new_fb = f"{current_fb}\n\n💡 Hint {self.hints_revealed}/{total_hints}:\n{hint_txt}"
            self._set_feedback(new_fb, status="info")
        else:
            self._set_feedback(
                "You have viewed all available hints. If still unsure, click 'Show Worked Solution' to review the step-by-step reasoning.",
                status="info"
            )

    def toggle_worked_solution(self):
        """Shows formal step-by-step worked solution from the ontology."""
        if not self.current_problem:
            return
        solution_txt = self.current_problem.worked_solution
        current_fb = self.txt_feedback.get("1.0", tk.END).strip()
        new_fb = (
            f"{current_fb}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📖 Step-by-Step Worked Solution:\n"
            f"{solution_txt}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )
        self._set_feedback(new_fb, status="info")

    # -------------------------------------------------------------------------
    # Tab 2: Adaptive Learning Pathway Visualizer
    # -------------------------------------------------------------------------

    def _init_pathway_tab(self):
        parent = self.tab_pathway
        parent.configure(style="TFrame")

        # Top Explanation
        lbl_info = tk.Label(
            parent,
            text="Interactive Prerequisite Graph & Learning Pathway\n"
                 "The learning trajectory is inferred from transitive prerequisite axioms (hasPrerequisite) in the OWL ontology.",
            font=FONT_SUBTITLE,
            bg=BG_MAIN,
            fg=TEXT_MUTED,
            justify=tk.LEFT
        )
        lbl_info.pack(anchor="w", padx=16, pady=(10, 6))

        # Canvas & Scrollbar for Pathway Cards
        container = tk.Frame(parent, bg=BG_MAIN)
        container.pack(fill=tk.BOTH, expand=True, padx=16, pady=6)

        canvas = tk.Canvas(container, bg=BG_MAIN, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.pathway_cards_frame = tk.Frame(canvas, bg=BG_MAIN)

        self.pathway_cards_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.pathway_cards_frame, anchor="nw", width=1020)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self._refresh_pathway_tab()

    def _refresh_pathway_tab(self):
        """Re-renders skill nodes with current mastery state and prerequisite arrows."""
        for child in self.pathway_cards_frame.winfo_children():
            child.destroy()

        skills = self.ontology.get_all_skills()

        for idx, skill in enumerate(skills):
            status = self.student.get_skill_status(skill.skill_id, self.ontology)
            stats = self.student.skill_stats.get(skill.skill_id, {})
            score = stats.get("mastery_score", 0.0)

            # Node Card
            card = tk.Frame(self.pathway_cards_frame, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=16, pady=12)
            card.pack(fill=tk.X, pady=6)

            # Card Header
            hdr = tk.Frame(card, bg=BG_CARD)
            hdr.pack(fill=tk.X)

            title_lbl = tk.Label(
                hdr,
                text=f"{idx + 1}. {skill.label} ({skill.skill_id})",
                font=FONT_HEADING,
                bg=BG_CARD,
                fg=TEXT_MAIN
            )
            title_lbl.pack(side=tk.LEFT)

            # Status Badge
            badge_bg = (
                SUCCESS_LIGHT if status == "Mastered"
                else (PRIMARY_LIGHT if status == "In Progress"
                      else ("#FEF3C7" if status == "Available" else "#E2E8F0"))
            )
            badge_fg = (
                SUCCESS if status == "Mastered"
                else (PRIMARY if status == "In Progress"
                      else ("#B45309" if status == "Available" else TEXT_MUTED))
            )
            badge = tk.Label(
                hdr,
                text=f" {status.upper()} ",
                font=FONT_BADGE,
                bg=badge_bg,
                fg=badge_fg,
                padx=8,
                pady=2
            )
            badge.pack(side=tk.RIGHT)

            # Concept description and rule
            lbl_desc = tk.Label(
                card,
                text=f"• Concept: {skill.description}",
                font=FONT_BODY,
                bg=BG_CARD,
                fg=TEXT_MAIN,
                anchor="w",
                justify=tk.LEFT
            )
            lbl_desc.pack(anchor="w", pady=(4, 2))

            lbl_rule = tk.Label(
                card,
                text=f"• Rule: {skill.rule}",
                font=FONT_SMALL,
                bg=BG_CARD,
                fg=TEXT_MUTED,
                anchor="w",
                justify=tk.LEFT
            )
            lbl_rule.pack(anchor="w", pady=(0, 4))

            # Prerequisite details
            prereqs = skill.all_prerequisites
            prereq_str = ", ".join(prereqs) if prereqs else "None (Foundation Skill - Root Entry Point)"
            lbl_prereq = tk.Label(
                card,
                text=f"Prerequisites (Transitive Closure): {prereq_str}",
                font=FONT_SMALL,
                bg=BG_CARD,
                fg="#475569"
            )
            lbl_prereq.pack(anchor="w", pady=(0, 6))

            # Progress Bar and Practice button
            action_row = tk.Frame(card, bg=BG_CARD)
            action_row.pack(fill=tk.X, pady=(4, 0))

            lbl_progress = tk.Label(
                action_row,
                text=f"Mastery: {int(score * 100)}%",
                font=FONT_SMALL,
                bg=BG_CARD,
                fg=TEXT_MAIN
            )
            lbl_progress.pack(side=tk.LEFT, padx=(0, 8))

            pbar = ttk.Progressbar(
                action_row,
                orient="horizontal",
                length=180,
                mode="determinate",
                value=int(score * 100)
            )
            pbar.pack(side=tk.LEFT, padx=(0, 15))

            if status != "Locked":
                btn_prac = ttk.Button(
                    action_row,
                    text="🎯 Practice This Skill",
                    style="Primary.TButton",
                    command=lambda sid=skill.skill_id: self._practice_selected_skill(sid)
                )
                btn_prac.pack(side=tk.RIGHT)
            else:
                lbl_locked = tk.Label(
                    action_row,
                    text="🔒 Complete prerequisites to unlock",
                    font=FONT_SMALL,
                    bg=BG_CARD,
                    fg=TEXT_MUTED
                )
                lbl_locked.pack(side=tk.RIGHT)

            # Connector Arrow
            if idx < len(skills) - 1:
                arrow_lbl = tk.Label(
                    self.pathway_cards_frame,
                    text="▼ requires mastery of above (hasDirectPrerequisite)",
                    font=FONT_SMALL,
                    bg=BG_MAIN,
                    fg="#64748B"
                )
                arrow_lbl.pack(pady=2)

    def _practice_selected_skill(self, skill_id: str):
        """Switches filter to selected skill and navigates to Practice tab."""
        self.selected_skill_filter = skill_id
        for val in self.skill_combo_values:
            if skill_id in val:
                self.skill_combo_var.set(val)
                break
        self.notebook.select(self.tab_practice)
        self.load_next_problem()

    # -------------------------------------------------------------------------
    # Tab 3: Progress & Cognitive Analytics Dashboard
    # -------------------------------------------------------------------------

    def _init_dashboard_tab(self):
        parent = self.tab_dashboard
        parent.configure(style="TFrame")

        # Metrics Top Cards
        metrics_frame = tk.Frame(parent, bg=BG_MAIN)
        metrics_frame.pack(fill=tk.X, padx=16, pady=10)

        self.card_attempts = self._create_metric_card(metrics_frame, "Total Attempts", "0", 0)
        self.card_accuracy = self._create_metric_card(metrics_frame, "Accuracy Rate", "0.0%", 1)
        self.card_mastered = self._create_metric_card(metrics_frame, "Skills Mastered", "0 / 4", 2)
        self.card_hints = self._create_metric_card(metrics_frame, "Hints Scaffolding", "0 Used", 3)

        # Attempt History Table
        history_frame = tk.Frame(parent, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=12, pady=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 10))

        lbl_hist_title = tk.Label(
            history_frame,
            text="Detailed Attempt Log & Cognitive Diagnostic Trace",
            font=FONT_HEADING,
            bg=BG_CARD,
            fg=TEXT_MAIN
        )
        lbl_hist_title.pack(anchor="w", pady=(0, 6))

        columns = ("time", "problem", "skill", "answer", "result", "hints", "misconception")
        self.tree_history = ttk.Treeview(history_frame, columns=columns, show="headings", height=10)
        self.tree_history.heading("time", text="Timestamp")
        self.tree_history.heading("problem", text="Problem")
        self.tree_history.heading("skill", text="Skill")
        self.tree_history.heading("answer", text="Learner Answer")
        self.tree_history.heading("result", text="Outcome")
        self.tree_history.heading("hints", text="Hints")
        self.tree_history.heading("misconception", text="Diagnosed Misconception")

        self.tree_history.column("time", width=130, anchor="center")
        self.tree_history.column("problem", width=80, anchor="center")
        self.tree_history.column("skill", width=140, anchor="w")
        self.tree_history.column("answer", width=100, anchor="center")
        self.tree_history.column("result", width=90, anchor="center")
        self.tree_history.column("hints", width=60, anchor="center")
        self.tree_history.column("misconception", width=220, anchor="w")

        tree_scroll = ttk.Scrollbar(history_frame, orient="vertical", command=self.tree_history.yview)
        self.tree_history.configure(yscrollcommand=tree_scroll.set)

        self.tree_history.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Bottom Button Bar
        btn_bar = tk.Frame(parent, bg=BG_MAIN)
        btn_bar.pack(fill=tk.X, padx=16, pady=(0, 8))

        btn_save = ttk.Button(btn_bar, text="💾 Save Profile", style="Primary.TButton", command=self._save_profile)
        btn_save.pack(side=tk.LEFT, padx=(0, 8))

        btn_reset = ttk.Button(btn_bar, text="🔄 Reset Student Progress", style="Outline.TButton", command=self._reset_profile)
        btn_reset.pack(side=tk.LEFT)

    def _create_metric_card(self, parent: tk.Widget, title: str, init_val: str, col: int) -> Dict[str, tk.Label]:
        card = tk.Frame(parent, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=14, pady=10)
        card.grid(row=0, column=col, padx=6, sticky="nsew")
        parent.grid_columnconfigure(col, weight=1)

        t_lbl = tk.Label(card, text=title, font=FONT_SMALL, bg=BG_CARD, fg=TEXT_MUTED)
        t_lbl.pack(anchor="w")

        v_lbl = tk.Label(card, text=init_val, font=FONT_TITLE, bg=BG_CARD, fg=PRIMARY)
        v_lbl.pack(anchor="w", pady=(4, 0))

        return {"title": t_lbl, "value": v_lbl}

    def _refresh_dashboard_tab(self):
        """Updates metrics and populates treeview."""
        summary = self.student.get_summary()

        self.card_attempts["value"].config(text=str(summary["total_attempts"]))
        self.card_accuracy["value"].config(text=f"{summary['accuracy_percent']}%")
        self.card_mastered["value"].config(text=f"{summary['mastered_skills_count']} / {len(self.ontology.skills)}")

        total_hints = sum(a.get("hints_used", 0) for a in self.student.attempt_history)
        self.card_hints["value"].config(text=f"{total_hints} Used")

        # Clear tree
        for item in self.tree_history.get_children():
            self.tree_history.delete(item)

        # Insert history (newest first)
        for att in reversed(self.student.attempt_history):
            outcome = "✅ Correct" if att.get("is_correct") else "❌ Incorrect"
            misc = att.get("diagnosed_misconception") or "-"
            self.tree_history.insert(
                "",
                "end",
                values=(
                    att.get("timestamp", "-"),
                    att.get("problem_id", "-"),
                    att.get("skill_id", "-"),
                    att.get("student_answer", "-"),
                    outcome,
                    att.get("hints_used", 0),
                    misc
                )
            )

    def _save_profile(self):
        if self.student.save_profile():
            messagebox.showinfo("Success", "Student learning profile saved successfully.")
        else:
            messagebox.showerror("Error", "Could not save profile.")

    def _reset_profile(self):
        confirm = messagebox.askyesno(
            "Confirm Reset",
            "Are you sure you want to reset all learning progress? This will clear attempts and mastery."
        )
        if confirm:
            self.student.reset()
            self.update_header_stats()
            self._refresh_dashboard_tab()
            self.load_next_problem()
            messagebox.showinfo("Reset", "Student profile has been reset.")

    # -------------------------------------------------------------------------
    # Tab 4: Concept Encyclopedia (Ontology Explorer)
    # -------------------------------------------------------------------------

    def _init_encyclopedia_tab(self):
        parent = self.tab_encyclopedia
        parent.configure(style="TFrame")

        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=16, pady=10)

        # Left category tree
        tree_frame = tk.Frame(paned, bg=BG_CARD, bd=1, relief=tk.SOLID)
        self.tree_onto = ttk.Treeview(tree_frame)
        self.tree_onto.heading("#0", text="Ontology Taxonomy & Entities", anchor="w")

        # Populate Ontology Categories
        root_tbox = self.tree_onto.insert("", "end", text="TBox Concepts & Hierarchy", open=True)
        self.tree_onto.insert(root_tbox, "end", text="AlgebraConcept", values=("concept", "AlgebraConcept"))
        self.tree_onto.insert(root_tbox, "end", text="Expression", values=("concept", "Expression"))
        self.tree_onto.insert(root_tbox, "end", text="Term (VariableTerm, ConstantTerm)", values=("concept", "Term"))
        self.tree_onto.insert(root_tbox, "end", text="Equation (LinearEquation)", values=("concept", "Equation"))

        root_skills = self.tree_onto.insert("", "end", text="Curriculum Skills", open=True)
        for s in self.ontology.get_all_skills():
            self.tree_onto.insert(root_skills, "end", text=s.label, values=("skill", s.skill_id))

        root_ops = self.tree_onto.insert("", "end", text="Operations & Inverses", open=True)
        for op_id, op_data in self.ontology.get_operations().items():
            self.tree_onto.insert(root_ops, "end", text=op_data["label"], values=("operation", op_id))

        root_miscs = self.tree_onto.insert("", "end", text="Misconceptions Catalog", open=True)
        for m in self.ontology.get_all_misconceptions():
            self.tree_onto.insert(root_miscs, "end", text=m.label, values=("misconception", m.misc_id))

        root_probs = self.tree_onto.insert("", "end", text="Problem Bank (12 Items)", open=False)
        for p in self.ontology.get_all_problems():
            self.tree_onto.insert(root_probs, "end", text=f"{p.problem_id}: {p.question_text}", values=("problem", p.problem_id))

        self.tree_onto.pack(fill=tk.BOTH, expand=True)
        self.tree_onto.bind("<<TreeviewSelect>>", self._on_ontology_tree_selected)
        paned.add(tree_frame, weight=1)

        # Right Detail Display
        detail_frame = tk.Frame(paned, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=16, pady=12)
        lbl_detail_title = tk.Label(detail_frame, text="Ontology Entity Metadata & Axioms", font=FONT_HEADING, bg=BG_CARD, fg=TEXT_MAIN)
        lbl_detail_title.pack(anchor="w", pady=(0, 8))

        self.txt_onto_detail = scrolledtext.ScrolledText(detail_frame, font=FONT_BODY, bg="#F8FAFC", bd=0, padx=10, pady=8, wrap=tk.WORD)
        self.txt_onto_detail.pack(fill=tk.BOTH, expand=True)
        paned.add(detail_frame, weight=2)

    def _on_ontology_tree_selected(self, event):
        selected_item = self.tree_onto.selection()
        if not selected_item:
            return
        item_vals = self.tree_onto.item(selected_item[0], "values")
        if not item_vals:
            return

        ent_type, ent_id = item_vals[0], item_vals[1]
        text_out = ""

        if ent_type == "skill":
            skill = self.ontology.get_skill(ent_id)
            if skill:
                text_out = (
                    f"SKILL ENTITY: {skill.skill_id}\n"
                    f"Label: {skill.label}\n\n"
                    f"Concept Description:\n{skill.description}\n\n"
                    f"Core Pedagogical Rule:\n{skill.rule}\n\n"
                    f"Direct Prerequisites: {skill.direct_prerequisites or 'None'}\n"
                    f"Transitive Prerequisites: {list(skill.all_prerequisites) or 'None (Foundation)'}\n"
                )
        elif ent_type == "misconception":
            misc = self.ontology.get_misconception(ent_id)
            if misc:
                text_out = (
                    f"MISCONCEPTION ENTITY: {misc.misc_id}\n"
                    f"Label: {misc.label}\n\n"
                    f"Corrective Feedback (hasFeedback):\n{misc.feedback}\n"
                )
        elif ent_type == "operation":
            op = self.ontology.get_operations().get(ent_id, {})
            text_out = (
                f"OPERATION ENTITY: {ent_id}\n"
                f"Label: {op.get('label')}\n"
                f"Classification: {op.get('type')}\n\n"
                f"Axiom Role: Represents inverse operations applied to both equation sides."
            )
        elif ent_type == "problem":
            prob = self.ontology.get_problem(ent_id)
            if prob:
                text_out = (
                    f"PRACTICE PROBLEM: {prob.problem_id}\n"
                    f"Equation: {prob.question_text}\n"
                    f"Variable: {prob.variable_name}\n"
                    f"Correct Solution: {prob.correct_answer}\n"
                    f"Difficulty: {prob.difficulty_level} (Rank {prob.difficulty_rank})\n"
                    f"Tested Skill: {prob.tested_skill}\n"
                    f"Required Operation: {prob.required_operation}\n"
                    f"Linked Misconception: {prob.linked_misconception or 'None'}\n\n"
                    f"Hints:\n" + "\n".join([f"  - {h}" for h in prob.hints]) + "\n\n"
                    f"Worked Solution:\n{prob.worked_solution}"
                )
        elif ent_type == "concept":
            text_out = (
                f"ALGEBRA DOMAIN CONCEPT: {ent_id}\n\n"
                f"{self.ai_tutor.get_concept_explanation(ent_id)}"
            )

        self.txt_onto_detail.config(state=tk.NORMAL)
        self.txt_onto_detail.delete("1.0", tk.END)
        self.txt_onto_detail.insert(tk.END, text_out)
        self.txt_onto_detail.config(state=tk.DISABLED)

    # -------------------------------------------------------------------------
    # Tab 5: AI Tutor & Explainable Assistant
    # -------------------------------------------------------------------------

    def _init_ai_tutor_tab(self):
        parent = self.tab_ai_tutor
        parent.configure(style="TFrame")

        # Chat display area
        chat_frame = tk.Frame(parent, bg=BG_CARD, bd=1, relief=tk.SOLID, padx=12, pady=10)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=(10, 8))

        lbl_chat_title = tk.Label(
            chat_frame,
            text="Ontology-Grounded Conversational Tutor & Explainable AI Assistant",
            font=FONT_HEADING,
            bg=BG_CARD,
            fg=TEXT_MAIN
        )
        lbl_chat_title.pack(anchor="w", pady=(0, 6))

        self.txt_chat = scrolledtext.ScrolledText(
            chat_frame,
            font=FONT_BODY,
            bg="#F8FAFC",
            bd=0,
            padx=12,
            pady=10,
            wrap=tk.WORD
        )
        self.txt_chat.pack(fill=tk.BOTH, expand=True)

        welcome_msg = (
            "🤖 AI Tutor: Hello! I am your Intelligent Tutoring Assistant for Algebra.\n"
            "I provide explainable reasoning grounded in the formal OWL ontology.\n"
            "Ask me any concept question or click a quick prompt below!\n"
            "──────────────────────────────────────────────────────────────────────────\n"
        )
        self.txt_chat.insert(tk.END, welcome_msg)
        self.txt_chat.config(state=tk.DISABLED)

        # Quick prompt buttons
        quick_frame = tk.Frame(parent, bg=BG_MAIN)
        quick_frame.pack(fill=tk.X, padx=16, pady=(0, 6))

        prompts = [
            ("Inverse Operations", "What is an inverse operation?"),
            ("Order of Steps", "What is the order of steps to solve equations?"),
            ("Expanding Brackets", "How do I expand brackets?"),
            ("Variables Both Sides", "How do I solve equations with variables on both sides?"),
            ("Current Problem Help", "Can you help me with the current problem?"),
        ]
        for label, q_text in prompts:
            btn = ttk.Button(
                quick_frame,
                text=label,
                style="Outline.TButton",
                command=lambda q=q_text: self._send_ai_query(q)
            )
            btn.pack(side=tk.LEFT, padx=3)

        # Input Row
        input_frame = tk.Frame(parent, bg=BG_MAIN)
        input_frame.pack(fill=tk.X, padx=16, pady=(0, 10))

        self.entry_ai = tk.Entry(input_frame, font=FONT_BODY, bd=2, relief=tk.GROOVE)
        self.entry_ai.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8), ipady=4)
        self.entry_ai.bind("<Return>", lambda e: self._on_ai_send_pressed())

        btn_send = ttk.Button(input_frame, text="Ask AI Tutor", style="Primary.TButton", command=self._on_ai_send_pressed)
        btn_send.pack(side=tk.RIGHT)

    def _on_ai_send_pressed(self):
        query = self.entry_ai.get().strip()
        if not query:
            return
        self.entry_ai.delete(0, tk.END)
        self._send_ai_query(query)

    def _send_ai_query(self, query: str):
        self.txt_chat.config(state=tk.NORMAL)
        self.txt_chat.insert(tk.END, f"\n🧑 Learner: {query}\n\n")

        # Query AITutor
        resp = self.ai_tutor.answer_query(query, current_problem=self.current_problem)
        self.txt_chat.insert(tk.END, f"🤖 AI Tutor:\n{resp}\n")
        self.txt_chat.insert(tk.END, "──────────────────────────────────────────────────────────────────────────\n")
        self.txt_chat.config(state=tk.DISABLED)
        self.txt_chat.see(tk.END)
