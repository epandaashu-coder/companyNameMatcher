"""
Company Name Fuzzy Matcher - STANDALONE VERSION
===============================================
NO EXTERNAL DEPENDENCIES - Pure Python implementation
Works with pandas only (for DataFrame operations)

This version includes Jaro-Winkler algorithm built-in without jellyfish dependency.
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
import pandas as pd


@dataclass
class MatchResult:
    """Data class to represent a single match result"""
    col1_name: str
    col2_match: str
    similarity_score: float
    is_matched: bool
    match_percentage: float


class CompanyNameMatcher:
    """
    Standalone Company Name Fuzzy Matcher - NO external dependencies needed
    (except pandas for DataFrame operations)

    Pure Python implementation of Jaro-Winkler algorithm optimized for 
    company name matching.
    """

    def __init__(self, threshold: float = 80):
        """
        Initialize the matcher.

        Args:
            threshold: Minimum match percentage (0-100)
        """
        if not 0 <= threshold <= 100:
            raise ValueError("Threshold must be between 0 and 100")

        self.threshold = threshold
        self.results: List[MatchResult] = []

    @staticmethod
    def _jaro_similarity(s1: str, s2: str) -> float:
        """
        Calculate Jaro similarity (base algorithm).

        Args:
            s1: First string
            s2: Second string

        Returns:
            Similarity score between 0 and 1
        """
        s1 = s1.strip().upper()
        s2 = s2.strip().upper()

        # Handle identical strings
        if s1 == s2:
            return 1.0

        # Handle empty strings
        if len(s1) == 0 or len(s2) == 0:
            return 0.0

        # Calculate matching window
        match_distance = max(len(s1), len(s2)) // 2 - 1
        match_distance = max(0, match_distance)

        # Initialize arrays for tracking matches
        s1_matches = [False] * len(s1)
        s2
