import os
from typing import List, Dict, Any
from google import genai

class AnalyzerAgent:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.prompt_path = os.path.join(self.base_dir, "prompts", "analyzer.txt")
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Warning: Failed to init GenAI client in Analyzer: {e}")

    def run(self, goal: str, target_audience: str, offer: str, tone: str, retrieved_examples: List[Dict[str, Any]]) -> str:
        print("[Analyzer Agent] Analyzing historical successful patterns...")
        
        # Load prompt template
        with open(self.prompt_path, 'r', encoding='utf-8') as f:
            prompt_template = f.read()

        # Format examples sequences and stats for LLM context
        examples_str = ""
        for idx, camp in enumerate(retrieved_examples):
            examples_str += f"### Campaign {idx+1}: {camp.get('name')}\n"
            examples_str += f"- Reply Rate: {camp.get('reply_rate')}%\n"
            examples_str += f"- Acceptance Rate: {camp.get('acceptance_rate')}%\n"
            examples_str += f"- Open Rate: {camp.get('open_rate')}%\n"
            examples_str += f"- Success Score: {camp.get('success_score')}/100\n"
            examples_str += "Sequence Steps copy:\n"
            for step in camp.get("steps", []):
                body = step.get("content", {}).get("body", "") if step.get("content") else ""
                subj = f"Subject: '{step.get('content', {}).get('subject')}' | " if step.get("content") and step.get("content", {}).get("subject") else ""
                action = step.get("step_type")
                if body:
                    examples_str += f"  * Step {step.get('step_number')} ({action}): {subj}\"{body}\"\n"
            examples_str += "\n"

        prompt = prompt_template.format(
            goal=goal,
            target_audience=target_audience,
            offer=offer,
            tone=tone,
            retrieved_campaigns=examples_str or "No historical examples found."
        )

        if self.client:
            try:
                response = self.client.models.generate_content(
                    model='gemini-flash-latest',
                    contents=prompt
                )
                return response.text
            except Exception as e:
                print(f"[Analyzer Agent] Gemini API failed: {e}. Falling back to default copywriting guidelines.")

        # Fallback analysis guidelines
        return self._generate_fallback_guidelines(tone)

    def _generate_fallback_guidelines(self, tone: str) -> str:
        return f"""
        FALLBACK OUTBOUND WRITING GUIDELINES (Tone: {tone})
        - Keep subject lines short and relevant (3-5 words, e.g. "Quick question regarding {{{{company_name}}}}").
        - Step 1 (Connection request) must be under 200 characters. Keep it low friction, no sales pitch.
        - Step 2/3 (First message) should introduce the problem and the value proposition (max 150 words). Use bullet points for readability.
        - Focus CTAs on open-ended questions like "Open to a brief conversation next week?" or include "[CALENDAR_LINK]".
        - Keep tone {tone} and conversational. Avoid transactional language.
        """

if __name__ == "__main__":
    analyzer = AnalyzerAgent()
    res = analyzer.run("Book calls", "CFOs", "Free audit", "Professional", [])
    print(res)
