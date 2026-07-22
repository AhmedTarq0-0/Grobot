import os
import chromadb
from typing import List, Dict, Any, Optional

class ChromaCampaignDB:
    def __init__(self, db_path: str = None):
        if db_path is None:
            # Default path relative to project root
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "data", "embeddings")
            
        os.makedirs(db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection(
            name="outbound_campaigns",
            metadata={"hnsw:space": "cosine"} # Use cosine similarity
        )

    def add_campaigns(self, ids: List[str], embeddings: List[List[float]], metadatas: List[Dict[str, Any]], documents: List[str]):
        """Adds a batch of campaigns to the vector store."""
        if not ids:
            return
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents
        )

    def query_campaigns(self, query_embedding: List[float], limit: int = 5, campaign_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Queries the vector store for similar campaigns with optional filters."""
        where_filter = {}
        if campaign_type:
            where_filter["type"] = campaign_type

        # If where_filter is empty, pass None
        where = where_filter if where_filter else None

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where=where
        )

        # Re-format output
        campaigns = []
        if results and results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                campaigns.append({
                    "id": results["ids"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else 0.0,
                    "metadata": results["metadatas"][0][i],
                    "document": results["documents"][0][i]
                })
        return campaigns

    def get_campaign_count(self) -> int:
        return self.collection.count()

    def clear_all(self):
        """Clears all records from the collection."""
        self.client.delete_collection(name="outbound_campaigns")
        self.collection = self.client.get_or_create_collection(
            name="outbound_campaigns",
            metadata={"hnsw:space": "cosine"}
        )

if __name__ == "__main__":
    db = ChromaCampaignDB()
    print(f"Current database item count: {db.get_campaign_count()}")
