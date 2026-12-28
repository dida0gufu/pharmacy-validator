import os
import subprocess
from dataclasses import dataclass
from typing import List, Optional

DEFAULT_BINARY_CANDIDATES = [
    "/content/pharmacy_validator/pharmacy_validator",
    "/content/pharmacy_validator",
]

@dataclass
class ValidationResult:
    ok: bool
    status: str
    raw_output: str
    parsed_line: str
    stderr: str
    payload: str

def resolve_binary(custom_path: Optional[str] = None) -> str:
    if custom_path and os.path.isfile(custom_path) and os.access(custom_path, os.X_OK):
        return custom_path
    for path in DEFAULT_BINARY_CANDIDATES:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise FileNotFoundError(
        "Binary 'pharmacy_validator' hin argamne. Dura gcc compile cell sana run godhi."
    )

def run_validator_engine(
    age: float,
    weight: float,
    symptom: str,
    max_dose: float,
    rules: List[str] | str,
    binary_path: Optional[str] = None,
    timeout_sec: int = 15,
) -> ValidationResult:
    bin_path = resolve_binary(binary_path)

    if isinstance(rules, str):
        rule_list = [r.strip() for r in rules.splitlines() if r.strip()]
    else:
        rule_list = [r.strip() for r in rules if r and r.strip()]

    if not rule_list:
        return ValidationResult(
            ok=False,
            status="EMPTY_RULE",
            raw_output="",
            parsed_line="",
            stderr="Rule box is empty.",
            payload="",
        )

    clean_symptom = (symptom or "").strip().lower()
    rule_lines = "\n".join(rule_list)
    payload = (
        f"{age}\n"
        f"{weight}\n"
        f"{clean_symptom}\n"
        f"{max_dose}\n"
        f"{rule_lines}\n"
        "exit\n"
    )

    try:
        proc = subprocess.run(
            [bin_path],
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
        )
    except subprocess.TimeoutExpired:
        return ValidationResult(
            ok=False,
            status="TIMEOUT",
            raw_output="",
            parsed_line="",
            stderr=f"Engine timed out after {timeout_sec}s.",
            payload=payload,
        )

    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()

    result_lines = [
        line.strip()
        for line in stdout.splitlines()
        if "[VALID & SAFE]" in line or "[REJECTED]" in line
    ]
    parsed_line = result_lines[-1] if result_lines else ""

    if "[VALID & SAFE]" in parsed_line:
        status = "VALID & SAFE"
        ok = True
    elif "[REJECTED]" in parsed_line:
        status = "REJECTED"
        ok = False
    elif proc.returncode != 0:
        status = f"EXIT_{proc.returncode}"
        ok = False
    else:
        status = "CHECK_OUTPUT"
        ok = bool(stdout)

    return ValidationResult(
        ok=ok,
        status=status,
        raw_output=stdout,
        parsed_line=parsed_line,
        stderr=stderr,
        payload=payload,
    )
