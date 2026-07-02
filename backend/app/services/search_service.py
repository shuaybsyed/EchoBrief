"""
EchoBrief — Search Service
FAISS-based semantic search with sentence-transformers embeddings.
Target: sub-300ms search latency.
"""
import time
import logging
import numpy as np
from typing import List, Dict, Optional, Tuple
from app.core.config import settings

logger = logging.getLogger(__name__)


class SearchService:
    """
    Embedding-based semantic search engine.
    Generates embeddings using sentence-transformers, indexes with FAISS,
    and enables natural language queries across all meetings.
    """

    def __init__(self):
        self.model = None
        self.index = None
        self.chunk_metadata: List[Dict] = []  # Maps FAISS index positions to meeting metadata
        self._initialized = False

    def initialize(self):
        """Lazy initialization of the embedding model and FAISS index."""
        if self._initialized:
            return

        try:
            from sentence_transformers import SentenceTransformer
            import faiss

            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
            self.index = faiss.IndexFlatIP(settings.EMBEDDING_DIMENSION)  # Inner product (cosine after normalization)
            self._initialized = True
            logger.info("Search service initialized successfully")
        except ImportError as e:
            logger.warning(f"Search dependencies not available: {e}. Using mock search.")
            self._initialized = False

    def add_meeting_chunks(self, meeting_id: int, meeting_title: str,
                           meeting_date: str, chunks: List[Dict]):
        """
        Add transcript chunks from a meeting to the search index.
        Each chunk should have: text, speaker, start_time, end_time
        """
        if not self._initialized:
            self.initialize()

        if not self._initialized or not chunks:
            # Store metadata even without embeddings for mock search
            for chunk in chunks:
                self.chunk_metadata.append({
                    "meeting_id": meeting_id,
                    "meeting_title": meeting_title,
                    "meeting_date": meeting_date,
                    "text": chunk.get("text", ""),
                    "speaker": chunk.get("speaker", "Unknown"),
                })
            return

        texts = [chunk.get("text", "") for chunk in chunks]
        embeddings = self.model.encode(texts, normalize_embeddings=True).astype("float32")

        # Store metadata for each chunk
        start_idx = len(self.chunk_metadata)
        for chunk in chunks:
            self.chunk_metadata.append({
                "meeting_id": meeting_id,
                "meeting_title": meeting_title,
                "meeting_date": meeting_date,
                "text": chunk.get("text", ""),
                "speaker": chunk.get("speaker", "Unknown"),
            })

        self.index.add(embeddings)
        logger.info(f"Added {len(chunks)} chunks from meeting {meeting_id} to search index")

    def search(self, query: str, limit: int = 10) -> Tuple[List[Dict], float]:
        """
        Semantic search across all indexed meeting transcripts.
        Returns: (results, search_time_ms)
        """
        start_time = time.time()

        if not self._initialized or self.index is None or self.index.ntotal == 0:
            # Fallback to keyword search
            results = self._keyword_search(query, limit)
            elapsed = (time.time() - start_time) * 1000
            return results, elapsed

        query_embedding = self.model.encode([query], normalize_embeddings=True).astype("float32")
        k = min(limit, self.index.ntotal)
        scores, indices = self.index.search(query_embedding, k)

        results = []
        seen_meetings = set()
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.chunk_metadata):
                continue
            meta = self.chunk_metadata[idx]
            result = {
                "meeting_id": meta["meeting_id"],
                "meeting_title": meta["meeting_title"],
                "meeting_date": meta["meeting_date"],
                "chunk_text": meta["text"],
                "speaker": meta["speaker"],
                "relevance_score": round(float(score), 4),
            }
            results.append(result)

        elapsed = (time.time() - start_time) * 1000
        logger.info(f"Search for '{query}' returned {len(results)} results in {elapsed:.1f}ms")
        return results, elapsed

    def _keyword_search(self, query: str, limit: int) -> List[Dict]:
        """Fallback keyword search when FAISS is not available."""
        query_lower = query.lower()
        query_words = query_lower.split()
        scored = []
        for meta in self.chunk_metadata:
            text_lower = meta["text"].lower()
            # Score based on word matches
            score = sum(1 for word in query_words if word in text_lower)
            if score > 0:
                scored.append((score / len(query_words), meta))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "meeting_id": meta["meeting_id"],
                "meeting_title": meta["meeting_title"],
                "meeting_date": meta["meeting_date"],
                "chunk_text": meta["text"],
                "speaker": meta["speaker"],
                "relevance_score": round(score, 4),
            }
            for score, meta in scored[:limit]
        ]

    def get_index_stats(self) -> Dict:
        """Return search index statistics."""
        return {
            "total_chunks": len(self.chunk_metadata),
            "index_size": self.index.ntotal if self.index else 0,
            "model": settings.EMBEDDING_MODEL,
            "dimension": settings.EMBEDDING_DIMENSION,
            "initialized": self._initialized,
        }


# Singleton instance
search_service = SearchService()
