# A policy assistant for employees

## Self-assessment

Pending personal ratings for LLM, deep learning, AI and ML. Use A for independent coding, B for coding with supervision and C for little or no understanding.

## How would the chatbot work?

An employee asks “Who approves temporary production access?” The answer may vary by team. I would build a read-only assistant that cites current policy documents. The model can explain an approval process but cannot grant access.

```mermaid
flowchart TD
    A[Approved policies] --> B[Split by section and retain permissions]
    B --> C[Embed and store sections]
    D[Employee question] --> E[Verify identity and resolve groups]
    E --> F[Embed question and search allowed sections]
    C --> F
    F --> G{Enough current evidence?}
    G -->|Yes| H[Generate answer with section references]
    G -->|No| I[Ask for clarification or refer to policy owner]
    H --> J[Check citations and display answer]
```

**Ingestion.** Record each section's document ID, version, expiry and allowed groups. Embed the heading with the text so a short paragraph retains context. Retire obsolete versions and refresh permissions when the source changes.

**Request.** A chat UI sends the question to a FastAPI backend. The backend verifies the session and obtains group membership from a trusted directory. It uses the same embedding model as ingestion and restricts the database query to active sections the caller can read. Missing access information means no retrieval. Conversation history is scoped to the user and session. Recheck access before reusing past sources.

**Generation.** Pass only relevant excerpts into the prompt. Treat document text as untrusted data. A sentence inside a PDF asking the model to reveal other policies must never change the permissions enforced by the backend. Limit response citations to retrieved IDs. A valid ID alone cannot prove that a claim is supported. Review sample answers against the actual paragraphs.

**Evaluation.** Ask the same question as an engineer and a contractor. Put a unique phrase in a restricted test document and check retrieved IDs, responses and citations for leakage. Repeat after revoking access. Also test outdated policies, malicious instructions and unanswerable questions. Track retrieval recall, citation support, latency and abstentions. Log request IDs and decisions without storing raw private conversations.

## Why PostgreSQL with pgvector?

A vector database stores numerical representations called embeddings and searches for nearby vectors. For example, “temporary production access” and “time-limited live system privileges” can be close even with little word overlap. Similarity estimates relevance. Permissions still come from explicit rules.

Assume 10,000 policy sections, modest traffic and an existing PostgreSQL instance. I would use pgvector because the text, permissions, versions and embeddings can be queried together. An exact cosine-distance search gives a useful baseline. The following sketch assumes a current group list supplied by the backend and a table of section grants.

```sql
SELECT s.id, s.body, s.version
FROM sections AS s
WHERE s.active AND (s.expires_at IS NULL OR s.expires_at > CURRENT_TIMESTAMP)
  AND EXISTS (SELECT 1 FROM grants AS g
              WHERE g.section_id = s.id AND g.group_id = ANY($2))
ORDER BY s.embedding <=> $1
LIMIT 5;
```

Exact search takes more work as the eligible collection grows. If latency becomes a problem, benchmark an approximate HNSW index against the exact results, including users with narrow permissions. Measure how many of the exact top five survive. Filtering approximate results can yield too few matches. For a large workload that needs independent scaling, I would also benchmark a dedicated vector service and include the cost of synchronizing permissions. For exact policy codes I would combine keyword and vector retrieval.

## References

- [pgvector documentation](https://github.com/pgvector/pgvector) covers distance operators, indexes and filtering.
- [OWASP prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) discusses indirect injection and least privilege.
- [Retrieval-Augmented Generation, Lewis et al.](https://arxiv.org/abs/2005.11401) describes combining retrieval and generation.
