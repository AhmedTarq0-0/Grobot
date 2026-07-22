import re
import json
import os
from typing import List, Dict, Any, Optional

class MarkdownCampaignParser:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.campaigns = []

    def parse(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.file_path):
            print(f"Error: File {self.file_path} not found.")
            return []

        with open(self.file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Split content by client sections
        client_sections = re.split(r'^## CLIENT ', content, flags=re.MULTILINE)
        
        # The first section is notes/intro, skip it if it doesn't contain a client
        for section in client_sections[1:]:
            lines = section.split('\n')
            client_header = lines[0].strip()
            
            # Split the section into campaigns
            campaign_blocks = re.split(r'^### Campaign ', section, flags=re.MULTILINE)
            client_metadata = self._parse_client_meta(campaign_blocks[0])
            
            for campaign_block in campaign_blocks[1:]:
                campaign = self._parse_campaign(campaign_block, client_header, client_metadata)
                if campaign:
                    self.campaigns.append(campaign)
                    
        return self.campaigns

    def _parse_client_meta(self, text: str) -> Dict[str, Any]:
        meta = {}
        email_match = re.search(r'\*\*Email:\*\* \[(.*?)\]', text)
        if email_match:
            meta['client_email'] = email_match.group(1)
        name_match = re.search(r'\*\*Name:\*\* (.*?)\n', text)
        if name_match:
            meta['client_name'] = name_match.group(1).strip()
        return meta

    def _parse_campaign(self, text: str, client_name: str, client_meta: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        lines = text.split('\n')
        campaign_title_line = lines[0].strip()
        
        # Campaign Name is the header
        # E.g. "1 — Food Safety" or "3 — Brian's Asphalt campaign..."
        campaign_name_match = re.search(r'\d+\s*—\s*(.*)', campaign_title_line)
        campaign_name = campaign_name_match.group(1).strip() if campaign_name_match else campaign_title_line
        
        campaign = {
            "name": campaign_name,
            "client_name": client_meta.get("client_name", client_name),
            "type": "Simple",  # Default
            "status": "Paused",
            "steps_count": 0,
            "start_rate": 0.0,
            "acceptance_rate": None,
            "reply_rate": None,
            "open_rate": None,
            "click_rate": None,
            "metrics": {},
            "steps": []
        }

        # Parse the properties table
        # E.g. | Type | Simple |
        table_matches = re.findall(r'^\|\s*(.*?)\s*\|\s*(.*?)\s*\|', text, re.MULTILINE)
        for key, val in table_matches:
            key_clean = key.strip().lower()
            val_clean = val.strip()
            if key_clean == "type":
                campaign["type"] = val_clean
            elif key_clean == "status":
                campaign["status"] = val_clean
            elif key_clean == "steps":
                try:
                    campaign["steps_count"] = int(val_clean)
                except ValueError:
                    pass
            elif key_clean == "start rate":
                try:
                    campaign["start_rate"] = float(val_clean.replace('%', '').strip())
                except ValueError:
                    pass

        # Parse metrics / rates
        # Acceptance Rate: 39% (173 sent, 67 accepted) | Reply Rate: 13% (173 contacted, 23 replies)
        rate_line_match = re.search(r'Acceptance Rate:\s*(\d+)%.*?Reply Rate:\s*(\d+)%', text, re.IGNORECASE)
        if rate_line_match:
            campaign["acceptance_rate"] = float(rate_line_match.group(1))
            campaign["reply_rate"] = float(rate_line_match.group(2))

        # Email Metrics: Open Rate 27% (584 sent, 157 opened) | Bounce Rate 0% (1 bounce) | Reply Rate 8% (40 contacted, 14 replies)
        email_metrics_match = re.search(r'Open Rate\s*(\d+)%.*?Reply Rate\s*(\d+)%', text, re.IGNORECASE)
        if email_metrics_match:
            campaign["open_rate"] = float(email_metrics_match.group(1))
            if campaign["reply_rate"] is None:
                campaign["reply_rate"] = float(email_metrics_match.group(2))

        # Campaign Metrics: | Metric | Value | Detail |
        # | Acceptance Rate | 39% | 66 sent... |
        metric_table_rows = re.findall(r'^\|\s*(Acceptance Rate|Reply Rate|Email Open Rate|Message Click Rate)\s*\|\s*(\d+)%', text, re.MULTILINE | re.IGNORECASE)
        for name, val in metric_table_rows:
            name_clean = name.strip().lower()
            val_num = float(val)
            if "acceptance" in name_clean:
                campaign["acceptance_rate"] = val_num
            elif "reply" in name_clean:
                campaign["reply_rate"] = val_num
            elif "open" in name_clean:
                campaign["open_rate"] = val_num
            elif "click" in name_clean:
                campaign["click_rate"] = val_num

        # Infer stats if explicit rates are missing but stats numbers are present
        # Stats: | New | Contacted | Connected | Replied |
        stats_match = re.search(r'\*\*Stats:\*\*\s*(.*?)\n', text)
        if stats_match:
            stats_line = stats_match.group(1)
            # Find values row in the table: e.g. | 359 | 59 | 18 | 16 |
            values_match = re.search(r'\|\s*\d+\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|', text)
            if values_match:
                contacted = int(values_match.group(1))
                connected = int(values_match.group(2))
                replied = int(values_match.group(3))
                if contacted > 0:
                    if campaign["acceptance_rate"] is None:
                        campaign["acceptance_rate"] = round((connected / contacted) * 100, 1)
                    if campaign["reply_rate"] is None:
                        campaign["reply_rate"] = round((replied / contacted) * 100, 1)

        # Parse Sequence steps
        # Look for the Sequence section
        sequence_idx = text.find("**Sequence")
        if sequence_idx != -1:
            sequence_text = text[sequence_idx:]
            # Find all steps
            # E.g. - **Step 1** — Send Connection Request (0d wait):
            step_blocks = re.split(r'^\s*-\s*\*\*Step\s*(\d+)\*\*\s*—\s*', sequence_text, flags=re.MULTILINE)
            
            # The first split item is header, skip it
            for i in range(1, len(step_blocks), 2):
                step_num = int(step_blocks[i])
                step_content = step_blocks[i+1]
                
                # Parse step meta
                # Format: "ActionName (wait_info) [meta_info]:" or similar
                # E.g., "Send Connection Request (0d wait):"
                # E.g., "Perform Action (0d 1h wait): View profile page"
                step_header_line = step_content.split('\n')[0].strip()
                
                step_action = "PERFORM_ACTION"
                wait_time = "0d wait"
                action_details = []
                
                # Extract wait time
                wait_match = re.search(r'\((.*?wait)\)', step_header_line)
                if wait_match:
                    wait_time = wait_match.group(1)
                
                # Determine action type
                action_text = re.sub(r'\(.*?wait\)', '', step_header_line).strip()
                action_text = action_text.rstrip(':').strip()
                
                if "connection request" in action_text.lower():
                    step_action = "SEND_CONNECTION_REQUEST"
                elif "send message" in action_text.lower():
                    step_action = "SEND_MESSAGE"
                elif "send inmail" in action_text.lower():
                    step_action = "SEND_INMAIL"
                elif "send email" in action_text.lower():
                    step_action = "SEND_EMAIL"
                elif "post ai comment" in action_text.lower():
                    step_action = "POST_AI_COMMENT"
                elif "enrich profile" in action_text.lower():
                    step_action = "ENRICH_PROFILE"
                elif "perform action" in action_text.lower():
                    step_action = "PERFORM_ACTION"
                    
                # Details on perform action
                if step_action == "PERFORM_ACTION":
                    details_idx = action_text.lower().find("perform action")
                    if details_idx != -1:
                        details_part = action_text[details_idx + 14:].strip()
                        if details_part:
                            action_details = [x.strip() for x in details_part.split(',') if x.strip()]
                
                # Parse body/message template
                body_lines = step_content.split('\n')[1:]
                body_text = ""
                subject = None
                comment_tone = None
                
                # If Post AI Comment, we might find "Tone of Voice: Positive"
                tone_match = re.search(r'Tone of Voice:\s*\*\*(.*?)\*\*', step_content, re.IGNORECASE)
                if tone_match:
                    comment_tone = tone_match.group(1)

                # Extract Subject line if present
                # E.g. - Subject: "Avoid the feast-or-famine cycle"
                subject_match = re.search(r'-\s*Subject:\s*"(.*?)"', step_content)
                if subject_match:
                    subject = subject_match.group(1)
                
                # Collect the remaining text as body
                body_parts = []
                in_quote = False
                for line in body_lines:
                    line_stripped = line.strip()
                    if not line_stripped:
                        if body_parts:
                            body_parts.append("") # Keep paragraph breaks
                        continue
                    if line_stripped.startswith("From:") or line_stripped.startswith("To:") or line_stripped.startswith("- Subject:") or line_stripped.startswith("Tone of Voice:"):
                        continue
                    
                    # Unescape markdown underlines like \{first\_name\}
                    clean_line = line.replace('\\_', '_')
                    
                    # If it starts with quotes, clean them
                    if clean_line.startswith('"') and clean_line.endswith('"') and len(clean_line) > 1:
                        clean_line = clean_line[1:-1]
                    elif clean_line.startswith('"'):
                        clean_line = clean_line[1:]
                    elif clean_line.endswith('"'):
                        clean_line = clean_line[:-1]
                        
                    body_parts.append(clean_line.strip())
                
                body_text = "\n".join(body_parts).strip()
                
                step = {
                    "step_number": step_num,
                    "step_type": step_action,
                    "wait_time_string": wait_time,
                    "action_details": action_details,
                    "content": {
                        "subject": subject,
                        "body": body_text,
                        "cta_type": self._infer_cta_type(body_text),
                        "comment_tone": comment_tone
                    } if body_text or subject or comment_tone else None
                }
                campaign["steps"].append(step)

        # Skip summary table headers
        if "summary table" in campaign_name.lower():
            return None
            
        return campaign

    def _infer_cta_type(self, text: str) -> Optional[str]:
        if not text:
            return None
        text_lower = text.lower()
        if "calendly.com" in text_lower or "cal.com" in text_lower or "schedule" in text_lower:
            return "Calendar Link"
        elif "call" in text_lower or "phone" in text_lower:
            return "Phone Call"
        elif "reply" in text_lower or "open to a quick conversation" in text_lower or "let me know" in text_lower:
            return "Open-ended Question / Reply Request"
        return "General Information"

if __name__ == "__main__":
    parser = MarkdownCampaignParser("f:\\AI agent\\AI_AGENT_campaign_data.md")
    campaigns = parser.parse()
    print(f"Parsed {len(campaigns)} campaigns.")
    with open("f:\\AI agent\\data\\parsed_campaigns.json", "w", encoding="utf-8") as f:
        json.dump(campaigns, f, indent=2, ensure_ascii=False)
