# ============================================================
# analyzer.py
# ------------------------------------------------------------
# Core analysis logic — keyword extraction, section detection,
# scoring, suggestions, and ATS tips.
#
# Python concepts demonstrated:
#   ✔ OOP — SectionDetector, KeywordMatcher, ScoreCalculator
#   ✔ Data Structures — sets (fast intersection), dicts, lists
#   ✔ Encapsulation — private methods with _ prefix
#   ✔ Exception Handling
# ============================================================

import re
from constants import (
    SECTION_PATTERNS,
    STOP_WORDS,
    SCORE_EXCELLENT,
    SCORE_AVERAGE,
    MAX_DISPLAY_KEYWORDS,
    ATS_RULES,
)


# ── Section Detector ─────────────────────────────────────────

class SectionDetector:
    """
    Scans resume text and detects which standard sections exist.

    Data structure used:
        dict[str, bool] → section name mapped to True/False
    """

    def detect(self, text: str) -> dict[str, bool]:
        """
        Returns a dict of {section_name: True/False}.
        Uses regex patterns defined in constants.py.
        """
        text_lower = text.lower()
        return {
            section: bool(re.search(pattern, text_lower, re.IGNORECASE))
            for section, pattern in SECTION_PATTERNS.items()
        }

    def get_found(self, sections: dict[str, bool]) -> list[str]:
        """Returns list of section names that were found."""
        return [name.title() for name, found in sections.items() if found]

    def get_missing(self, sections: dict[str, bool]) -> list[str]:
        """Returns list of section names that were NOT found."""
        return [name.title() for name, found in sections.items() if not found]


# ── Keyword Matcher ──────────────────────────────────────────

class KeywordMatcher:
    """
    Extracts meaningful keywords from text and compares
    resume keywords against job description keywords.

    Data structures used:
        set  → fast O(1) intersection and difference operations
        list → ordered results for display
    """

    def extract(self, text: str) -> set[str]:
        """
        Extracts single-word tokens and two-word bigrams
        after removing stop words and punctuation.

        Returns a set of keyword strings.
        """
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s\+\#\.]", " ", text)
        tokens: list[str] = text.split()

        # Single-word keywords (set comprehension)
        singles: set[str] = {
            t for t in tokens
            if len(t) >= 3 and t not in STOP_WORDS
        }

        # Two-word phrases — catch "machine learning", "data science" etc.
        bigrams: set[str] = set()
        for i in range(len(tokens) - 1):
            w1, w2 = tokens[i], tokens[i + 1]
            if (w1 not in STOP_WORDS and w2 not in STOP_WORDS
                    and len(w1) >= 3 and len(w2) >= 3):
                bigrams.add(f"{w1} {w2}")

        return singles | bigrams   # set union

    def match(
        self,
        jd_keywords: set[str],
        resume_keywords: set[str]
    ) -> tuple[set[str], set[str]]:
        """
        Compares two keyword sets.

        Returns:
            matched → keywords in BOTH resume and JD   (set intersection)
            missing → JD keywords ABSENT from resume   (set difference)
        """
        matched: set[str] = {k for k in (jd_keywords & resume_keywords) if len(k) >= 3}
        missing: set[str] = {k for k in (jd_keywords - resume_keywords) if len(k) >= 3}
        return matched, missing


# ── Score Calculator ─────────────────────────────────────────

class ScoreCalculator:
    """
    Calculates the match score as a percentage.
    Separated into its own class to follow Single Responsibility.
    """

    def calculate(self, matched: set[str], jd_keywords: set[str]) -> int:
        """
        Returns an integer 0–100.
        Score = (matched keywords / total JD keywords) * 100
        """
        if not jd_keywords:
            return 0
        return round(len(matched) / len(jd_keywords) * 100)

    def grade(self, score: int) -> str:
        """Returns a human-readable grade label for the score."""
        if score >= SCORE_EXCELLENT:
            return "Excellent Match"
        elif score >= SCORE_AVERAGE:
            return "Moderate Match"
        else:
            return "Weak Match"


# ── Suggestion Builder ───────────────────────────────────────

class SuggestionBuilder:
    """
    Builds a personalised suggestion paragraph based on
    the analysis results — no API needed, pure logic.
    """

    def build(
        self,
        score: int,
        matched: set[str],
        missing: set[str],
        sections: dict[str, bool],
    ) -> str:
        """
        Constructs and returns a multi-paragraph suggestion string.
        Uses a list of strings joined at the end (efficient pattern).
        """
        paragraphs: list[str] = []

        # Paragraph 1 — overall score feedback
        if score >= SCORE_EXCELLENT:
            paragraphs.append(
                f"Great job! Your resume matches {score}% of the job description keywords. "
                "You are a strong candidate for this role."
            )
        elif score >= SCORE_AVERAGE:
            paragraphs.append(
                f"Your resume has a {score}% match with the job description. "
                "There is room to improve by adding more relevant keywords."
            )
        else:
            paragraphs.append(
                f"Your resume only matches {score}% of the job description. "
                "You should significantly update it to align with this role."
            )

        # Paragraph 2 — missing keywords
        if missing:
            top_missing = sorted(missing)[:15]
            paragraphs.append(
                f"The following important keywords are missing from your resume: "
                f"{', '.join(top_missing)}. Try to incorporate these naturally "
                "into your Skills, Experience, or Summary sections."
            )

        # Paragraph 3 — missing sections
        absent_sections = [s.title() for s, found in sections.items() if not found]
        if absent_sections:
            paragraphs.append(
                f"Your resume appears to be missing these sections: "
                f"{', '.join(absent_sections)}. Adding them will make your resume "
                "more complete and ATS-friendly."
            )

        # Paragraph 4 — what's already good
        if matched:
            top_matched = sorted(matched)[:10]
            paragraphs.append(
                f"Your resume already includes these relevant keywords: "
                f"{', '.join(top_matched)}. Make sure they appear in context "
                "within your experience bullets, not just listed."
            )

        return "\n\n".join(paragraphs)


# ── ATS Tips Generator ───────────────────────────────────────

class ATSTipsGenerator:
    """
    Generates ATS (Applicant Tracking System) tips by evaluating
    a set of rules defined in constants.py.

    Demonstrates:
        - Iterating over a list of dicts
        - Calling lambda functions stored in data structures
    """

    def generate(
        self,
        sections: dict[str, bool],
        score: int,
        missing: set[str],
        max_tips: int = 5,
    ) -> list[str]:
        """
        Evaluates each rule and collects tips where check() is True.
        Returns at most max_tips tips as a list of strings.
        """
        tips: list[str] = []

        for rule in ATS_RULES:
            if len(tips) >= max_tips:
                break
            if rule["check"](sections, score, missing):
                tips.append(rule["tip"])

        return tips
