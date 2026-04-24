# ============================================================
# resume_analyzer.py
# ------------------------------------------------------------
# Main orchestrator — ties all modules together.
# This is the ONLY file the UI (app.py) needs to import.
#
# Python concepts demonstrated:
#   ✔ Modules & Packages — imports from extractor, analyzer,
#                           models, logger, constants
#   ✔ OOP — ResumeAnalyzer composes multiple specialist classes
#   ✔ Exception Handling — catches and re-raises with context
# ============================================================

import os

from extractor import get_extractor, UnsupportedFileTypeError, FileReadError, EmptyResumeError
from analyzer  import SectionDetector, KeywordMatcher, ScoreCalculator, SuggestionBuilder, ATSTipsGenerator
from models    import AnalysisResult
from logger    import ResultLogger
from constants import MAX_DISPLAY_KEYWORDS


class ResumeAnalyzer:
    """
    High-level orchestrator class.

    Composes all specialist classes (Extractor, Detector,
    Matcher, Calculator, Builder, Generator, Logger) and
    runs the full analysis pipeline in one call.

    This is the FACADE pattern — the UI only needs to know
    about this one class; all complexity is hidden inside.
    """

    def __init__(self, api_key=None):
        # api_key param kept so UI code doesn't need changing
        self._extractor_factory = get_extractor          # callable
        self._section_detector  = SectionDetector()
        self._keyword_matcher   = KeywordMatcher()
        self._score_calculator  = ScoreCalculator()
        self._suggestion_builder= SuggestionBuilder()
        self._ats_generator     = ATSTipsGenerator()
        self._logger            = ResultLogger()

    # ── Public API ───────────────────────────────────────────

    def analyze(self, file_path: str, file_type: str, job_desc: str) -> dict:
        """
        Runs the full analysis pipeline.

        Args:
            file_path : path to the uploaded resume file
            file_type : "pdf" or "docx"
            job_desc  : raw job description text

        Returns:
            dict (from AnalysisResult.to_dict()) with keys:
            score, grade, matched, missing, suggestion,
            ats_tips, sections, section_list
        """
        # ── Step 1: Extract text from file ──────────────────
        resume_text = self._extract(file_path, file_type)

        # ── Step 2: Detect resume sections ──────────────────
        sections     = self._section_detector.detect(resume_text)
        section_list = self._section_detector.get_found(sections)

        # ── Step 3: Extract & match keywords ────────────────
        jd_keywords     = self._keyword_matcher.extract(job_desc)
        resume_keywords = self._keyword_matcher.extract(resume_text)
        matched, missing = self._keyword_matcher.match(jd_keywords, resume_keywords)

        # ── Step 4: Calculate score ──────────────────────────
        score = self._score_calculator.calculate(matched, jd_keywords)
        grade = self._score_calculator.grade(score)

        # ── Step 5: Build suggestion & ATS tips ─────────────
        suggestion = self._suggestion_builder.build(score, matched, missing, sections)
        ats_tips   = self._ats_generator.generate(sections, score, missing)

        # ── Step 6: Package into result dataclass ────────────
        result = AnalysisResult(
            score        = score,
            grade        = grade,
            matched      = sorted(matched)[:MAX_DISPLAY_KEYWORDS],
            missing      = sorted(missing)[:MAX_DISPLAY_KEYWORDS],
            suggestion   = suggestion,
            ats_tips     = ats_tips,
            sections     = sections,
            section_list = section_list,
        )

        # ── Step 7: Log result to file ───────────────────────
        self._logger.save(result, os.path.basename(file_path))

        # Return as plain dict for UI compatibility
        return result.to_dict()

    def get_history(self) -> str:
        """Returns the full analysis log as a string."""
        return self._logger.read_all()

    def clear_history(self) -> None:
        """Clears the analysis log file."""
        self._logger.clear()

    # ── Private helpers ──────────────────────────────────────

    def _extract(self, file_path: str, file_type: str) -> str:
        """
        Delegates to the correct extractor and handles exceptions.
        Raises RuntimeError with a clean message for the UI.
        """
        try:
            extractor = self._extractor_factory(file_type)
            return extractor.extract(file_path)
        except UnsupportedFileTypeError as e:
            raise RuntimeError(f"Unsupported file: {e}")
        except FileReadError as e:
            raise RuntimeError(f"Could not read file: {e}")
        except EmptyResumeError as e:
            raise RuntimeError(f"Empty resume: {e}")
