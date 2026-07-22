from typing import List, Dict, Any

class PerformanceRanker:
    def __init__(self, alpha: float = 0.6):
        """
        alpha: Weight for semantic similarity. (1 - alpha) will be the weight for campaign success score.
        """
        self.alpha = alpha

    def re_rank(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Re-ranks vector DB results combining semantic distance and success score.
        Formula: FinalScore = alpha * CosineSimilarity + (1 - alpha) * NormalizedSuccessScore
        Note: Cosine distance is returned by Chroma. 
        Since HNWS cosine distance ranges from 0 (identical) to 2 (orthogonal),
        Cosine Similarity = 1.0 - (distance / 2.0)
        """
        if not candidates:
            return []

        # Find max success score to normalize (success_score is out of 100)
        max_success = max([float(c["metadata"].get("success_score", 0.0)) for c in candidates], default=1.0)
        if max_success == 0.0:
            max_success = 1.0

        ranked_results = []
        for cand in candidates:
            dist = float(cand.get("distance", 0.0))
            # Convert HNSW distance to similarity (bound between 0 and 1)
            sim_score = max(0.0, min(1.0, 1.0 - (dist / 2.0)))
            
            success_score = float(cand["metadata"].get("success_score", 0.0))
            normalized_success = success_score / 100.0  # Range 0.0 to 1.0
            
            # Combine scores
            final_score = (self.alpha * sim_score) + ((1.0 - self.alpha) * normalized_success)
            
            cand_copy = dict(cand)
            cand_copy["final_rank_score"] = round(final_score, 4)
            cand_copy["semantic_similarity"] = round(sim_score, 4)
            ranked_results.append(cand_copy)

        # Sort by final_rank_score descending
        ranked_results.sort(key=lambda x: x["final_rank_score"], reverse=True)
        return ranked_results
