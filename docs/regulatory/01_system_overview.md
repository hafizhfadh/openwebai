# Private LLM System Overview

This system provides a private, internal question-answering capability
using Retrieval-Augmented Generation (RAG).

The system does not train models on company data.
All responses are generated using approved documents retrieved at query time.

No external API calls are made during inference.
