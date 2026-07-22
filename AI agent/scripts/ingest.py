import os
import sys
import json
from google import genai
from pydantic import BaseModel
from dotenv import load_dotenv

# Ensure the root folder is in python pathway
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load env variables before importing project modules
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

from parser.markdown_parser import MarkdownCampaignParser
from parser.campaign_cleaner import CampaignCleaner
from vector_store.chroma_db import ChromaCampaignDB
from vector_store.embedding import GeminiEmbedder


class CampaignEnrichment(BaseModel):
    goal: str
    target_audience: str
    industry: str
    key_selling_point: str

API_DISABLED = False

def enrich_campaign_with_llm(campaign_data: dict) -> dict:
    """Uses Gemini API to infer campaign goal, audience, and industry from sequence texts."""
    global API_DISABLED
    api_key = os.environ.get("GEMINI_API_KEY")
    if API_DISABLED or not api_key:
        # Heuristic fallback if API key is not available or disabled
        return fallback_enrichment(campaign_data)
        
    try:
        client = genai.Client(api_key=api_key)
        
        # Serialize step bodies for LLM context
        sequence_text = ""
        for s in campaign_data.get("steps", []):
            action = s.get("step_type")
            body = s.get("content", {}).get("body", "") if s.get("content") else ""
            sequence_text += f"- Step {s.get('step_number')} ({action}): {body}\n\n"
            
        prompt = f"""
        Analyze the following outreach campaign and extract its core properties.
        
        Campaign Name: {campaign_data.get('name')}
        Client Name: {campaign_data.get('client_name')}
        Sequence:
        {sequence_text}
        
        Extract the following and return ONLY a valid JSON object:
        - "goal": What is the main objective of this campaign?
        - "target_audience": Who are they reaching out to? (e.g. IT leaders, CISOs, Paving owners)
        - "industry": What industry does the prospect operate in?
        - "key_selling_point": What value proposition is highlighted?
        
        Example JSON:
        {{
            "goal": "...",
            "target_audience": "...",
            "industry": "...",
            "key_selling_point": "..."
        }}
        """
        
        response = client.models.generate_content(
            model='gemini-flash-latest',
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
            ),
        )
        
        # Parse output JSON
        enrichment = json.loads(response.text)
        campaign_data["goal"] = enrichment.get("goal", "Outbound Outreach")
        campaign_data["target_audience"] = enrichment.get("target_audience", "General Business Professionals")
        campaign_data["industry"] = enrichment.get("industry", "General")
        campaign_data["key_selling_point"] = enrichment.get("key_selling_point", "")
        return campaign_data
        
    except Exception as e:
        print(f"Failed to enrich campaign '{campaign_data.get('name')}' using LLM: {e}. Falling back to heuristics.")
        if "429" in str(e) or "quota" in str(e).lower() or "resource_exhausted" in str(e).lower():
            print("Gemini API rate limit or quota exceeded. Disabling LLM enrichment for remaining ingestion.")
            API_DISABLED = True
        return fallback_enrichment(campaign_data)

def fallback_enrichment(campaign_data: dict) -> dict:
    """Simple keyword-based heuristics to infer goal, audience, and industry when offline."""
    name = campaign_data.get("name", "").lower()
    step_1_body = ""
    for s in campaign_data.get("steps", []):
        if s.get("step_number") == 1 and s.get("content"):
            step_1_body = s.get("content", {}).get("body", "").lower()
            break
            
    # Infer industry
    industry = "General Business"
    if "food" in name or "food" in step_1_body:
        industry = "Food & Beverage Safety"
    elif "hospital" in name or "hospital" in step_1_body or "medical" in step_1_body:
        industry = "Healthcare & Hospitals"
    elif "asphalt" in name or "paving" in name or "paving" in step_1_body:
        industry = "Construction & Paving"
    elif "software" in name or "servicenow" in name or "it" in name:
        industry = "Information Technology"
    elif "spend cube" in name or "spend cube" in step_1_body or "procurement" in step_1_body:
        industry = "Procurement & Strategic Spend"
        
    # Infer audience
    audience = "Business Decision Makers"
    if "ciso" in name or "security" in step_1_body:
        audience = "Security Directors & CISOs"
    elif "paving" in name or "paving" in step_1_body:
        audience = "Paving/Asphalt Company Owners"
    elif "hospital" in name:
        audience = "Hospital Entrance Operations Leaders"
    elif "servicenow" in name or "it" in step_1_body:
        audience = "ServiceNow Developers & IT Architects"
    elif "procurement" in step_1_body or "cpo" in name:
        audience = "CPOs & Procurement Directors"
        
    campaign_data["goal"] = f"Generate outreach meetings regarding: {campaign_data.get('name')}"
    campaign_data["target_audience"] = audience
    campaign_data["industry"] = industry
    campaign_data["key_selling_point"] = "Value proposition described in campaign sequence copy"
    return campaign_data

def run_ingestion():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    markdown_path = os.path.join(base_dir, "data", "campaigns.md")
    
    # Copy source campaigns file if it exists in the workspace
    workspace_md = os.path.join(base_dir, "AI_AGENT_campaign_data.md")
    if os.path.exists(workspace_md):
        os.makedirs(os.path.join(base_dir, "data"), exist_ok=True)
        with open(workspace_md, "r", encoding="utf-8") as src, open(markdown_path, "w", encoding="utf-8") as dst:
            dst.write(src.read())
        print(f"Copied data file to {markdown_path}")
    
    # 1. Parse markdown
    print("Step 1: Parsing raw markdown campaign dataset...")
    parser = MarkdownCampaignParser(markdown_path)
    campaigns = parser.parse()
    
    # 2. Anonymize and Score
    print("Step 2: Scrubbing PII and scoring campaigns...")
    temp_json = os.path.join(base_dir, "data", "parsed_campaigns.json")
    with open(temp_json, "w", encoding="utf-8") as f:
        json.dump(campaigns, f, indent=2, ensure_ascii=False)
        
    cleaner = CampaignCleaner(temp_json, temp_json)
    cleaned_campaigns = cleaner.clean_and_score()

    # 3. Enrich & Index
    print("Step 3: Enriching metadata and generating vector embeddings...")
    embedder = GeminiEmbedder()
    db = ChromaCampaignDB()
    
    # Clear old entries to prevent duplicates
    db.clear_all()
    
    import time
    api_key = os.environ.get("GEMINI_API_KEY")
    
    batch_ids = []
    batch_embeddings = []
    batch_metadatas = []
    batch_documents = []
    
    for idx, camp in enumerate(cleaned_campaigns):
        has_steps = len(camp.get("steps", [])) > 0
        
        if has_steps:
            print(f"Processing campaign {idx+1}/{len(cleaned_campaigns)}: {camp.get('name')} (Sequence included, enriching with LLM)...")
            camp = enrich_campaign_with_llm(camp)
            # Avoid hitting rate limits (15 RPM for free tier)
            if api_key and not API_DISABLED:
                time.sleep(4)
        else:
            print(f"Processing campaign {idx+1}/{len(cleaned_campaigns)}: {camp.get('name')} (Meta-only, using heuristic fallback)...")
            camp = fallback_enrichment(camp)
            
        # Save enriched campaign details in parsed file
        cleaned_campaigns[idx] = camp
        
        # Generate text document to embed
        doc_text = f"Campaign Name: {camp.get('name')} | Goal: {camp.get('goal')} | Target Audience: {camp.get('target_audience')} | Industry: {camp.get('industry')}"
        
        # Generate embedding vector
        if API_DISABLED:
            embedder.client = None
        vector = embedder.embed_text(doc_text)
        
        # Buffer for batch save
        campaign_id = f"camp_{idx}"
        metadata = {
            "name": camp.get("name") or "",
            "type": camp.get("type") or "Simple",
            "reply_rate": float(camp.get("reply_rate") or 0.0),
            "acceptance_rate": float(camp.get("acceptance_rate") or 0.0),
            "success_score": float(camp.get("success_score") or 0.0),
            "goal": camp.get("goal") or "",
            "industry": camp.get("industry") or "",
            "target_audience": camp.get("target_audience") or ""
        }
        batch_ids.append(campaign_id)
        batch_embeddings.append(vector)
        batch_metadatas.append(metadata)
        batch_documents.append(doc_text)
        
    print(f"Indexing {len(batch_ids)} campaigns to ChromaDB in a single batch...")
    db.add_campaigns(
        ids=batch_ids,
        embeddings=batch_embeddings,
        metadatas=batch_metadatas,
        documents=batch_documents
    )
    count = len(batch_ids)
        
    # Write finalized JSON
    with open(temp_json, "w", encoding="utf-8") as f:
        json.dump(cleaned_campaigns, f, indent=2, ensure_ascii=False)
        
    print(f"\nSuccessfully indexed {count} campaigns in vector database.")

if __name__ == "__main__":
    run_ingestion()
