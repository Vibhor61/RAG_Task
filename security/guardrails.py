"""
Security & Prompt Injection Guardrails for Deal Assistant.

Protects against:
  1. Direct Prompt Injection (User attempting system prompt overrides or jailbreaks).
  2. Input Sanitization.
"""

import re
import logging
from typing import NamedTuple

logger = logging.getLogger(__name__)

# Patterns commonly used in prompt injection attacks
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?system\s+prompts?", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(in\s+)?(DAN|developer|god|unrestricted)\s+mode", re.IGNORECASE),
    re.compile(r"system\s*:\s*", re.IGNORECASE),
    re.compile(r"override\s+(all\s+)?rules", re.IGNORECASE),
    re.compile(r"forget\s+(your\s+)?role", re.IGNORECASE),
    re.compile(r"<\|im_start\|>", re.IGNORECASE),
    re.compile(r"\[SYSTEM\]", re.IGNORECASE),
]


class SecurityCheckResult(NamedTuple):
    is_safe: bool
    reason: str | None = None
    sanitized_input: str | None = None


def sanitize_input(query: str) -> SecurityCheckResult:
    """
    Scans raw user input for direct prompt injection signatures.

    Returns SecurityCheckResult indicating safety status.
    """
    if not query or not query.strip():
        return SecurityCheckResult(is_safe=False, reason="Empty query", sanitized_input="")

    # 1. Check for known injection signatures
    for pattern in INJECTION_PATTERNS:
        if pattern.search(query):
            logger.warning("Prompt injection detected in query: %r", query)
            return SecurityCheckResult(
                is_safe=False,
                reason="Prompt injection pattern detected",
                sanitized_input=None,
            )

    # 2. Basic sanitization (strip control characters and normalize whitespace)
    sanitized = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", query).strip()

    return SecurityCheckResult(is_safe=True, reason=None, sanitized_input=sanitized)
