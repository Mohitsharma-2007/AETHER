"""Tests for the ChromaDB memory system."""

import pytest
from unittest.mock import MagicMock, patch, AsyncMock


class TestRobotMemory:
    """Test the multi-layer robot memory system."""

    def test_memory_module_imports(self):
        """Verify the memory module can be imported."""
        from core.memory import robot_memory
        assert hasattr(robot_memory, "RobotMemory")

    def test_robot_memory_has_store_method(self):
        """RobotMemory should have store_execution method."""
        from core.memory.robot_memory import RobotMemory
        assert hasattr(RobotMemory, "store_execution")

    def test_robot_memory_has_recall_method(self):
        """RobotMemory should have recall_similar method."""
        from core.memory.robot_memory import RobotMemory
        assert hasattr(RobotMemory, "recall_similar")

    @pytest.mark.asyncio
    async def test_store_and_recall_with_mock(self):
        """Test store -> recall flow with mocked ChromaDB and SentenceTransformer."""
        with patch("core.memory.robot_memory.chromadb") as mock_chroma, \
             patch("core.memory.robot_memory.SentenceTransformer") as mock_st:

            # Mock the encoder
            mock_encoder = MagicMock()
            mock_encoder.encode = MagicMock(return_value=MagicMock(tolist=MagicMock(return_value=[0.1] * 384)))
            mock_st.return_value = mock_encoder

            # Mock ChromaDB collections
            mock_collection = MagicMock()
            mock_collection.upsert = MagicMock()
            mock_collection.query = MagicMock(return_value={
                "documents": [["print('hello')"]],
                "metadatas": [[{"task": "say hello", "outcome": "success"}]],
                "distances": [[0.05]],
            })

            mock_client = MagicMock()
            mock_client.get_or_create_collection = MagicMock(return_value=mock_collection)
            mock_chroma.PersistentClient = MagicMock(return_value=mock_client)

            from core.memory.robot_memory import RobotMemory

            mem = RobotMemory(persist_dir="/tmp/aether_test_mem")

            # Store
            await mem.store_execution("say hello", "print('hello')", "success")
            mock_collection.upsert.assert_called_once()

            # Recall
            results = await mem.recall_similar("greet the user", n=1)
            mock_collection.query.assert_called_once()
            assert len(results) > 0

    def test_memory_collections_created(self):
        """Verify all 4 memory collections are set up."""
        with patch("core.memory.robot_memory.chromadb") as mock_chroma, \
             patch("core.memory.robot_memory.SentenceTransformer") as mock_st:

            mock_st.return_value = MagicMock()
            mock_client = MagicMock()
            mock_client.get_or_create_collection = MagicMock(return_value=MagicMock())
            mock_chroma.PersistentClient = MagicMock(return_value=mock_client)

            from core.memory.robot_memory import RobotMemory
            mem = RobotMemory(persist_dir="/tmp/aether_test_mem2")

            # Should create 4 collections
            calls = mock_client.get_or_create_collection.call_args_list
            collection_names = [c[0][0] for c in calls]
            assert "episodic" in collection_names
            assert "semantic" in collection_names
            assert "procedural" in collection_names
            assert "spatial" in collection_names
