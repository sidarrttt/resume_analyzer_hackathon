# ============================================================
# app.py
# ------------------------------------------------------------
# Tkinter GUI — imports only from resume_analyzer.py (the
# facade). All backend complexity is hidden from the UI.
# ============================================================

import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from resume_analyzer import ResumeAnalyzer


class ResumeApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Resume Analyzer")
        self.root.geometry("800x800")
        self.root.resizable(True, True)

        self.analyzer  = ResumeAnalyzer()
        self.file_path = ""
        self.file_type = ""

        self._build_ui()

    # ── UI Builder ───────────────────────────────────────────

    def _build_ui(self):
        # Title
        tk.Label(self.root, text="Resume Analyzer",
                 font=("Arial", 22, "bold")).pack(pady=10)

        # Upload row
        upload_frame = tk.Frame(self.root)
        upload_frame.pack()
        tk.Button(upload_frame, text="📄 Upload Resume",
                  font=("Arial", 11), command=self.upload_file).pack(side="left", padx=5)
        self.file_label = tk.Label(upload_frame, text="No file selected",
                                   fg="gray", font=("Arial", 10))
        self.file_label.pack(side="left")

        # Job description
        tk.Label(self.root, text="Job Description:",
                 font=("Arial", 11, "bold")).pack(pady=(15, 2), anchor="w", padx=25)
        self.job_text = tk.Text(self.root, height=7, width=90,
                                font=("Arial", 10), wrap="word")
        self.job_text.pack(padx=25)

        # Analyze button
        tk.Button(self.root, text="🔍 Analyze Resume",
                  bg="#2ecc71", fg="white",
                  font=("Arial", 13, "bold"),
                  padx=12, pady=6,
                  command=self.analyze).pack(pady=12)

        # Score + grade row
        score_frame = tk.Frame(self.root)
        score_frame.pack(fill="x", padx=25)
        self.score_label = tk.Label(score_frame, text="Match Score: —",
                                    font=("Arial", 14, "bold"), fg="#2c3e50")
        self.score_label.pack(side="left")
        self.grade_label = tk.Label(score_frame, text="",
                                    font=("Arial", 11), fg="#7f8c8d")
        self.grade_label.pack(side="left", padx=15)
        self.sections_label = tk.Label(score_frame, text="",
                                       font=("Arial", 10), fg="#7f8c8d")
        self.sections_label.pack(side="right")

        # Tabs for results
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=25, pady=10)

        self._build_results_tab()
        self._build_history_tab()

    def _build_results_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="  📊 Results  ")

        # Matched / Missing side by side
        cols = tk.Frame(tab)
        cols.pack(fill="x", pady=(8, 5))

        left = tk.Frame(cols)
        left.pack(side="left", fill="both", expand=True, padx=(5, 3))
        tk.Label(left, text="✅ Matched Keywords",
                 font=("Arial", 10, "bold"), fg="#27ae60").pack(anchor="w")
        self.matched_box = tk.Text(left, height=5, font=("Arial", 9),
                                   wrap="word", bg="#f0fff4", state="disabled")
        self.matched_box.pack(fill="both", expand=True)

        right = tk.Frame(cols)
        right.pack(side="left", fill="both", expand=True, padx=(3, 5))
        tk.Label(right, text="❌ Missing Keywords",
                 font=("Arial", 10, "bold"), fg="#e74c3c").pack(anchor="w")
        self.missing_box = tk.Text(right, height=5, font=("Arial", 9),
                                   wrap="word", bg="#fff5f5", state="disabled")
        self.missing_box.pack(fill="both", expand=True)

        # Suggestion
        tk.Label(tab, text="💡 Suggestion",
                 font=("Arial", 10, "bold")).pack(anchor="w", padx=5)
        self.suggestion_box = scrolledtext.ScrolledText(
            tab, height=6, font=("Arial", 10),
            wrap="word", bg="#fffde7", state="disabled")
        self.suggestion_box.pack(fill="x", padx=5, pady=(2, 8))

        # ATS Tips
        tk.Label(tab, text="🎯 ATS Tips",
                 font=("Arial", 10, "bold")).pack(anchor="w", padx=5)
        self.ats_box = scrolledtext.ScrolledText(
            tab, height=5, font=("Arial", 10),
            wrap="word", bg="#eaf4fb", state="disabled")
        self.ats_box.pack(fill="x", padx=5, pady=(2, 5))

    def _build_history_tab(self):
        tab = tk.Frame(self.notebook)
        self.notebook.add(tab, text="  📁 History  ")

        btn_row = tk.Frame(tab)
        btn_row.pack(fill="x", padx=5, pady=5)
        tk.Button(btn_row, text="🔄 Refresh",
                  command=self.refresh_history).pack(side="left", padx=3)
        tk.Button(btn_row, text="🗑 Clear History",
                  fg="red", command=self.clear_history).pack(side="left")

        self.history_box = scrolledtext.ScrolledText(
            tab, font=("Courier", 9), wrap="word", state="disabled")
        self.history_box.pack(fill="both", expand=True, padx=5, pady=5)

    # ── Actions ──────────────────────────────────────────────

    def upload_file(self):
        file = filedialog.askopenfilename(
            filetypes=[("PDF files", "*.pdf"), ("Word files", "*.docx")]
        )
        if file:
            self.file_path = file
            self.file_type = "pdf" if file.endswith(".pdf") else "docx"
            name = os.path.basename(file)
            self.file_label.config(text=name, fg="black")

    def analyze(self):
        if not self.file_path:
            messagebox.showwarning("Missing File", "Please upload a resume file first.")
            return
        job_desc = self.job_text.get("1.0", tk.END).strip()
        if not job_desc:
            messagebox.showwarning("Missing Input", "Please enter a job description.")
            return

        self.score_label.config(text="Analyzing... ⏳", fg="#2c3e50")
        self.root.update()

        try:
            result = self.analyzer.analyze(self.file_path, self.file_type, job_desc)
            self._display_results(result)
            self.notebook.select(0)
        except Exception as e:
            self.score_label.config(text="Match Score: —")
            messagebox.showerror("Error", str(e))

    def refresh_history(self):
        history = self.analyzer.get_history()
        self._set_text(self.history_box, history)

    def clear_history(self):
        if messagebox.askyesno("Clear History", "Delete all analysis history?"):
            self.analyzer.clear_history()
            self._set_text(self.history_box, "History cleared.")

    # ── Display ──────────────────────────────────────────────

    def _display_results(self, result: dict):
        score = result["score"]
        color = "#27ae60" if score >= 70 else "#e67e22" if score >= 40 else "#e74c3c"

        self.score_label.config(text=f"Match Score: {score}%", fg=color)
        self.grade_label.config(text=f"({result.get('grade', '')})")
        self.sections_label.config(
            text="Sections: " + (", ".join(result["section_list"]) or "None detected")
        )

        self._set_text(self.matched_box, ", ".join(result["matched"]) or "None")
        self._set_text(self.missing_box, ", ".join(result["missing"]) or "None")
        self._set_text(self.suggestion_box, result["suggestion"])

        tips = result.get("ats_tips", [])
        self._set_text(self.ats_box,
                       "\n".join(f"{i+1}. {t}" for i, t in enumerate(tips)) or "No tips.")

    def _set_text(self, widget, text: str):
        widget.config(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, text)
        widget.config(state="disabled")


# ── Entry point ──────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app  = ResumeApp(root)
    root.mainloop()
