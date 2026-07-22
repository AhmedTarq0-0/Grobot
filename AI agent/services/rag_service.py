import os
import json
from typing import List, Dict, Any, Optional
from vector_store.chroma_db import ChromaCampaignDB
from vector_store.embedding import GeminiEmbedder
from services.ranking import PerformanceRanker

class RAGCampaignService:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.parsed_json_path = os.path.join(self.base_dir, "data", "parsed_campaigns.json")
        self.db = ChromaCampaignDB()
        self.embedder = GeminiEmbedder()
        self.ranker = PerformanceRanker(alpha=0.6)
        self._all_campaigns_cache = None

    def _load_all_campaigns(self) -> List[Dict[str, Any]]:
        """Loads full campaign steps and sequences from parsed_campaigns.json."""
        if self._all_campaigns_cache is not None:
            return self._all_campaigns_cache

        if not os.path.exists(self.parsed_json_path):
            return []

        try:
            with open(self.parsed_json_path, 'r', encoding='utf-8') as f:
                self._all_campaigns_cache = json.load(f)
            return self._all_campaigns_cache
        except Exception as e:
            print(f"Error loading full campaigns details: {e}")
            return []

    def get_campaign_by_id(self, camp_id: str) -> Optional[Dict[str, Any]]:
        """Extracts index from campaign ID (e.g. camp_3 -> index 3) and retrieves the full campaign."""
        all_camps = self._load_all_campaigns()
        try:
            # ID format: camp_X
            idx = int(camp_id.split('_')[1])
            if 0 <= idx < len(all_camps):
                return all_camps[idx]
        except (IndexError, ValueError):
            pass
        return None

    def retrieve_relevant_campaigns(self, goal: str, target_audience: str, industry: str, campaign_type: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Executes semantic search & re-ranking to return the most relevant successful campaigns.
        Returns a list of full campaigns with their steps and metrics.
        """
        # Create rich query text
        query_text = f"Goal: {goal} | Target Audience: {target_audience} | Industry: {industry}"
        
        # Embed query text
        query_vector = self.embedder.embed_text(query_text)
        
        # Retrieve candidates from ChromaDB (retrieve more than limit to allow re-ranking)
        candidates = self.db.query_campaigns(
            query_embedding=query_vector,
            limit=min(20, self.db.get_campaign_count()),
            campaign_type=campaign_type
        )
        
        # Re-rank using metrics (Reply Rate, Acceptance Rate)
        ranked_candidates = self.ranker.re_rank(candidates)
        
        # Take top K campaigns
        top_candidates = ranked_candidates[:limit]
        
        # Load full campaign details for each candidate
        results = []
        for cand in top_candidates:
            camp_id = cand["id"]
            full_camp = self.get_campaign_by_id(camp_id)
            if full_camp:
                # Merge ranking metrics for UI display
                full_camp["semantic_similarity"] = cand.get("semantic_similarity", 0.0)
                full_camp["final_rank_score"] = cand.get("final_rank_score", 0.0)
                results.append(full_camp)
                
        return results

if __name__ == "__main__":
    service = RAGCampaignService()
    # Test query
    results = service.retrieve_relevant_campaigns(
        goal="Book demo calls for accounting software",
        target_audience="CFOs, Finance Directors",
        industry="Accounting & Finance",
        campaign_type="Simple",
        limit=2
    )
    print(f"Retrieved {len(results)} relevant campaigns.")
    for r in results:
        print(f"Name: {r.get('name')}, Reply Rate: {r.get('reply_rate')}%, Rank Score: {r.get('final_rank_score')}")
