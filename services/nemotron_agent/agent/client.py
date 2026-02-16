"""
Nemotron Agent Client - Interfaces with NVIDIA Nemotron for:
- Policy PDF → structured rules extraction
- Preference → constraints parsing
- Schedule explanations with citations
- Intelligent relaxation suggestions
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
import httpx
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)


class NemotronClient:
    """Client for NVIDIA Nemotron API (OpenAI-compatible endpoint)"""
    
    def __init__(
        self,
        api_base: str = None,
        api_key: str = None,
        model: str = None,
        timeout: int = 120
    ):
        self.api_base = api_base or os.getenv("NEMOTRON_API_BASE", "https://integrate.api.nvidia.com/v1")
        self.api_key = api_key or os.getenv("NEMOTRON_API_KEY")
        self.model = model or os.getenv("NEMOTRON_MODEL", "nvidia/llama-3.1-nemotron-nano-8b-v1")
        self.timeout = timeout
        
        # Check if API key is configured
        if not self.api_key or self.api_key == "your-api-key-here" or self.api_key == "nvapi-YOUR-API-KEY-HERE":
            logger.warning("⚠️ No NEMOTRON_API_KEY configured - demo mode enabled (instant fallback)")
            self.demo_mode = True
            self.api_key = "demo-mode"  # Prevent errors
        else:
            self.demo_mode = False
            logger.info(f"✅ Nemotron client initialized with model: {self.model}")
    
    async def complete(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None
    ) -> str:
        """Call Nemotron completion endpoint"""
        
        # INSTANT DEMO MODE - Don't wait for timeout
        if self.demo_mode:
            logger.warning("🎭 Demo mode: Skipping Nemotron API call (no API key configured)")
            raise ValueError("DEMO_MODE: No API key configured. Set NEMOTRON_API_KEY in .env file.")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        # Force JSON mode if requested
        if response_format:
            payload["response_format"] = response_format
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                logger.info(f"Nemotron completion successful. Tokens: {data.get('usage', {})}")
                return content
                
            except httpx.HTTPError as e:
                logger.error(f"Nemotron API error: {e}")
                raise
    
    async def extract_policy_rules(
        self,
        policy_text: str,
        policy_doc_id: str,
        scope: Dict[str, Any]
    ) -> Dict:
        """Extract structured rules from policy text using Nemotron"""
        
        from .prompts.policy_extract import POLICY_EXTRACT_PROMPT
        from .schemas.rules_schema import Ruleset
        from .json_repair import repair_json
        
        messages = [
            {
                "role": "system",
                "content": POLICY_EXTRACT_PROMPT
            },
            {
                "role": "user",
                "content": f"""Extract rules from this policy document.

Policy Document ID: {policy_doc_id}
Scope: {json.dumps(scope)}

Policy Text:
{policy_text[:8000]}  

Return ONLY valid JSON conforming to the Ruleset schema. No preamble, no markdown."""
            }
        ]
        
        raw_response = await self.complete(
            messages=messages,
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        # Repair JSON if needed
        json_str = repair_json(raw_response)
        ruleset_data = json.loads(json_str)
        
        # Validate against schema
        try:
            ruleset = Ruleset(**ruleset_data)
            return ruleset.model_dump()
        except ValidationError as e:
            logger.error(f"Ruleset validation failed: {e}")
            raise ValueError(f"Invalid ruleset schema: {e}")
    
    async def parse_preferences(
        self,
        preferences: List[Dict],
        emp_id: str
    ) -> List[Dict]:
        """Convert natural language preferences to structured constraints"""
        
        from .prompts.preference_parse import PREFERENCE_PARSE_PROMPT
        from .json_repair import repair_json
        
        messages = [
            {
                "role": "system",
                "content": PREFERENCE_PARSE_PROMPT
            },
            {
                "role": "user",
                "content": f"""Parse these employee preferences into constraint objects.

Employee ID: {emp_id}
Preferences: {json.dumps(preferences, indent=2)}

Return JSON array of Constraint objects. No preamble."""
            }
        ]
        
        raw_response = await self.complete(
            messages=messages,
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        json_str = repair_json(raw_response)
        result = json.loads(json_str)
        
        return result.get("constraints", [])
    
    async def explain_schedule(
        self,
        shift: Dict,
        employee: Dict,
        demand: Dict,
        constraint_hits: List[Dict],
        policy_citations: List[Dict]
    ) -> Dict:
        """Generate natural language explanation for a shift assignment"""
        
        from .prompts.explain_schedule import EXPLAIN_SCHEDULE_PROMPT
        from .schemas.explanation_schema import Explanation
        from .json_repair import repair_json
        
        messages = [
            {
                "role": "system",
                "content": EXPLAIN_SCHEDULE_PROMPT
            },
            {
                "role": "user",
                "content": f"""Explain why this shift was assigned.

Shift: {json.dumps(shift, indent=2)}
Employee: {json.dumps(employee, indent=2)}
Demand at this time: {json.dumps(demand, indent=2)}
Constraint hits: {json.dumps(constraint_hits, indent=2)}
Policy citations: {json.dumps(policy_citations, indent=2)}

Return JSON explanation object. Be concise and cite policies."""
            }
        ]
        
        raw_response = await self.complete(
            messages=messages,
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        json_str = repair_json(raw_response)
        explanation_data = json.loads(json_str)
        
        try:
            explanation = Explanation(**explanation_data)
            return explanation.model_dump()
        except ValidationError as e:
            logger.warning(f"Explanation validation warning: {e}")
            return explanation_data
    
    async def suggest_relaxations(
        self,
        infeasibility_report: Dict,
        ruleset: Dict,
        context: Dict
    ) -> List[Dict]:
        """Suggest minimal rule relaxations when schedule is infeasible"""
        
        from .prompts.relaxations import RELAXATION_PROMPT
        from .schemas.relax_schema import RelaxationSuggestions
        from .json_repair import repair_json
        
        messages = [
            {
                "role": "system",
                "content": RELAXATION_PROMPT
            },
            {
                "role": "user",
                "content": f"""The optimizer returned INFEASIBLE. Suggest minimal relaxations.

Infeasibility Report: {json.dumps(infeasibility_report, indent=2)}
Current Ruleset: {json.dumps(ruleset, indent=2)}
Context: {json.dumps(context, indent=2)}

Return ranked relaxation suggestions with impact analysis. JSON only."""
            }
        ]
        
        raw_response = await self.complete(
            messages=messages,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        json_str = repair_json(raw_response)
        suggestions_data = json.loads(json_str)
        
        try:
            suggestions = RelaxationSuggestions(**suggestions_data)
            return suggestions.suggestions
        except ValidationError as e:
            logger.warning(f"Relaxation validation warning: {e}")
            return suggestions_data.get("suggestions", [])
    
    async def generate_audit_summary(
        self,
        events: List[Dict],
        week_id: str
    ) -> str:
        """Generate natural language summary of audit events"""
        
        messages = [
            {
                "role": "system",
                "content": "You are an audit report generator. Summarize scheduling events clearly and professionally."
            },
            {
                "role": "user",
                "content": f"""Summarize these scheduling audit events for week {week_id}.

Events: {json.dumps(events[:50], indent=2)}  

Provide a 3-5 sentence executive summary highlighting:
- Total AI-generated shifts
- Manager edits and violations
- Key compliance issues
- Overall scheduling health"""
            }
        ]
        
        summary = await self.complete(
            messages=messages,
            temperature=0.4,
            max_tokens=500
        )
        
        return summary.strip()


# Singleton instance
_client: Optional[NemotronClient] = None

def get_nemotron_client() -> NemotronClient:
    """Get or create Nemotron client singleton"""
    global _client
    if _client is None:
        _client = NemotronClient()
    return _client
