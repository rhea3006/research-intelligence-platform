from api.database import semantic_chunk_search
from clients.embedding_client import generate_embedding


DEFAULT_MIN_SIMILARITY = 0.45
RETRIEVAL_CANDIDATE_MULTIPLIER = 4


def retrieve_chunks(
    query: str,
    limit: int = 5,
    arxiv_id: str | None = None,
    min_similarity: float = DEFAULT_MIN_SIMILARITY,
):
    """
    Retrieve semantically relevant paper chunks.

    Retrieves a larger candidate pool first, then applies
    the similarity threshold and returns the requested number.
    """

    query_embedding = generate_embedding(query)

    candidate_limit = limit * RETRIEVAL_CANDIDATE_MULTIPLIER

    results = semantic_chunk_search(
        query_embedding=query_embedding,
        limit=candidate_limit,
        arxiv_id=arxiv_id,
    )

    results = [
        row
        for row in results
        if float(row[6]) >= min_similarity
    ]

    results = results[:limit]

    return [
        {
            "chunk_id": row[0],
            "arxiv_id": row[1],
            "chunk_index": row[2],
            "section_chunk_index": row[3],
            "section": row[4],
            "text": row[5],
            "similarity": float(row[6]),
        }
        for row in results
    ]