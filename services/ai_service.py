"""
ai_service.py  –  Gemini AI email generator (v2)

Fixes vs original:
  • Uses recipient_emails list (multi-recipient aware)
  • Strips markdown fences before JSON parse (Gemini sometimes wraps output)
  • Robust _parse_response with fallback regex extraction
  • Better error messages surfaced to logs
  • generation_config passed correctly as GenerationConfig object
"""

import json
import re
import asyncio
import os
from typing import Dict, List

import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from dotenv import load_dotenv

load_dotenv()

_SYSTEM_PROMPT = """\
You are an expert Executive Assistant who writes polished business emails.
You MUST return ONLY a single valid JSON object — no markdown, no explanation, no extra text.
The JSON schema is exactly:
{
  "subject": "<concise, engaging email subject>",
  "body":    "<full email body with greeting, message, and professional closing>"
}
Any output that is not pure JSON will be rejected."""


class AIService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")

        genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=_SYSTEM_PROMPT,
        )

    # ──────────────────────────────────────────────────────────────────────
    async def generate_email(
        self, user_data: Dict, context: str
    ) -> Dict[str, str]:
        """
        Build a prompt from request data + RAG context, call Gemini,
        and return {"subject": ..., "body": ...}.
        """
        sender    = user_data.get("sender_name", "The Team")
        purpose   = user_data.get("purpose", "")
        tone      = user_data.get("tone", "professional")

        # Support both old single field and new list field
        recipients: List[str] = (
            user_data.get("recipient_emails")
            or ([user_data["recipient_email"]] if user_data.get("recipient_email") else [])
        )
        recipient_display = ", ".join(recipients) if recipients else "the recipient"

        prompt = f"""
RELEVANT CONTEXT (use to match writing style and company voice):
{context or "No additional context provided."}

EMAIL REQUEST:
- Sender      : {sender}
- Recipient(s): {recipient_display}
- Purpose     : {purpose}
- Desired tone: {tone}

RULES:
1. Subject line: concise (≤10 words), compelling, matches tone.
2. Body structure: greeting → core message → call-to-action (if needed) → closing.
3. Closing should include the sender's name: {sender}
4. Tone must be strictly {tone}.
5. Output ONLY the JSON object. No markdown fences. No prose outside JSON.
"""

        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt,
                generation_config=GenerationConfig(
                    response_mime_type="application/json",
                    temperature=0.7,
                    max_output_tokens=1024,
                ),
            )
            return self._parse_response(response.text)

        except Exception as exc:
            # Surface the real error in logs
            print(f"[AIService] Generation error: {exc}")
            return {
                "subject": "Error generating subject",
                "body": (
                    "There was an error generating the email content. "
                    f"Details: {exc}"
                ),
            }

    # ──────────────────────────────────────────────────────────────────────
    @staticmethod
    def _parse_response(text: str) -> Dict[str, str]:
        """
        Robustly parse the model output into {"subject", "body"}.

        Strategy:
          1. Strip markdown fences (```json ... ```) if present.
          2. Try json.loads on the whole string.
          3. Fall back to regex extraction of the JSON object.
          4. Last resort: return raw text as body.
        """
        if not text:
            return {"subject": "Empty response", "body": ""}

        # 1. Strip markdown fences
        clean = re.sub(r"```(?:json)?", "", text).strip().strip("`").strip()

        # 2. Direct parse
        try:
            data = json.loads(clean)
            return {
                "subject": str(data.get("subject", "No Subject")),
                "body":    str(data.get("body",    "No Body")),
            }
        except json.JSONDecodeError:
            pass

        # 3. Regex: grab first {...} block
        match = re.search(r"\{.*\}", clean, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group())
                return {
                    "subject": str(data.get("subject", "No Subject")),
                    "body":    str(data.get("body",    "No Body")),
                }
            except json.JSONDecodeError:
                pass

        # 4. Last resort
        print(f"[AIService] Could not parse JSON, raw output:\n{text[:300]}")
        return {
            "subject": "Generated Email",
            "body":    text,
        }


# Singleton
ai_assistant = AIService()