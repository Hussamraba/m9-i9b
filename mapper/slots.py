"""Slot extraction — fill the named slots a shape's Cypher template needs.

Each shape in `shapes.CANONICAL_CYPHER` carries `$param` placeholders.
Your `extract_slots(question, shape)` returns a dict whose keys are the
parameter names the template expects, e.g.:

  ShapeId.Q1 → {"ingredient": "ginger"}
  ShapeId.Q5 → {"cuisine": "Sichuan", "ingredient": "ginger"}
  ShapeId.Q9 → {"cuisine": "Italian"}
  ShapeId.Q10 → {"max_minutes": 30}
  ShapeId.Q14 → {"ingredient": "ginger", "exclude_ingredient": "garlic"}

See `data/eval_questions.jsonl` for the gold (question_text, shape, slots)
triples used by the autograder.
"""

import re

import spacy

from .shapes import ShapeId


CUISINE_NAMES = [
    "World",
    "Asian",
    "European",
    "Americas",
    "Chinese",
    "Japanese",
    "Indian",
    "Thai",
    "Sichuan",
    "Italian",
    "French",
    "Spanish",
    "Tuscan",
    "Sicilian",
    "Mexican",
    "NorthAmerican",
]

INGREDIENT_NAMES = [
    "ginger",
    "garlic",
    "basil",
    "orange",
    "turkey",
    "sage",
    "salt",
    "pepper",
    "peppercorn",
    "szechuan peppercorn",
    "chili",
    "tomato",
    "onion",
    "scallion",
    "soy sauce",
    "rice",
    "rice noodles",
    "wheat noodles",
    "egg",
    "chicken",
    "beef",
    "pork",
    "tofu",
    "shrimp",
    "fish",
    "lemon",
    "lime",
    "cilantro",
    "parsley",
    "thyme",
    "rosemary",
    "oregano",
    "flour",
    "butter",
    "cheese",
    "cream",
    "milk",
    "olive oil",
    "sesame oil",
    "vinegar",
]

TECHNIQUE_NAMES = [
    "wok",
    "braise",
    "saute",
    "roast",
    "grill",
    "steam",
    "fry",
    "bake",
    "boil",
    "simmer",
    "smoke",
    "poach",
]

AUTHOR_NAMES = [
    "Maria Rossi",
    "Giovanni Ferri",
    "Chen Wei",
    "Li Mei",
    "Hiro Tanaka",
    "Priya Sharma",
    "Somchai Phan",
    "Pierre Dubois",
    "Carmen Lopez",
    "Diego Hernandez",
    "Basil Roy",
    "Sage Lindholm",
]


try:
    _NLP = spacy.load("en_core_web_sm")
except OSError as exc:
    raise RuntimeError(
        "spaCy model 'en_core_web_sm' is required for mapper.slot extraction. "
        "Install it with: python -m spacy download en_core_web_sm"
    ) from exc


def _find_canonical_word(question_lower: str, vocabulary: list[str]) -> str | None:
    for token in sorted(vocabulary, key=len, reverse=True):
        if re.search(rf"\b{re.escape(token.lower())}\b", question_lower):
            return token
    return None


def _extract_author(question: str) -> str:
    doc = _NLP(question)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text

    question_lower = question.lower()
    for author in AUTHOR_NAMES:
        if author.lower() in question_lower:
            return author

    raise ValueError(f"Could not extract author from question: {question}")


def _extract_cuisine(question: str) -> str:
    cuisine = _find_canonical_word(question.lower(), CUISINE_NAMES)
    if cuisine is None:
        raise ValueError(f"Could not extract cuisine from question: {question}")
    return cuisine


def _extract_ingredient(question: str) -> str:
    ingredient = _find_canonical_word(question.lower(), INGREDIENT_NAMES)
    if ingredient is None:
        raise ValueError(f"Could not extract ingredient from question: {question}")
    return ingredient


def _extract_technique(question: str) -> str:
    technique = _find_canonical_word(question.lower(), TECHNIQUE_NAMES)
    if technique is None:
        raise ValueError(f"Could not extract technique from question: {question}")
    return technique


def extract_slots(question: str, shape: ShapeId) -> dict:
    question_lower = question.lower()
    if shape == ShapeId.Q1:
        return {"ingredient": _extract_ingredient(question)}
    if shape == ShapeId.Q2:
        return {"author": _extract_author(question)}
    if shape == ShapeId.Q3:
        return {"cuisine": _extract_cuisine(question)}
    if shape == ShapeId.Q4:
        return {"cuisine": _extract_cuisine(question)}
    if shape == ShapeId.Q5:
        return {
            "cuisine": _extract_cuisine(question),
            "ingredient": _extract_ingredient(question),
        }
    if shape == ShapeId.Q6:
        return {
            "cuisine": _extract_cuisine(question),
            "ingredient": _extract_ingredient(question),
        }
    if shape == ShapeId.Q7:
        return {"technique": _extract_technique(question)}
    if shape == ShapeId.Q8:
        return {
            "author": _extract_author(question),
            "ingredient": _extract_ingredient(question),
        }
    if shape == ShapeId.Q9:
        return {"cuisine": _extract_cuisine(question)}
    if shape == ShapeId.Q10:
        match = re.search(r"under\s+(\d+)\s*minutes", question_lower)
        if not match:
            raise ValueError(f"Could not extract max_minutes from question: {question}")
        return {"max_minutes": int(match.group(1))}
    if shape == ShapeId.Q11:
        return {"cuisine": _extract_cuisine(question)}
    if shape == ShapeId.Q12:
        return {"cuisine": _extract_cuisine(question)}
    if shape == ShapeId.Q13:
        return {"ingredient": _extract_ingredient(question)}
    if shape == ShapeId.Q14:
        if "but not" in question_lower:
            positive, negative = question_lower.split("but not", 1)
        elif "without" in question_lower:
            positive, negative = question_lower.split("without", 1)
        else:
            raise ValueError(f"Could not split negation in question: {question}")
        return {
            "ingredient": _extract_ingredient(positive),
            "exclude_ingredient": _extract_ingredient(negative),
        }
    if shape == ShapeId.Q15:
        return {"technique": _extract_technique(question)}

    raise ValueError(f"Unsupported shape for slot extraction: {shape}")
