# Integration 9B — Learner Notes

Document your design choices and what you learned. The TA rubric
references this file directly — incomplete or perfunctory answers reduce
your score.

## 1. Intents you handled and how you classified them

I implemented `detect_shape` as a prioritized rule set over the lowercased question text. Very specific cues such as `but not` / `without` map to q14, `authors of` maps to q12, `ingredients used in` maps to q11, `optionally tagged` maps to q15, and `or any subtype` / `or any kind` maps to q13. After those exact phrases, the classifier checks for author patterns, ranking cues, prep-time filters, technique language, ingredient cues, and finally cuisine names.

The most ambiguous cases were cuisine + ingredient conjunctions. For example, `Find Sichuan recipes that use ginger` and `Find Chinese recipes that use ginger` both mention a cuisine and an ingredient. The implementation resolves that by treating broader cuisines with known subtrees (like Chinese) as q6 and more specific leaf cuisines (like Sichuan) as q5.

## 2. A question that worked end-to-end

I verified the pipeline on `Find Italian recipes ranked by popularity`.
- `detect_shape` returned `ShapeId.Q9`.
- `extract_slots` returned `{"cuisine": "Italian"}`.
- `compile_to_cypher` returned the canonical q9 template:
  `MATCH (r:Recipe)-[:OF_CUISINE]->(:Cuisine {name: $cuisine}) RETURN r.name AS recipe, r.popularityScore AS popularity ORDER BY r.popularityScore DESC, r.name ASC LIMIT 10`
- The params dict was `{"cuisine": "Italian"}`.
- The driver executed the parameterized query and returned the expected rows.

This confirms the end-to-end flow: intent → slots → canonical template → safe parameterized execution.

## 3. A failure mode you diagnosed

A naive ingredient rule could misclassify `Find recipes that use ginger but not garlic` as q1. To avoid that, the classifier checks for `but not` / `without` first and returns q14 before any simpler `use <ingredient>` shape.

For unsupported questions such as `what is the meaning of life`, the pipeline raises `UnsupportedQueryError` and the message includes all 15 supported shapes so the caller can see the supported surface.

## 4. A design tradeoff between the deterministic mapper and the Tier 3 chain

The deterministic mapper is preferred when the question distribution is bounded, auditability is required, and operational risk must be minimized. It provides explicit template semantics, deterministic slot extraction, and predictable failure modes.

The Tier 3 LLM chain is useful when the input distribution is open-ended and the schema coverage cost of adding templates becomes too high. It can generalize to more natural language, but it trades off higher latency, lower auditability, and the need for an allowlist to prevent unsafe or unsupported Cypher.
