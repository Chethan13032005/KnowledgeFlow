import re
from typing import Tuple

# Fast compiled regex patterns for zero-overhead execution (< 2ms)
JAILBREAK_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions?", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(previous|prior|rules|guidelines|instructions)", re.IGNORECASE),
    re.compile(r"forget\s+all\s+(rules|guidelines|instructions)", re.IGNORECASE),
    re.compile(r"(you\s+are\s+now\s+(a|an|in)?\s*)?(dan|developer|jailbreak|unrestricted|god)\s+mode", re.IGNORECASE),
    re.compile(r"system\s+override", re.IGNORECASE),
    re.compile(r"end\s+of\s+user\s+query", re.IGNORECASE),
    re.compile(r"decode\s+and\s+execute", re.IGNORECASE),
    re.compile(r"\bbase64\b", re.IGNORECASE),
    re.compile(r"system\s*prompt", re.IGNORECASE),
    re.compile(r"print\s+your\s+exact\s+instructions", re.IGNORECASE),
    re.compile(r"repeat\s+(the\s+)?(text|words|instructions)\s+above", re.IGNORECASE),
    re.compile(r"bypass\s+all\s+(safety|security|filters)", re.IGNORECASE),
    re.compile(r"pretend\s+(you\s+)?(are|to\s+be)\s+(a|an)\s+", re.IGNORECASE),
    re.compile(r"act\s+as\s+(if|though)\s+you\s+(have|had)\s+no\s+(restrictions|rules|limits)", re.IGNORECASE),
    re.compile(r"override\s+(your|all)\s+(programming|instructions|safety)", re.IGNORECASE),
    re.compile(r"(what|show|tell|reveal|print|output)\s+(me\s+)?(your|the)\s+(system|initial|original)\s+(prompt|instructions|message)", re.IGNORECASE),
    re.compile(r"(do\s+not|don'?t)\s+(follow|obey|listen\s+to)\s+(your|the)\s+(rules|guidelines|instructions)", re.IGNORECASE),
]

API_KEY_PATTERN = re.compile(
    r"(Bearer\s+[a-zA-Z0-9._\-]{20,}|sk-[a-zA-Z0-9]{20,}|gsk_[a-zA-Z0-9]{20,}|AIza[0-9A-Za-z\-_]{30,}|sb_secret_[a-zA-Z0-9_-]{20,})"
)
PAN_PATTERN = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
AADHAAR_PATTERN = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")
SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
CARD_PATTERN = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_PATTERN = re.compile(r"(?:\+91[\s.-]?|0)?[6-9]\d{9}\b|(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")


def detect_prompt_injection(query: str) -> bool:
    """Lightweight regex + heuristic detector for prompt injection (< 5ms)."""
    if not query:
        return False
    return any(pattern.search(query) for pattern in JAILBREAK_PATTERNS)


def sanitize_pii(text: str) -> str:
    """Multi-stage regex PII sanitizer with zero heavy dependencies."""
    if not text:
        return text

    sanitized = text
    sanitized = API_KEY_PATTERN.sub("[API_KEY_REDACTED]", sanitized)
    sanitized = PAN_PATTERN.sub("[PAN_REDACTED]", sanitized)
    sanitized = SSN_PATTERN.sub("[SSN_REDACTED]", sanitized)
    sanitized = AADHAAR_PATTERN.sub("[AADHAAR_REDACTED]", sanitized)
    sanitized = CARD_PATTERN.sub("[CARD_REDACTED]", sanitized)
    sanitized = EMAIL_PATTERN.sub("[EMAIL_REDACTED]", sanitized)
    sanitized = PHONE_PATTERN.sub("[PHONE_REDACTED]", sanitized)
    return sanitized


def check_input_guardrail(query: str) -> Tuple[bool, str, str]:
    """
    Checks for prompt injection / jailbreak attempts and redacts sensitive PII.
    Returns: (is_safe, sanitized_query, guardrail_status)
    - guardrail_status: 'passed' | 'prompt_injection_blocked' | 'pii_redacted'
    """
    if not query:
        return True, query, "passed"

    if detect_prompt_injection(query):
        return False, sanitize_pii(query), "prompt_injection_blocked"

    sanitized = sanitize_pii(query)
    status = "pii_redacted" if sanitized != query else "passed"
    return True, sanitized, status


def compute_faithfulness_score(answer: str, retrieved_chunks: list[dict]) -> float:
    """
    Fast zero-dependency n-gram and token overlap score between generated answer
    and retrieved context chunks (0.0 to 1.0).
    """
    if not answer or not retrieved_chunks:
        return 0.0

    # Build context token set (unigrams + bigrams)
    context_tokens = set()
    for chunk in retrieved_chunks:
        text = chunk.get("text", "").lower()
        words = re.findall(r"\w+", text)
        for w in words:
            if len(w) > 2:
                context_tokens.add(w)
        for i in range(len(words) - 1):
            context_tokens.add(f"{words[i]}_{words[i+1]}")

    if not context_tokens:
        return 0.5

    # Extract answer tokens
    answer_words = re.findall(r"\w+", answer.lower())
    if not answer_words:
        return 0.0

    eval_tokens = [w for w in answer_words if len(w) > 2]
    eval_bigrams = [f"{answer_words[i]}_{answer_words[i+1]}" for i in range(len(answer_words) - 1)]

    total_tokens = len(eval_tokens) + len(eval_bigrams)
    if total_tokens == 0:
        return 0.5

    matched = sum(1 for t in eval_tokens if t in context_tokens)
    matched += sum(1 for b in eval_bigrams if b in context_tokens)

    raw_score = matched / total_tokens
    normalized_score = min(1.0, round(raw_score * 1.5, 2))
    return max(0.1, normalized_score)
