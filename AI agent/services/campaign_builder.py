import os
import json
import time
from typing import Dict, Any, List, Optional
from agents.planner import PlannerAgent
from agents.retriever import RetrieverAgent
from agents.analyzer import AnalyzerAgent
from agents.generator import GeneratorAgent
from agents.evaluator import EvaluatorAgent

class CampaignBuilderService:
    def __init__(self):
        self.planner = PlannerAgent()
        self.retriever = RetrieverAgent()
        self.analyzer = AnalyzerAgent()
        self.generator = GeneratorAgent()
        self.evaluator = EvaluatorAgent()
        
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.output_dir = os.path.join(self.base_dir, "output")
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_full_campaign(self, campaign_type: str, goal: str, target_audience: str, industry: str, offer: str, tone: str, notes: str) -> Dict[str, Any]:
        """Runs the entire 7-layer multi-agent generation and validation sequence."""
        print(f"\n--- [Campaign Builder] Launching Generation Job ---")
        print(f"Goal: {goal} | Type: {campaign_type} | Audience: {target_audience}\n")

        # 1. Retrieval
        retrieved_camps = self.retriever.run(
            goal=goal,
            target_audience=target_audience,
            industry=industry,
            campaign_type=campaign_type,
            limit=3
        )

        # 2. Performance Analysis
        analysis_report = self.analyzer.run(
            goal=goal,
            target_audience=target_audience,
            offer=offer,
            tone=tone,
            retrieved_examples=retrieved_camps
        )
        print("\n[Campaign Builder] Performance Analysis Guidelines compiled successfully.")
        
        # Pacing to respect 5 RPM limit
        time.sleep(12)

        # 3. Sequence Planning
        planned_skeleton = self.planner.run(
            campaign_type=campaign_type,
            goal=goal,
            target_audience=target_audience,
            industry=industry,
            offer=offer,
            tone=tone,
            notes=notes,
            retrieved_examples=retrieved_camps
        )
        print("\n[Campaign Builder] Campaign step sequence planned.")
        
        # Pacing to respect 5 RPM limit
        time.sleep(12)

        # 4. & 5. Copywriting and Quality Evaluation Loop
        attempts = 3
        current_campaign = None
        validation_feedback = ""
        
        for attempt in range(1, attempts + 1):
            print(f"\n[Campaign Builder] Generator Attempt {attempt}/{attempts}...")
            
            # Combine standard guidelines with validation feedback if retry
            current_instructions = analysis_report
            if validation_feedback:
                current_instructions += f"\n\nCRITICAL FIX REQUIRED (PREVIOUS VALIDATION ERRORS):\n{validation_feedback}"
                
            current_campaign = self.generator.run(
                goal=goal,
                target_audience=target_audience,
                offer=offer,
                tone=tone,
                notes=notes,
                planned_skeleton=planned_skeleton,
                analysis_guidelines=current_instructions
            )
            
            # Pacing to respect 5 RPM limit
            time.sleep(12)
            
            # Evaluate generated campaign
            eval_report = self.evaluator.run(current_campaign)
            
            if eval_report["passed"]:
                print(f"[Campaign Builder] Validation PASSED on attempt {attempt}!")
                break
            else:
                print(f"[Campaign Builder] Validation FAILED on attempt {attempt}. Errors: {eval_report['errors']}")
                validation_feedback = "\n".join([f"- {err}" for err in eval_report["errors"]])
                
                # If this was the last attempt, keep the result but add warnings
                if attempt == attempts:
                    print("[Campaign Builder] Warning: Could not resolve all validation checks within attempts limit.")
                else:
                    time.sleep(12)

        # Decorate the campaign with final metadata
        campaign_result = {
            "campaign_type": campaign_type,
            "goal": goal,
            "target_audience": target_audience,
            "industry": industry,
            "offer": offer,
            "tone": tone,
            "notes": notes,
            "analysis_report": analysis_report,
            "steps": current_campaign.get("steps", []),
            "retrieved_examples": [
                {
                    "name": c.get("name"),
                    "reply_rate": c.get("reply_rate"),
                    "success_score": c.get("success_score")
                } for c in retrieved_camps
            ]
        }

        # Save to output folder
        output_file_name = f"generated_campaign_{campaign_type.lower()}_{idx_hash(goal)}.json"
        output_path = os.path.join(self.output_dir, output_file_name)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(campaign_result, f, indent=2, ensure_ascii=False)
            
        print(f"\n--- [Campaign Builder] Job Completed! Saved to output/{output_file_name} ---")
        return campaign_result

def idx_hash(text: str) -> int:
    return abs(hash(text)) % 10000

if __name__ == "__main__":
    builder = CampaignBuilderService()
    res = builder.generate_full_campaign(
        campaign_type="Simple",
        goal="Book demo meetings for dynamic logistics tracking software",
        target_audience="Operations Directors, Fleet Managers",
        industry="Transportation & Logistics",
        offer="Free fleet assessment and 30-day trial",
        tone="Professional, Value-driven",
        notes="Highlight time savings in routing"
    )
    print(f"\nGenerated {len(res['steps'])} steps.")
