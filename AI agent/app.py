import os
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

# Load env variables before importing service
load_dotenv()

from services.campaign_builder import CampaignBuilderService

app = FastAPI(title="AI Campaign Generator Platform")


# Initialize Service
builder_service = CampaignBuilderService()

class GenerationRequest(BaseModel):
    campaign_type: str  # 'Simple' or 'Smart'
    goal: str
    target_audience: str
    industry: str
    offer: str
    tone: str
    notes: Optional[str] = ""

@app.post("/api/generate")
def generate_campaign(req: GenerationRequest):
    try:
        campaign = builder_service.generate_full_campaign(
            campaign_type=req.campaign_type,
            goal=req.goal,
            target_audience=req.target_audience,
            industry=req.industry,
            offer=req.offer,
            tone=req.tone,
            notes=req.notes
        )
        return campaign
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/campaigns")
def get_campaigns():
    """Returns the parsed historical campaigns list for reference."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, "data", "parsed_campaigns.json")
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            import json
            return json.load(f)
    return []

@app.get("/", response_class=HTMLResponse)
def serve_index():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Campaign Generator Dashboard</title>
    <!-- Modern Typography -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0A0A0C;
            --card-bg: rgba(18, 18, 24, 0.7);
            --primary: #7C3AED;
            --primary-glow: rgba(124, 58, 237, 0.4);
            --secondary: #10B981;
            --text-main: #F3F4F6;
            --text-muted: #9CA3AF;
            --border-color: rgba(255, 255, 255, 0.08);
            --border-hover: rgba(255, 255, 255, 0.15);
            --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Outfit', sans-serif;
            -webkit-font-smoothing: antialiased;
        }

        body {
            background-color: var(--bg-dark);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            overflow-x: hidden;
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(124, 58, 237, 0.08) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(16, 185, 129, 0.05) 0%, transparent 40%);
        }

        header {
            padding: 1.5rem 2rem;
            border-bottom: 1px solid var(--border-color);
            background: rgba(10, 10, 12, 0.8);
            backdrop-filter: blur(12px);
            position: sticky;
            top: 0;
            z-index: 100;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .logo-container {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .logo-icon {
            width: 2rem;
            height: 2rem;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 1.2rem;
            color: #fff;
            box-shadow: 0 0 15px var(--primary-glow);
        }

        .logo-text {
            font-size: 1.25rem;
            font-weight: 600;
            letter-spacing: -0.025em;
            background: linear-gradient(to right, #fff, #9CA3AF);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .tagline {
            font-size: 0.85rem;
            color: var(--text-muted);
            border: 1px solid var(--border-color);
            padding: 0.25rem 0.75rem;
            border-radius: 50px;
            background: rgba(255, 255, 255, 0.03);
        }

        main {
            flex: 1;
            display: grid;
            grid-template-columns: 420px 1fr;
            max-width: 1600px;
            width: 100%;
            margin: 0 auto;
            padding: 2rem;
            gap: 2rem;
        }

        /* Left Column: Form */
        .config-card {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 2rem;
            backdrop-filter: blur(16px);
            height: fit-content;
            position: sticky;
            top: 6.5rem;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
        }

        .section-title {
            font-size: 1.2rem;
            font-weight: 600;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #fff;
        }

        .section-title span {
            color: var(--primary);
        }

        .form-group {
            margin-bottom: 1.25rem;
        }

        label {
            display: block;
            font-size: 0.85rem;
            font-weight: 500;
            margin-bottom: 0.5rem;
            color: var(--text-muted);
        }

        input[type="text"], textarea, select {
            width: 100%;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 0.75rem 1rem;
            color: var(--text-main);
            font-size: 0.9rem;
            transition: var(--transition);
            outline: none;
        }

        input[type="text"]:focus, textarea:focus, select:focus {
            border-color: var(--primary);
            background: rgba(255, 255, 255, 0.05);
            box-shadow: 0 0 10px rgba(124, 58, 237, 0.2);
        }

        textarea {
            resize: vertical;
            min-height: 80px;
        }

        /* Custom Segmented Selection */
        .segmented-control {
            display: flex;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 0.25rem;
            gap: 0.25rem;
            margin-bottom: 1.5rem;
        }

        .segmented-option {
            flex: 1;
            text-align: center;
            padding: 0.5rem;
            font-size: 0.9rem;
            font-weight: 500;
            border-radius: 6px;
            cursor: pointer;
            transition: var(--transition);
            color: var(--text-muted);
        }

        .segmented-option.active {
            background: var(--primary);
            color: #fff;
            box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
        }

        .btn-submit {
            width: 100%;
            background: linear-gradient(135deg, var(--primary), #6366F1);
            border: none;
            border-radius: 8px;
            padding: 0.85rem;
            color: #fff;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: var(--transition);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            box-shadow: 0 4px 15px rgba(124, 58, 237, 0.3);
        }

        .btn-submit:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(124, 58, 237, 0.5);
        }

        .btn-submit:active {
            transform: translateY(0);
        }

        /* Right Column: Display */
        .display-container {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .tabs-header {
            display: flex;
            gap: 0.5rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 0.5rem;
        }

        .tab-btn {
            background: none;
            border: none;
            color: var(--text-muted);
            padding: 0.5rem 1rem;
            font-size: 0.95rem;
            font-weight: 500;
            cursor: pointer;
            transition: var(--transition);
            border-radius: 6px;
            position: relative;
        }

        .tab-btn:hover {
            color: #fff;
            background: rgba(255, 255, 255, 0.03);
        }

        .tab-btn.active {
            color: #fff;
            background: rgba(124, 58, 237, 0.1);
        }

        .tab-btn.active::after {
            content: '';
            position: absolute;
            bottom: -0.5rem;
            left: 0;
            right: 0;
            height: 2px;
            background: var(--primary);
            border-radius: 2px;
        }

        .tab-content {
            display: none;
        }

        .tab-content.active {
            display: block;
            animation: fadeIn 0.4s ease-out;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Output Dashboard Layout */
        .card-panel {
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 2rem;
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
        }

        .welcome-pane {
            text-align: center;
            padding: 6rem 2rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: var(--text-muted);
        }

        .welcome-pane svg {
            width: 4rem;
            height: 4rem;
            color: var(--primary);
            margin-bottom: 1.5rem;
            opacity: 0.6;
        }

        .welcome-pane h3 {
            color: #fff;
            font-size: 1.5rem;
            margin-bottom: 0.5rem;
        }

        /* Timeline generated steps */
        .timeline {
            position: relative;
            padding-left: 2.5rem;
            margin-top: 1rem;
        }

        .timeline::before {
            content: '';
            position: absolute;
            left: 0.75rem;
            top: 0.5rem;
            bottom: 0.5rem;
            width: 2px;
            background: linear-gradient(to bottom, var(--primary), var(--secondary), var(--border-color));
        }

        .timeline-item {
            position: relative;
            margin-bottom: 2rem;
        }

        .timeline-badge {
            position: absolute;
            left: -2.5rem;
            top: 0.25rem;
            width: 1.6rem;
            height: 1.6rem;
            border-radius: 50%;
            background: var(--bg-dark);
            border: 2px solid var(--primary);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.75rem;
            font-weight: 700;
            color: #fff;
            z-index: 2;
        }

        .timeline-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            transition: var(--transition);
        }

        .timeline-card:hover {
            border-color: var(--border-hover);
            background: rgba(255, 255, 255, 0.04);
        }

        .step-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.75rem;
        }

        .step-tag {
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.25rem 0.6rem;
            border-radius: 4px;
            text-transform: uppercase;
        }

        .tag-enrich { background: rgba(59, 130, 246, 0.15); color: #60A5FA; border: 1px solid rgba(59, 130, 246, 0.3); }
        .tag-connect { background: rgba(124, 58, 237, 0.15); color: #A78BFA; border: 1px solid rgba(124, 58, 237, 0.3); }
        .tag-msg { background: rgba(16, 185, 129, 0.15); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3); }
        .tag-email { background: rgba(245, 158, 11, 0.15); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.3); }
        .tag-action { background: rgba(107, 114, 128, 0.15); color: #D1D5DB; border: 1px solid rgba(107, 114, 128, 0.3); }
        .tag-comment { background: rgba(236, 72, 153, 0.15); color: #F472B6; border: 1px solid rgba(236, 72, 153, 0.3); }

        .step-wait {
            font-size: 0.8rem;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 0.25rem;
        }

        .step-body {
            font-size: 0.92rem;
            line-height: 1.6;
            color: var(--text-main);
            white-space: pre-wrap;
            background: rgba(0, 0, 0, 0.2);
            padding: 1rem;
            border-radius: 8px;
            margin-top: 0.5rem;
            border: 1px solid rgba(255, 255, 255, 0.02);
            position: relative;
        }

        .step-subject {
            font-size: 0.9rem;
            font-weight: 600;
            color: #fff;
            margin-bottom: 0.5rem;
            display: flex;
            gap: 0.5rem;
        }

        .step-subject span {
            color: var(--text-muted);
            font-weight: 400;
        }

        .btn-copy {
            position: absolute;
            right: 0.5rem;
            top: 0.5rem;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            border-radius: 4px;
            color: var(--text-muted);
            padding: 0.25rem 0.5rem;
            font-size: 0.75rem;
            cursor: pointer;
            transition: var(--transition);
        }

        .btn-copy:hover {
            color: #fff;
            background: rgba(255, 255, 255, 0.1);
        }

        /* Loading Pane */
        .loading-pane {
            display: none;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 6rem 2rem;
        }

        .pulse-loader {
            width: 3.5rem;
            height: 3.5rem;
            border-radius: 50%;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            animation: pulse 1.5s infinite ease-in-out;
            box-shadow: 0 0 20px var(--primary-glow);
            margin-bottom: 2rem;
        }

        @keyframes pulse {
            0% { transform: scale(0.9); opacity: 0.6; box-shadow: 0 0 10px var(--primary-glow); }
            50% { transform: scale(1.1); opacity: 1; box-shadow: 0 0 25px var(--primary-glow); }
            100% { transform: scale(0.9); opacity: 0.6; box-shadow: 0 0 10px var(--primary-glow); }
        }

        /* Meta and Reference lists */
        .meta-summary {
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            margin-bottom: 1.5rem;
            padding: 1rem;
            background: rgba(255, 255, 255, 0.02);
            border-radius: 8px;
            border: 1px solid var(--border-color);
        }

        .meta-item {
            flex: 1;
            min-width: 140px;
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }

        .meta-label {
            font-size: 0.75rem;
            color: var(--text-muted);
            text-transform: uppercase;
        }

        .meta-val {
            font-size: 1rem;
            font-weight: 600;
            color: #fff;
        }

        .ref-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-color);
            border-radius: 10px;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .ref-details {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }

        .ref-name {
            font-size: 0.95rem;
            font-weight: 600;
            color: #fff;
        }

        .ref-stat {
            font-size: 0.8rem;
            color: var(--text-muted);
        }

        .ref-badge {
            background: rgba(16, 185, 129, 0.12);
            color: var(--secondary);
            border: 1px solid rgba(16, 185, 129, 0.3);
            border-radius: 50px;
            padding: 0.25rem 0.75rem;
            font-size: 0.8rem;
            font-weight: 600;
        }

        .insights-text {
            line-height: 1.7;
            font-size: 0.95rem;
            color: var(--text-main);
            white-space: pre-wrap;
            background: rgba(0, 0, 0, 0.2);
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid var(--border-color);
        }
    </style>
</head>
<body>

    <header>
        <div class="logo-container">
            <div class="logo-icon">🗲</div>
            <div class="logo-text">Grobot AI Campaign Studio</div>
        </div>
        <div class="tagline">Production Multi-Agent System</div>
    </header>

    <main>
        <!-- Config Column -->
        <div class="config-card">
            <div class="section-title"><span>■</span> Campaign Setup</div>
            
            <form id="gen-form">
                <div class="form-group">
                    <label>Campaign Strategy</label>
                    <div class="segmented-control">
                        <div class="segmented-option active" data-val="Simple" onclick="setStrategy('Simple')">Simple</div>
                        <div class="segmented-option" data-val="Smart" onclick="setStrategy('Smart')">Smart (Branching)</div>
                    </div>
                </div>

                <div class="form-group">
                    <label>Primary Goal / Objective</label>
                    <input type="text" id="goal" placeholder="e.g. Book demo calls for CRM platform" required value="Book demo calls for food safety audit readiness software">
                </div>

                <div class="form-group">
                    <label>Product / Service Offering</label>
                    <input type="text" id="offer" placeholder="e.g. Free 30-day trial and technical assessment" required value="Free FDA Intentional Adulteration Rule gap assessment">
                </div>

                <div class="form-group">
                    <label>Target Audience</label>
                    <input type="text" id="audience" placeholder="e.g. VP of Security, CISOs" required value="Food safety managers and quality directors">
                </div>

                <div class="form-group">
                    <label>Industry</label>
                    <input type="text" id="industry" placeholder="e.g. Food Safety, Cybersecurity" required value="Food & Beverage Manufacturing">
                </div>

                <div class="form-group">
                    <label>Tone of Voice</label>
                    <select id="tone">
                        <option value="Professional & Value-Driven" selected>Professional & Value-Driven</option>
                        <option value="Direct & Urgent">Direct & Urgent</option>
                        <option value="Friendly & Social">Friendly & Social</option>
                    </select>
                </div>

                <div class="form-group">
                    <label>Additional Context / Instructions</label>
                    <textarea id="notes" placeholder="e.g. Focus step 1 on FDA compliance guidelines. Keep wait times below 5 days."></textarea>
                </div>

                <button type="submit" class="btn-submit">
                    <svg style="width:1.2rem; height:1.2rem; fill:currentColor" viewBox="0 0 24 24">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                    </svg>
                    Compile Campaign Flow
                </button>
            </form>
        </div>

        <!-- Output Column -->
        <div class="display-container">
            <div class="tabs-header">
                <button class="tab-btn active" onclick="switchTab('sequence')">Campaign Timeline</button>
                <button class="tab-btn" onclick="switchTab('rag')">Knowledge Source (RAG)</button>
                <button class="tab-btn" onclick="switchTab('insights')">Analyzer Insights</button>
            </div>

            <!-- Tab Content: Sequence -->
            <div id="tab-sequence" class="tab-content active">
                <div class="card-panel" id="sequence-panel">
                    <div class="welcome-pane" id="welcome-pane">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="12" cy="12" r="10"></circle>
                            <polyline points="12 6 12 12 16 14"></polyline>
                        </svg>
                        <h3>Ready to Generate</h3>
                        <p>Fill out the configuration on the left to invoke the multi-agent orchestration loop.</p>
                    </div>

                    <!-- Loader -->
                    <div class="loading-pane" id="loading-pane">
                        <div class="pulse-loader"></div>
                        <h4 style="margin-bottom: 0.5rem;">Orchestrating AI Agents...</h4>
                        <p style="color: var(--text-muted); font-size: 0.9rem;">Invoking Planner -> Retriever -> Analyzer -> Generator -> Evaluator</p>
                    </div>

                    <!-- Generated Output -->
                    <div id="output-pane" style="display: none;">
                        <div class="meta-summary">
                            <div class="meta-item">
                                <div class="meta-label">Campaign Strategy</div>
                                <div class="meta-val" id="meta-strategy">-</div>
                            </div>
                            <div class="meta-item">
                                <div class="meta-label">Target Industry</div>
                                <div class="meta-val" id="meta-industry">-</div>
                            </div>
                            <div class="meta-item">
                                <div class="meta-label">Total Steps</div>
                                <div class="meta-val" id="meta-steps">-</div>
                            </div>
                            <div class="meta-item">
                                <div class="meta-label">RAG References</div>
                                <div class="meta-val" id="meta-refs">-</div>
                            </div>
                        </div>

                        <div class="timeline" id="generated-timeline">
                            <!-- Injected dynamically -->
                        </div>
                    </div>
                </div>
            </div>

            <!-- Tab Content: RAG References -->
            <div id="tab-rag" class="tab-content">
                <div class="card-panel">
                    <h3 style="font-size: 1.15rem; margin-bottom: 1rem; color: #fff;">Performance-Biased Retrieved Sources</h3>
                    <p style="font-size: 0.9rem; color: var(--text-muted); margin-bottom: 1.5rem;">
                        The RAG engine fetched these high-performing campaigns from ChromaDB. The generative agents analyzed their patterns to guide the copywriting.
                    </p>
                    <div id="rag-references-list">
                        <div style="color: var(--text-muted); text-align: center; padding: 2rem;">No campaigns retrieved yet.</div>
                    </div>
                </div>
            </div>

            <!-- Tab Content: Insights -->
            <div id="tab-insights" class="tab-content">
                <div class="card-panel">
                    <h3 style="font-size: 1.15rem; margin-bottom: 1rem; color: #fff;">Campaign Performance Analyzer Report</h3>
                    <div class="insights-text" id="insights-text-container">
                        No insights extracted yet. Submit a generation request to invoke the Analyzer Agent.
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script>
        let currentStrategy = 'Simple';

        function setStrategy(strategy) {
            currentStrategy = strategy;
            document.querySelectorAll('.segmented-option').forEach(opt => {
                opt.classList.remove('active');
                if (opt.getAttribute('data-val') === strategy) {
                    opt.classList.add('active');
                }
            });
        }

        function switchTab(tabId) {
            document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            
            // Find button by onclick attribute text
            const btn = Array.from(document.querySelectorAll('.tab-btn')).find(b => b.getAttribute('onclick').includes(tabId));
            if (btn) btn.classList.add('active');
            
            const content = document.getElementById(`tab-${tabId}`);
            if (content) content.classList.add('active');
        }

        function getStepTagClass(type) {
            type = type.toUpperCase();
            if (type.includes('ENRICH')) return 'tag-enrich';
            if (type.includes('CONNECT')) return 'tag-connect';
            if (type.includes('MESSAGE')) return 'tag-msg';
            if (type.includes('EMAIL')) return 'tag-email';
            if (type.includes('COMMENT')) return 'tag-comment';
            return 'tag-action';
        }

        function getCleanActionName(type) {
            return type.replace(/_/g, ' ');
        }

        function copyToClipboard(button, text) {
            navigator.clipboard.writeText(text).then(() => {
                const originalText = button.innerText;
                button.innerText = 'Copied!';
                setTimeout(() => {
                    button.innerText = originalText;
                }, 1500);
            });
        }

        document.getElementById('gen-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // Reset panes
            document.getElementById('welcome-pane').style.display = 'none';
            document.getElementById('output-pane').style.display = 'none';
            document.getElementById('loading-pane').style.display = 'flex';
            
            const payload = {
                campaign_type: currentStrategy,
                goal: document.getElementById('goal').value,
                target_audience: document.getElementById('audience').value,
                industry: document.getElementById('industry').value,
                offer: document.getElementById('offer').value,
                tone: document.getElementById('tone').value,
                notes: document.getElementById('notes').value
            };

            try {
                const response = await fetch('/api/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                
                if (!response.ok) {
                    throw new Error(await response.text());
                }
                
                const data = await response.json();
                
                // Hide loader
                document.getElementById('loading-pane').style.display = 'none';
                document.getElementById('output-pane').style.display = 'block';

                // Set meta tags
                document.getElementById('meta-strategy').innerText = data.campaign_type;
                document.getElementById('meta-industry').innerText = data.industry;
                document.getElementById('meta-steps').innerText = data.steps.length;
                document.getElementById('meta-refs').innerText = data.retrieved_examples.length;

                // Populate timeline
                const timeline = document.getElementById('generated-timeline');
                timeline.innerHTML = '';
                
                data.steps.forEach(step => {
                    const stepCard = document.createElement('div');
                    stepCard.className = 'timeline-item';
                    
                    const actionName = getCleanActionName(step.step_type);
                    const tagClass = getStepTagClass(step.step_type);
                    
                    let contentHtml = '';
                    if (step.content && step.content.body) {
                        const copyTextStr = step.content.body.replace(/"/g, '&quot;');
                        
                        let subjectHtml = '';
                        if (step.content.subject) {
                            subjectHtml = `<div class="step-subject"><span>Subject:</span> ${step.content.subject}</div>`;
                        }
                        
                        contentHtml = `
                            <div class="step-body">
                                <button class="btn-copy" onclick="copyToClipboard(this, \`${copyTextStr}\`)">Copy</button>
                                ${subjectHtml}
                                ${step.content.body}
                            </div>
                        `;
                    } else if (step.step_type === 'PERFORM_ACTION' && step.action_details && step.action_details.length > 0) {
                        contentHtml = `
                            <div class="step-body" style="background: rgba(255,255,255,0.01); color: var(--text-muted);">
                                Actions: ${step.action_details.join(' ➔ ')}
                            </div>
                        `;
                    }
                    
                    stepCard.innerHTML = `
                        <div class="timeline-badge">${step.step_number}</div>
                        <div class="timeline-card">
                            <div class="step-header">
                                <div class="step-tag ${tagClass}">${actionName}</div>
                                <div class="step-wait">🕒 Wait: ${step.wait_time_string || 'Immediate'}</div>
                            </div>
                            ${contentHtml}
                        </div>
                    `;
                    timeline.appendChild(stepCard);
                });

                // Populate RAG tab
                const ragList = document.getElementById('rag-references-list');
                ragList.innerHTML = '';
                if (data.retrieved_examples.length === 0) {
                    ragList.innerHTML = '<div style="color: var(--text-muted); text-align: center; padding: 2rem;">No reference campaigns retrieved.</div>';
                } else {
                    data.retrieved_examples.forEach((ref, index) => {
                        const refCard = document.createElement('div');
                        refCard.className = 'ref-card';
                        refCard.innerHTML = `
                            <div class="ref-details">
                                <div class="ref-name">${index + 1}. ${ref.name}</div>
                                <div class="ref-stat">Reply Rate: ${ref.reply_rate}%</div>
                            </div>
                            <div class="ref-badge">Success Score: ${ref.success_score}</div>
                        `;
                        ragList.appendChild(refCard);
                    });
                }

                // Populate Insights tab
                document.getElementById('insights-text-container').innerText = data.analysis_report;

            } catch (err) {
                console.error(err);
                document.getElementById('loading-pane').style.display = 'none';
                document.getElementById('welcome-pane').style.display = 'flex';
                document.getElementById('welcome-pane').innerHTML = `
                    <h3 style="color: #EF4444;">Error Executing Job</h3>
                    <p style="margin-top: 0.5rem;">${err.message || 'Please check terminal console logs.'}</p>
                `;
            }
        });
    </script>
</body>
</html>
"""
    return html_content

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
