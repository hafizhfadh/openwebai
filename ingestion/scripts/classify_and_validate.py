import re
import shutil
from pathlib import Path

PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    "phone": re.compile(r"\+?\d[\d\s\-]{8,}\d"),
    "credit_card": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
}

CLASSIFICATION_RULES = {
    "compliance": "confidential",
    "finance": "confidential",
    "engineering": "internal",
    "operations": "internal",
    "public": "public",
}

def detect_pii(text):
    findings = []
    for name, pattern in PII_PATTERNS.items():
        if pattern.search(text):
            findings.append(name)
    return findings


def classify_file(file_path: Path):
    domain = file_path.parts[-2]
    classification = CLASSIFICATION_RULES.get(domain, "internal")
    return classification


def process_file(src: Path, validated: Path, rejected: Path):
    text = src.read_text(errors="ignore")
    pii = detect_pii(text)
    classification = classify_file(src)

    if pii and classification != "regulated":
        print(f"[REJECT] {src.name} → PII detected: {pii}")
        shutil.move(src, rejected / src.name)
        return

    print(f"[OK] {src.name} → classification={classification}")
    shutil.move(src, validated / src.name)


def main():
    incoming = Path("data/staging/incoming")
    validated = Path("data/staging/validated")
    rejected = Path("data/staging/rejected")

    validated.mkdir(parents=True, exist_ok=True)
    rejected.mkdir(parents=True, exist_ok=True)

    for file in incoming.rglob("*"):
        if file.is_file():
            process_file(file, validated, rejected)


if __name__ == "__main__":
    main()
