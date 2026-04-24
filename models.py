# ============================================================
# models.py
# ------------------------------------------------------------
# Data model for the analysis result.
#
# Python concepts demonstrated:
#   ✔ dataclass — clean, typed data container
#   ✔ Data Structures — lists, sets, dicts inside a class
#   ✔ Type hints throughout
# ============================================================

from dataclasses import dataclass, field


@dataclass
class AnalysisResult:
    """
    Holds the complete output of one resume analysis.

    Using a dataclass instead of a plain dict gives us:
      - Type safety
      - Auto-generated __repr__ for easy debugging
      - Clean attribute access (result.score vs result["score"])
    """

    score:        int              = 0
    grade:        str              = ""
    matched:      list[str]        = field(default_factory=list)
    missing:      list[str]        = field(default_factory=list)
    suggestion:   str              = ""
    ats_tips:     list[str]        = field(default_factory=list)
    sections:     dict[str, bool]  = field(default_factory=dict)
    section_list: list[str]        = field(default_factory=list)

    def to_dict(self) -> dict:
        """
        Converts the dataclass to a plain dict.
        Useful for compatibility with the existing UI code.
        """
        return {
            "score":        self.score,
            "grade":        self.grade,
            "matched":      self.matched,
            "missing":      self.missing,
            "suggestion":   self.suggestion,
            "ats_tips":     self.ats_tips,
            "sections":     self.sections,
            "section_list": self.section_list,
        }

    def summary(self) -> str:
        """Returns a one-line text summary — useful for logging."""
        return (
            f"Score={self.score}% ({self.grade}) | "
            f"Matched={len(self.matched)} | "
            f"Missing={len(self.missing)} | "
            f"Sections={len(self.section_list)}"
        )
