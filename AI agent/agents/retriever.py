import os
from typing import List, Dict, Any, Optional
from services.rag_service import RAGCampaignService

class RetrieverAgent:
    def __init__(self):
        self.rag_service = RAGCampaignService()

    def run(self, goal: str, target_audience: str, industry: str, campaign_type: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        """Queries ChromaDB and performance-ranks the matching campaign templates."""
        print(f"[Retriever Agent] Querying similar campaigns for Goal: '{goal}', Type: {campaign_type}...")
        return self.rag_service.retrieve_relevant_campaigns(
            goal=goal,
            target_audience=target_audience,
            industry=industry,
            campaign_type=campaign_type,
            limit=limit
        )

if __name__ == "__main__":
    retriever = RetrieverAgent()
    res = retriever.run("Book meetings", "SaaS CFOs", "SaaS", "Simple")
    print(f"Retrieved {len(res)} campaigns.")
