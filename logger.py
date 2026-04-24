# ============================================================
# logger.py
# ------------------------------------------------------------
# Saves analysis results to a log file for history tracking.
#
# Python concepts demonstrated:
#   ✔ File Handling — open, write, append, read
#   ✔ Exception Handling — graceful failure on I/O errors
#   ✔ OOP — Logger class with encapsulated file logic
# ============================================================

import os
from datetime import datetime
from models import AnalysisResult


LOG_FILE = "analysis_log.txt"


class ResultLogger:
    """
    Handles writing analysis results to a persistent log file.

    Every time a resume is analyzed, the result is appended
    to analysis_log.txt so users can review past analyses.
    """

    def __init__(self, log_path: str = LOG_FILE):
        self._log_path = log_path

    def save(self, result: AnalysisResult, resume_filename: str) -> None:
        """
        Appends one analysis result to the log file.

        Demonstrates:
            - File handling with open() in append mode ("a")
            - Writing structured text to a file
            - Exception handling for I/O errors
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        divider   = "=" * 60

        lines = [
            divider,
            f"Timestamp  : {timestamp}",
            f"Resume     : {resume_filename}",
            f"Score      : {result.score}% ({result.grade})",
            f"Sections   : {', '.join(result.section_list) or 'None detected'}",
            f"Matched    : {', '.join(result.matched[:20])}",
            f"Missing    : {', '.join(result.missing[:20])}",
            "",
            "Suggestion :",
            result.suggestion,
            "",
            "ATS Tips   :",
            *[f"  {i+1}. {tip}" for i, tip in enumerate(result.ats_tips)],
            divider,
            "",
        ]

        try:
            with open(self._log_path, "a", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        except IOError as e:
            # Log failure should never crash the app
            print(f"[Logger] Warning: Could not write to log file — {e}")

    def read_all(self) -> str:
        """
        Reads and returns the entire log file as a string.

        Demonstrates:
            - File handling with open() in read mode ("r")
            - Handling FileNotFoundError
        """
        try:
            with open(self._log_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return "No analysis history found yet."
        except IOError as e:
            return f"Could not read log file: {e}"

    def clear(self) -> None:
        """
        Clears the log file.

        Demonstrates:
            - File handling with open() in write mode ("w")
        """
        try:
            with open(self._log_path, "w", encoding="utf-8") as f:
                f.write("")
        except IOError as e:
            print(f"[Logger] Warning: Could not clear log file — {e}")

    @property
    def log_path(self) -> str:
        """Read-only property exposing the log file path."""
        return self._log_path

    def exists(self) -> bool:
        """Returns True if the log file already exists."""
        return os.path.exists(self._log_path)
