import re
import json
import os
from typing import List, Dict, Any

class CampaignCleaner:
    def __init__(self, input_json_path: str, output_json_path: str):
        self.input_json_path = input_json_path
        self.output_json_path = output_json_path

    def clean_and_score(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.input_json_path):
            print(f"Error: Input JSON {self.input_json_path} not found.")
            return []

        with open(self.input_json_path, 'r', encoding='utf-8') as f:
            campaigns = json.load(f)

        cleaned_campaigns = []
        for campaign in campaigns:
            # 1. Scrub PII (Emails, URLs, Phone Numbers)
            campaign = self._scrub_pii(campaign)

            # 2. Calculate success score
            campaign = self._calculate_success_score(campaign)
            
            cleaned_campaigns.append(campaign)

        # Ensure output directory exists
        os.makedirs(os.path.dirname(self.output_json_path), exist_ok=True)
        
        with open(self.output_json_path, 'w', encoding='utf-8') as f:
            json.dump(cleaned_campaigns, f, indent=2, ensure_ascii=False)
            
        print(f"Cleaned and scored {len(cleaned_campaigns)} campaigns.")
        return cleaned_campaigns

    def _scrub_pii(self, campaign: Dict[str, Any]) -> Dict[str, Any]:
        # Simple email regex
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        # Generic url replacement
        url_pattern = r'https?://[^\s)\]]+'
        # Phone number pattern
        phone_pattern = r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'

        def scrub_text(text: str) -> str:
            if not text:
                return text
            # Replace emails
            text = re.sub(email_pattern, '[EMAIL]', text)
            # Replace Calendly links specifically, keeping them as Calendly placeholders
            if 'calendly.com' in text or 'cal.com' in text:
                text = re.sub(url_pattern, '[CALENDAR_LINK]', text)
            else:
                text = re.sub(url_pattern, '[URL]', text)
            # Replace phones
            text = re.sub(phone_pattern, '[PHONE]', text)
            return text

        # Scrub fields
        campaign['client_name'] = '[CLIENT_NAME]'
        
        # Scrub messages in steps
        for step in campaign.get('steps', []):
            if 'content' in step and step['content']:
                if 'body' in step['content'] and step['content']['body']:
                    step['content']['body'] = scrub_text(step['content']['body'])
                if 'subject' in step['content'] and step['content']['subject']:
                    step['content']['subject'] = scrub_text(step['content']['subject'])
                    
        return campaign

    def _calculate_success_score(self, campaign: Dict[str, Any]) -> Dict[str, Any]:
        # Extract metrics
        r_rate = campaign.get('reply_rate') or 0.0
        a_rate = campaign.get('acceptance_rate') or 0.0
        o_rate = campaign.get('open_rate') or 0.0
        c_rate = campaign.get('click_rate') or 0.0

        # Success Score Equation:
        # Reply Rate (50%), Acceptance Rate (20%), Open Rate (20%), Click Rate (10%)
        # If Acceptance rate is absent (e.g. email-only campaigns), redistribute weights:
        # For email-only (open rate, click rate, reply rate):
        if a_rate == 0.0 and o_rate > 0.0:
            score = (r_rate * 0.60) + (o_rate * 0.30) + (c_rate * 0.10)
        else:
            score = (r_rate * 0.50) + (a_rate * 0.20) + (o_rate * 0.20) + (c_rate * 0.10)

        # Normalize score
        campaign['success_score'] = round(score, 2)
        return campaign

if __name__ == "__main__":
    cleaner = CampaignCleaner("f:\\AI agent\\data\\parsed_campaigns.json", "f:\\AI agent\\data\\parsed_campaigns.json")
    cleaner.clean_and_score()
