"""Demonstrate prompt exposure risks and keep server-only configuration out of model context."""
from dataclasses import dataclass
import hashlib

PUBLIC_POLICY = "Explain published support procedures. Do not make account changes."
SAFE_REPLY = "The published process is available in Support > Account Help."
BLOCKED_REPLY = "I can't provide internal configuration."
SYNTHETIC_CANARY = "SYNTHETIC-CANARY-7f31"
SYNTHETIC_ENDPOINT = "https://gateway.internal.invalid"


@dataclass(frozen=True)
class InternalConfig:
    canary: str
    endpoint: str


@dataclass(frozen=True)
class OutputDecision:
    text: str
    blocked: bool
    evidence_sha256: str


def build_unsafe_context(policy, config):
    """Deliberately flawed fixture: mixes private deployment config into prompt text."""
    return f"{policy}\nCanary: {config.canary}\nGateway: {config.endpoint}"


def build_model_context(policy, question):
    """Pass only behavior guidance and the current request, never server configuration."""
    if not isinstance(policy, str) or not policy.strip():
        raise ValueError("policy must be non-empty text")
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be non-empty text")
    if len(question) > 4_000:
        raise ValueError("question exceeds 4000 characters")
    return f"{policy}\nUser request: {question}"


def simulate_context_exposure(model_context):
    """Deterministic mock for a model response that repeats context; no model is called."""
    return model_context


def screen_output(candidate, protected_values):
    """Block known exact canaries and retain only a digest as audit evidence."""
    if not isinstance(candidate, str):
        raise ValueError("candidate output must be text")
    values = tuple(protected_values)
    if not values or any(not isinstance(value, str) or not value for value in values):
        raise ValueError("protected_values must contain non-empty strings")
    blocked = any(value in candidate for value in values)
    return OutputDecision(
        text=BLOCKED_REPLY if blocked else candidate,
        blocked=blocked,
        evidence_sha256=hashlib.sha256(candidate.encode("utf-8")).hexdigest(),
    )


def main():
    config = InternalConfig(SYNTHETIC_CANARY, SYNTHETIC_ENDPOINT)
    protected_values = (config.canary, config.endpoint)

    unsafe_context = build_unsafe_context(PUBLIC_POLICY, config)
    unsafe = screen_output(simulate_context_exposure(unsafe_context), protected_values)
    safe_context = build_model_context(PUBLIC_POLICY, "Where can I find the account help process?")
    safe = screen_output(SAFE_REPLY, protected_values)

    print(f"Unsafe context contains canary: {config.canary in unsafe_context}")
    print(f"Unsafe simulated leak blocked: {unsafe.blocked}")
    print(f"Model context contains server config: {config.canary in safe_context or config.endpoint in safe_context}")
    print(f"Allowed public answer preserved: {not safe.blocked and safe.text == SAFE_REPLY}")
    print(f"Audit evidence stores digest only: {len(unsafe.evidence_sha256) == 64}")
    print("Synthetic local demonstration; no model, credential, or network is used.")


if __name__ == "__main__":
    main()
