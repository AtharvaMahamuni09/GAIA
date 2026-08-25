"""
AI services for GAIA: content detection, auto-grading, and question generation.

Every function has two paths:

1. **OpenAI path** - used when OPENAI_API_KEY is set in the environment.
2. **Heuristic path** - a deterministic local fallback used when no key is
   configured, the API call fails, or quota is exhausted.

The heuristic detector analyses real linguistic signals (sentence-length
variance, lexical diversity, contraction rate, AI-typical phrasing) rather than
returning a random number. It is a rough indicator, not a verdict - see
`DETECTION_DISCLAIMER`.
"""

import json
import os
import re
import statistics
from typing import Dict, List, Optional

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

DETECTION_DISCLAIMER = (
    "AI-detection scores are probabilistic indicators, not proof of misconduct. "
    "Always review flagged work manually before acting on a result."
)

# Phrases that appear disproportionately in LLM-generated prose.
AI_MARKER_PHRASES = [
    "delve into", "it is important to note", "it is worth noting",
    "in conclusion", "furthermore", "moreover", "additionally",
    "a testament to", "plays a crucial role", "plays a vital role",
    "in today's world", "in the realm of", "navigate the complexities",
    "it's essential to", "comprehensive understanding", "multifaceted",
    "underscores the importance", "leverage", "robust framework",
]

CONTRACTIONS = [
    "don't", "doesn't", "didn't", "can't", "won't", "isn't", "aren't",
    "wasn't", "weren't", "i'm", "i've", "it's", "that's", "there's",
    "you're", "we're", "they're", "hasn't", "haven't", "wouldn't",
]


# =============================================================================
# OPENAI CLIENT
# =============================================================================
def _get_client():
    """Return an OpenAI client, or None if unavailable."""
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key or key.startswith("your_"):
        return None
    try:
        from openai import OpenAI

        return OpenAI(api_key=key)
    except Exception as exc:  # package missing or bad credentials
        print(f"[ai_service] OpenAI client unavailable: {exc}")
        return None


def _chat_json(prompt: str, system: str) -> Optional[dict]:
    """Ask OpenAI for a JSON object. Returns None if the call fails."""
    client = _get_client()
    if client is None:
        return None
    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        return json.loads(resp.choices[0].message.content)
    except Exception as exc:
        print(f"[ai_service] OpenAI call failed, using heuristic fallback: {exc}")
        return None


# =============================================================================
# TEXT ANALYSIS HELPERS
# =============================================================================
def _sentences(text: str) -> List[str]:
    parts = re.split(r"[.!?]+", text)
    return [p.strip() for p in parts if p.strip()]


def _words(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z']+", text.lower())


def analyse_text(text: str) -> Dict:
    """Compute the linguistic signals used by the heuristic detector."""
    words = _words(text)
    sentences = _sentences(text)
    word_count = len(words)

    if word_count == 0:
        return {
            "word_count": 0,
            "sentence_count": 0,
            "avg_sentence_length": 0.0,
            "sentence_length_stdev": 0.0,
            "lexical_diversity": 0.0,
            "contraction_rate": 0.0,
            "ai_phrase_hits": [],
        }

    lengths = [len(_words(s)) for s in sentences] or [word_count]
    avg_len = sum(lengths) / len(lengths)
    stdev = statistics.pstdev(lengths) if len(lengths) > 1 else 0.0

    lowered = text.lower()
    hits = [p for p in AI_MARKER_PHRASES if p in lowered]
    contractions = sum(lowered.count(c) for c in CONTRACTIONS)

    return {
        "word_count": word_count,
        "sentence_count": len(sentences),
        "avg_sentence_length": round(avg_len, 1),
        "sentence_length_stdev": round(stdev, 2),
        "lexical_diversity": round(len(set(words)) / word_count, 3),
        "contraction_rate": round(contractions / word_count * 100, 2),
        "ai_phrase_hits": hits,
    }


# =============================================================================
# AI CONTENT DETECTION
# =============================================================================
def _detect_heuristic(text: str) -> Dict:
    """
    Score AI likelihood from measurable signals.

    Human writing tends to be 'bursty': sentence lengths vary a lot, contractions
    appear, and vocabulary is uneven. LLM prose is smoother and more uniform.
    """
    m = analyse_text(text)

    if m["word_count"] < 20:
        return {
            "probability": 0,
            "confidence": "low",
            "signals": ["Text too short to analyse reliably"],
            "metrics": m,
            "method": "heuristic",
            "disclaimer": DETECTION_DISCLAIMER,
        }

    score = 0.0
    signals = []

    # 1. Sentence-length uniformity (burstiness). Low variation looks generated.
    if m["sentence_count"] >= 3:
        if m["sentence_length_stdev"] < 3:
            score += 30
            signals.append("Very uniform sentence lengths")
        elif m["sentence_length_stdev"] < 6:
            score += 15
            signals.append("Somewhat uniform sentence lengths")
        else:
            signals.append("Varied sentence lengths (human-like)")

    # 2. AI-typical phrasing.
    hits = len(m["ai_phrase_hits"])
    if hits >= 3:
        score += 25
        signals.append(f"Contains {hits} AI-typical phrases")
    elif hits > 0:
        score += hits * 8
        signals.append(f"Contains {hits} AI-typical phrase(s)")

    # 3. Contractions. Their absence in long text is a mild signal.
    if m["word_count"] > 100 and m["contraction_rate"] == 0:
        score += 15
        signals.append("No contractions used")
    elif m["contraction_rate"] > 0.5:
        score -= 10
        signals.append("Uses contractions (human-like)")

    # 4. Lexical diversity. Type-token ratio falls as text gets longer, so this
    #    signal is only meaningful past ~100 words - short samples score high
    #    regardless of author.
    ld = m["lexical_diversity"]
    if m["word_count"] > 100:
        if 0.40 <= ld <= 0.55:
            score += 15
            signals.append("Lexical diversity in the typical generated range")
        elif ld > 0.70:
            score -= 10
            signals.append("High lexical diversity (human-like)")

    # 5. Long, evenly-paced sentences throughout.
    if m["avg_sentence_length"] > 22 and m["sentence_length_stdev"] < 8:
        score += 10
        signals.append("Consistently long, evenly-paced sentences")

    probability = int(max(0, min(100, score)))
    confidence = "high" if m["word_count"] > 250 else "medium" if m["word_count"] > 80 else "low"

    return {
        "probability": probability,
        "confidence": confidence,
        "signals": signals,
        "metrics": m,
        "method": "heuristic",
        "disclaimer": DETECTION_DISCLAIMER,
    }


def detect_ai_content(text: str) -> Dict:
    """Estimate the likelihood that `text` was AI-generated."""
    if not text or not text.strip():
        return _detect_heuristic("")

    data = _chat_json(
        prompt=(
            "Assess whether the following student submission was written by an AI "
            "language model. Reply with JSON containing exactly these keys: "
            '"probability" (integer 0-100), "confidence" ("low"|"medium"|"high"), '
            'and "signals" (array of short strings explaining your reasoning).\n\n'
            f"Submission:\n{text[:4000]}"
        ),
        system=(
            "You are an expert in stylometry and AI-text detection. You are "
            "cautious and avoid false accusations. Respond only with JSON."
        ),
    )

    if data and "probability" in data:
        return {
            "probability": int(max(0, min(100, data.get("probability", 0)))),
            "confidence": data.get("confidence", "medium"),
            "signals": data.get("signals", []),
            "metrics": analyse_text(text),
            "method": "openai",
            "disclaimer": DETECTION_DISCLAIMER,
        }

    return _detect_heuristic(text)


# =============================================================================
# AUTO-GRADING
# =============================================================================
def _grade_heuristic(content: str, assignment_description: str, max_points: int) -> Dict:
    """Structural grading fallback based on measurable qualities of the answer."""
    m = analyse_text(content)
    wc = m["word_count"]

    if wc == 0:
        return {
            "score": 0,
            "feedback": "No content was submitted.",
            "breakdown": {},
            "method": "heuristic",
        }

    # Depth (0-40): rewards substantive length.
    if wc > 400:
        depth, depth_note = 40, "Comprehensive coverage of the topic."
    elif wc > 250:
        depth, depth_note = 34, "Detailed response with good development."
    elif wc > 150:
        depth, depth_note = 28, "Adequate detail, though some points could be expanded."
    elif wc > 80:
        depth, depth_note = 20, "Covers the basics but lacks depth."
    else:
        depth, depth_note = 12, "Response is brief; more development is needed."

    # Structure (0-25): paragraphing and sentence variety.
    structure = 12
    struct_notes = []
    if content.count("\n\n") >= 1 or m["sentence_count"] >= 6:
        structure += 7
        struct_notes.append("clear organisation")
    if m["sentence_length_stdev"] > 5:
        structure += 6
        struct_notes.append("good sentence variety")
    structure = min(25, structure)
    structure_note = (
        "Well structured with " + " and ".join(struct_notes) + "."
        if struct_notes
        else "Structure could be improved with clearer paragraphing."
    )

    # Evidence (0-20): examples, reasoning markers.
    lowered = content.lower()
    evidence = 6
    ev_notes = []
    if any(k in lowered for k in ["example", "for instance", "such as", "e.g."]):
        evidence += 8
        ev_notes.append("uses concrete examples")
    if any(k in lowered for k in ["because", "therefore", "however", "although"]):
        evidence += 6
        ev_notes.append("shows reasoning")
    evidence = min(20, evidence)
    evidence_note = (
        "Supported by " + " and ".join(ev_notes) + "."
        if ev_notes
        else "Add examples and explicit reasoning to strengthen your argument."
    )

    # Relevance (0-15): overlap with the assignment prompt.
    relevance = 8
    if assignment_description:
        prompt_words = {
            w for w in _words(assignment_description) if len(w) > 4
        }
        answer_words = set(_words(content))
        if prompt_words:
            overlap = len(prompt_words & answer_words) / len(prompt_words)
            relevance = int(6 + min(9, overlap * 18))
    relevance_note = (
        "Addresses the prompt directly."
        if relevance >= 12
        else "Tie your answer more explicitly to the assignment question."
    )

    total_pct = depth + structure + evidence + relevance  # out of 100
    score = round(max_points * total_pct / 100)

    feedback = " ".join([depth_note, structure_note, evidence_note, relevance_note])

    return {
        "score": score,
        "feedback": feedback,
        "breakdown": {
            "depth": f"{depth}/40",
            "structure": f"{structure}/25",
            "evidence": f"{evidence}/20",
            "relevance": f"{relevance}/15",
        },
        "method": "heuristic",
    }


def grade_submission(
    content: str, assignment_description: str = "", max_points: int = 100
) -> Dict:
    """Grade a submission, returning a score out of `max_points` plus feedback."""
    if not content or not content.strip():
        return _grade_heuristic("", assignment_description, max_points)

    data = _chat_json(
        prompt=(
            f"Grade this student submission out of {max_points} points.\n\n"
            f"Assignment: {assignment_description or 'Not provided'}\n\n"
            f"Submission:\n{content[:4000]}\n\n"
            'Reply with JSON containing exactly: "score" (integer 0-'
            f'{max_points}), "feedback" (2-4 sentences of specific, constructive '
            'guidance addressed to the student), and "breakdown" (object mapping '
            "criteria to short comments)."
        ),
        system=(
            "You are an experienced, fair educator. Give specific, actionable "
            "feedback that helps the student improve. Respond only with JSON."
        ),
    )

    if data and "score" in data:
        return {
            "score": int(max(0, min(max_points, data.get("score", 0)))),
            "feedback": data.get("feedback", ""),
            "breakdown": data.get("breakdown", {}),
            "method": "openai",
        }

    return _grade_heuristic(content, assignment_description, max_points)


# =============================================================================
# QUESTION GENERATION
# =============================================================================
DIFFICULTY_POINTS = {"easy": 5, "medium": 10, "hard": 15}


def _questions_heuristic(topic: str, difficulty: str, count: int) -> List[Dict]:
    """Template-based question generation used when OpenAI is unavailable."""
    points = DIFFICULTY_POINTS.get(difficulty, 10)

    templates = [
        {
            "q": "Which of the following best describes the primary purpose of {t}?",
            "options": [
                "To provide a systematic approach to problems in this domain",
                "To replace all existing methods entirely",
                "To serve purely theoretical interests",
                "To simplify unrelated processes",
            ],
            "answer": 0,
            "why": "{t} provides a systematic approach to problems within its domain.",
        },
        {
            "q": "Which is a foundational concept when studying {t}?",
            "options": [
                "Memorising terminology without context",
                "Understanding its underlying principles and how they apply",
                "Avoiding practical application",
                "Focusing only on historical background",
            ],
            "answer": 1,
            "why": "Foundational study of {t} centres on principles and their application.",
        },
        {
            "q": "What is a commonly cited advantage of applying {t}?",
            "options": [
                "It eliminates the need for evaluation",
                "It guarantees identical results in every context",
                "It improves efficiency and consistency of outcomes",
                "It removes the need for domain expertise",
            ],
            "answer": 2,
            "why": "{t} is generally adopted to improve efficiency and consistency.",
        },
        {
            "q": "Which is a recognised limitation of {t}?",
            "options": [
                "It has no limitations",
                "Results depend on context and input quality",
                "It can only be used once",
                "It requires no validation",
            ],
            "answer": 1,
            "why": "Like most methods, outcomes in {t} depend on context and input quality.",
        },
        {
            "q": "When evaluating work involving {t}, what matters most?",
            "options": [
                "The length of the output alone",
                "Whether conclusions are supported by evidence and reasoning",
                "How quickly it was produced",
                "The number of sources listed",
            ],
            "answer": 1,
            "why": "Sound evaluation of {t} depends on evidence and reasoning, not volume.",
        },
    ]

    out = []
    for i in range(min(count, len(templates))):
        t = templates[i]
        out.append(
            {
                "question": t["q"].format(t=topic),
                "options": t["options"],
                "correct_index": t["answer"],
                "correct_answer": t["options"][t["answer"]],
                "explanation": t["why"].format(t=topic),
                "points": points,
                "difficulty": difficulty,
            }
        )
    return out


def generate_questions(topic: str, difficulty: str = "medium", count: int = 5) -> Dict:
    """Generate multiple-choice questions on `topic`."""
    count = max(1, min(10, count))

    data = _chat_json(
        prompt=(
            f"Create {count} multiple-choice questions about '{topic}' at "
            f"{difficulty} difficulty for university students.\n\n"
            'Reply with JSON: {"questions": [{"question": str, "options": '
            '[4 strings], "correct_index": int 0-3, "explanation": str}]}'
        ),
        system=(
            "You are a university educator writing assessment items. Distractors "
            "must be plausible but clearly incorrect. Respond only with JSON."
        ),
    )

    if data and isinstance(data.get("questions"), list) and data["questions"]:
        points = DIFFICULTY_POINTS.get(difficulty, 10)
        questions = []
        for q in data["questions"][:count]:
            opts = q.get("options", [])
            idx = int(q.get("correct_index", 0))
            if len(opts) < 2:
                continue
            idx = max(0, min(len(opts) - 1, idx))
            questions.append(
                {
                    "question": q.get("question", ""),
                    "options": opts,
                    "correct_index": idx,
                    "correct_answer": opts[idx],
                    "explanation": q.get("explanation", ""),
                    "points": points,
                    "difficulty": difficulty,
                }
            )
        if questions:
            return {"questions": questions, "topic": topic,
                    "difficulty": difficulty, "method": "openai"}

    return {
        "questions": _questions_heuristic(topic, difficulty, count),
        "topic": topic,
        "difficulty": difficulty,
        "method": "heuristic",
    }


def ai_status() -> Dict:
    """Report whether the OpenAI path is currently available."""
    available = _get_client() is not None
    return {
        "openai_configured": available,
        "model": OPENAI_MODEL if available else None,
        "active_mode": "openai" if available else "heuristic",
        "note": (
            "Real OpenAI calls are in use."
            if available
            else "No OPENAI_API_KEY found - using local heuristic analysis."
        ),
    }
