import os
import argparse
import yaml
from pathlib import Path
from tqdm import tqdm

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredExcelLoader,
    TextLoader,
)
from langchain_community.vectorstores import Milvus
from langchain_community.embeddings import HuggingFaceEmbeddings


def load_yaml(path):
    with open(path, "r") as f:
        return yaml.safe_load(f)


def detect_loader(file_path):
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return PyPDFLoader(str(file_path))
    if suffix == ".docx":
        return Docx2txtLoader(str(file_path))
    if suffix in [".xlsx", ".xls"]:
        return UnstructuredExcelLoader(str(file_path))
    if suffix in [".md", ".txt"]:
        return TextLoader(str(file_path))
    return None


def main(args):
    chunk_cfg = load_yaml(args.chunking)
    meta_cfg = load_yaml(args.metadata)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_cfg["chunk_size"],
        chunk_overlap=chunk_cfg["chunk_overlap"],
        separators=chunk_cfg["separators"],
    )

    embeddings = HuggingFaceEmbeddings(
        model_name=os.environ.get(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        )
    )

    source_dir = Path(args.source).resolve()
    documents = []

    for file_path in tqdm(source_dir.rglob("*")):
        if not file_path.is_file():
            continue

        loader = detect_loader(file_path)
        if not loader:
            continue

        try:
            docs = loader.load()
        except Exception as e:
            print(f"[SKIP] {file_path}: {e}")
            continue

        relative = file_path.relative_to(source_dir)
        domain = relative.parts[0]

        domain_meta = meta_cfg["folder_mapping"].get(domain, {})
        base_meta = meta_cfg["defaults"]

        for d in docs:
            d.metadata.update({
                "source_file": str(relative),
                "domain": domain,
                **base_meta,
                **domain_meta,
            })

            d.metadata.update({
                "collection": args.collection,
                "classification": domain_meta.get("classification"),
                "owner": domain_meta.get("owner"),
            })

        documents.extend(docs)

    chunks = splitter.split_documents(documents)

    Milvus.from_documents(
        chunks,
        embedding=embeddings,
        collection_name=args.collection,
        connection_args={"uri": args.milvus},
        drop_old=args.drop,
    )

    print(f"[OK] Ingested {len(chunks)} chunks into '{args.collection}'")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, help="data/knowledge path")
    parser.add_argument("--milvus", required=True, help="Milvus URI")
    parser.add_argument("--collection", required=True)
    parser.add_argument("--chunking", default="ingestion/config/chunking.yaml")
    parser.add_argument("--metadata", default="ingestion/config/metadata.yaml")
    parser.add_argument("--drop", action="store_true", help="Drop existing collection")

    main(parser.parse_args())
