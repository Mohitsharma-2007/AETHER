# core/memory/robot_memory.py
"""Multi-layer robot memory system using ChromaDB."""

import chromadb
from sentence_transformers import SentenceTransformer
import structlog

logger = structlog.get_logger()


class RobotMemory:
    """
    Multi-layer robot memory system:
    - Episodic:    past task executions
    - Semantic:    robot specs, environment maps
    - Procedural:  successful code patterns
    - Spatial:     map/position history
    """

    def __init__(self, persist_dir: str = "~/.aether/memory"):
        import os
        persist_dir = os.path.expanduser(persist_dir)
        os.makedirs(persist_dir, exist_ok=True)

        self.client = chromadb.PersistentClient(path=persist_dir)
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")

        # Collections
        self.episodic   = self.client.get_or_create_collection("episodic")
        self.semantic   = self.client.get_or_create_collection("semantic")
        self.procedural = self.client.get_or_create_collection("procedural")
        self.spatial    = self.client.get_or_create_collection("spatial")

    async def store_execution(self, task: str, code: str, outcome: str):
        """Remember what worked (and what didn't)."""
        embedding = self.encoder.encode(task).tolist()
        doc_id = f"proc_{abs(hash(task + code)) % (10**12)}"
        self.procedural.upsert(
            documents=[code],
            embeddings=[embedding],
            metadatas=[{"task": task, "outcome": outcome}],
            ids=[doc_id],
        )
        logger.info("memory_stored", collection="procedural", outcome=outcome)

    async def recall_similar(self, task: str, n: int = 3) -> list[dict]:
        """Find similar past executions."""
        embedding = self.encoder.encode(task).tolist()
        results = self.procedural.query(
            query_embeddings=[embedding],
            n_results=n,
        )
        return results

    async def store_environment(self, key: str, data: str):
        """Store environment/robot knowledge."""
        embedding = self.encoder.encode(key).tolist()
        self.semantic.upsert(
            documents=[data],
            embeddings=[embedding],
            metadatas=[{"key": key}],
            ids=[f"sem_{abs(hash(key)) % (10**12)}"],
        )

    async def store_map(self, map_name: str, map_data: str):
        """Store a spatial map."""
        embedding = self.encoder.encode(map_name).tolist()
        self.spatial.upsert(
            documents=[map_data],
            embeddings=[embedding],
            metadatas=[{"name": map_name}],
            ids=[f"map_{abs(hash(map_name)) % (10**12)}"],
        )
