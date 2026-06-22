"""Intent classifier — map NL question to a canonical ShapeId.

This file is your responsibility. Read the 15 supported shapes in
`shapes.ShapeId` and `shapes.CANONICAL_CYPHER`, then implement
`detect_shape` so that each of the 15 canonical eval questions in
`data/eval_questions.jsonl` is classified to the gold shape, and
adversarial / off-template questions return None.

The deterministic mapper is the production-discipline arm of M9B; a
classifier that returns the wrong shape on a supported question is a
real bug, and a classifier that returns a confident answer on an
off-template question is the silent-failure mode the Reading warns
against. Prefer None over a false positive.
"""

import re

from .shapes import ShapeId


CUISINE_NAMES = {
    "world",
    "asian",
    "european",
    "americas",
    "chinese",
    "japanese",
    "indian",
    "thai",
    "sichuan",
    "italian",
    "french",
    "spanish",
    "tuscan",
    "sicilian",
    "mexican",
    "northamerican",
}

CUISINES_WITH_SUBCLASSES = {
    "world",
    "asian",
    "european",
    "americas",
    "chinese",
    "italian",
}

ROOT_CUISINES = {"world", "asian", "european", "americas"}

INGREDIENT_CUE_RE = re.compile(r"\b(use|uses|with)\b")


def _find_cuisine(question_lower: str) -> str | None:
    for cuisine in sorted(CUISINE_NAMES, key=len, reverse=True):
        if re.search(rf"\b{re.escape(cuisine)}\b", question_lower):
            return cuisine
    return None


def _has_ingredient_cue(question_lower: str) -> bool:
    return bool(INGREDIENT_CUE_RE.search(question_lower))


def _find_ingredient(question_lower: str) -> bool:
    if not _has_ingredient_cue(question_lower):
        return False

    from .slots import INGREDIENT_NAMES

    for ingredient in sorted(INGREDIENT_NAMES, key=len, reverse=True):
        if re.search(rf"\b{re.escape(ingredient.lower())}\b", question_lower):
            return True
    return False


def detect_shape(question: str) -> ShapeId | None:
    question_lower = question.lower()

    if "but not" in question_lower or "without" in question_lower:
        return ShapeId.Q14

    if "authors of" in question_lower:
        return ShapeId.Q12

    if "ingredients used in" in question_lower:
        return ShapeId.Q11

    if "optionally tagged" in question_lower:
        return ShapeId.Q15

    if "or any subtype" in question_lower or "or any kind" in question_lower:
        return ShapeId.Q13

    if "by author" in question_lower:
        if _find_ingredient(question_lower):
            return ShapeId.Q8
        return ShapeId.Q2

    if "ranked by popularity" in question_lower or "most popular" in question_lower:
        return ShapeId.Q9

    if re.search(r"under\s+\d+\s*minutes", question_lower):
        return ShapeId.Q10

    if "require" in question_lower and "technique" in question_lower:
        return ShapeId.Q7

    cuisine = _find_cuisine(question_lower)
    if cuisine and _find_ingredient(question_lower):
        return ShapeId.Q6 if cuisine in CUISINES_WITH_SUBCLASSES else ShapeId.Q5

    if cuisine and cuisine in ROOT_CUISINES:
        return ShapeId.Q4

    if _find_ingredient(question_lower):
        return ShapeId.Q1

    if cuisine:
        return ShapeId.Q3

    return None
