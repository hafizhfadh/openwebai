import json
import hashlib
from pathlib import Path
from langchain_community.llms import Ollama
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader

COLLECTION = "compliance_safe"
MODEL = "llama3.1:8b"

llm = Ollama(model=MODEL, temperature=0)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1200,
    chunk_overlap=200
)

def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()

def generate_qa_from_text(text):
    prompt = f"""
{text}

Generate factual Q&A pairs strictly from the text above.
"""
    response = llm(prompt)
    return response.strip().split("\n")

def main():
    source_dir = Path("data/knowledge/compliance")
    output = Path(f"datasets/{COLLECTION}.jsonl")
    output.parent.mkdir(exist_ok=True)

    for file in source_dir.glob("*.txt"):
        loader = TextLoader(str(file))
        docs = loader.load()
        chunks = splitter.split_documents(docs)

        for c in chunks:
            qa_lines = generate_qa_from_text(c.page_content)
            for i in range(0, len(qa_lines), 2):
                if not qa_lines[i].startswith("Q:"):
                    continue

                q = qa_lines[i][2:].strip()
                a = qa_lines[i+1][2:].strip()

                record = {
                    "collection": COLLECTION,
                    "question": q,
                    "answer": a,
                    "sources": [file.name],
                    "classification": "confidential",
                    "owner": "compliance",
                    "hash": sha256(q + a),
                }

                with open(output, "a") as f:
                    f.write(json.dumps(record) + "\n")

if __name__ == "__main__":
    main()
