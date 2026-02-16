"""
JSON repair utilities for handling malformed LLM outputs
"""

import re
import json
import logging

logger = logging.getLogger(__name__)


def repair_json(raw_text: str) -> str:
    """
    Attempt to repair common JSON formatting issues from LLM outputs.
    
    Common issues:
    - Markdown code fences (```json ... ```)
    - Preamble text before JSON
    - Trailing text after JSON
    - Missing quotes on keys
    - Single quotes instead of double quotes
    """
    
    # Strip whitespace
    text = raw_text.strip()
    
    # Remove markdown code fences
    if text.startswith("```"):
        # Find first { or [
        start_idx = min(
            text.find("{") if text.find("{") != -1 else len(text),
            text.find("[") if text.find("[") != -1 else len(text)
        )
        # Find last } or ]
        end_idx = max(
            text.rfind("}"),
            text.rfind("]")
        )
        if start_idx < end_idx:
            text = text[start_idx:end_idx+1]
    
    # Try to extract JSON object/array from surrounding text
    # Look for outermost { } or [ ]
    brace_start = text.find("{")
    bracket_start = text.find("[")
    
    if brace_start == -1 and bracket_start == -1:
        logger.error("No JSON structure found in text")
        raise ValueError("No JSON found in text")
    
    # Determine which comes first
    if brace_start != -1 and (bracket_start == -1 or brace_start < bracket_start):
        start_char = "{"
        end_char = "}"
        start_idx = brace_start
    else:
        start_char = "["
        end_char = "]"
        start_idx = bracket_start
    
    # Find matching closing bracket/brace
    end_idx = find_matching_bracket(text, start_idx, start_char, end_char)
    
    if end_idx == -1:
        logger.warning("Could not find matching closing bracket/brace")
        end_idx = len(text) - 1
    
    json_text = text[start_idx:end_idx+1]
    
    # Replace single quotes with double quotes (carefully)
    # This is tricky because single quotes might be inside strings
    # For now, simple replacement
    json_text = json_text.replace("'", '"')
    
    # Try to parse
    try:
        json.loads(json_text)
        return json_text
    except json.JSONDecodeError as e:
        logger.warning(f"JSON still invalid after repair: {e}")
        logger.debug(f"Repaired text: {json_text[:500]}")
        
        # Last resort: try to fix common issues
        # Fix trailing commas
        json_text = re.sub(r',\s*([}\]])', r'\1', json_text)
        
        # Try again
        try:
            json.loads(json_text)
            return json_text
        except json.JSONDecodeError:
            # Give up, return as-is and let caller handle
            logger.error("JSON repair failed")
            return json_text


def find_matching_bracket(text: str, start_idx: int, open_char: str, close_char: str) -> int:
    """Find the index of the matching closing bracket/brace"""
    depth = 0
    for i in range(start_idx, len(text)):
        if text[i] == open_char:
            depth += 1
        elif text[i] == close_char:
            depth -= 1
            if depth == 0:
                return i
    return -1


def extract_json_array(text: str) -> list:
    """Extract JSON array from text, with repair"""
    json_str = repair_json(text)
    try:
        data = json.loads(json_str)
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and len(data) == 1:
            # Sometimes LLM wraps array in object: {"results": [...]}
            key = list(data.keys())[0]
            if isinstance(data[key], list):
                return data[key]
        raise ValueError("Not a JSON array")
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to extract JSON array: {e}")
        raise


def extract_json_object(text: str) -> dict:
    """Extract JSON object from text, with repair"""
    json_str = repair_json(text)
    try:
        data = json.loads(json_str)
        if isinstance(data, dict):
            return data
        raise ValueError("Not a JSON object")
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to extract JSON object: {e}")
        raise


def validate_and_repair_ruleset(raw_text: str) -> dict:
    """
    Validate and repair a ruleset JSON from LLM.
    Performs structural validation and field presence checks.
    """
    from .schemas.rules_schema import Ruleset
    from pydantic import ValidationError
    
    # First, repair and parse JSON
    json_str = repair_json(raw_text)
    data = json.loads(json_str)
    
    # Try to validate with Pydantic
    try:
        ruleset = Ruleset(**data)
        return ruleset.model_dump()
    except ValidationError as e:
        logger.error(f"Ruleset validation failed: {e}")
        
        # Attempt to fix common issues
        if "ruleset_id" not in data:
            data["ruleset_id"] = "auto_generated_ruleset_001"
        
        if "scope" not in data:
            data["scope"] = {}
        
        if "version" not in data:
            data["version"] = "v1"
        
        if "status" not in data:
            data["status"] = "draft"
        
        if "rules" not in data:
            data["rules"] = []
        
        # Try validation again
        try:
            ruleset = Ruleset(**data)
            logger.info("Ruleset validation succeeded after repair")
            return ruleset.model_dump()
        except ValidationError as e2:
            logger.error(f"Ruleset validation failed even after repair: {e2}")
            raise ValueError(f"Invalid ruleset: {e2}")


# Quick test
if __name__ == "__main__":
    # Test markdown removal
    test1 = """```json
    {
        "key": "value"
    }
    ```"""
    
    print("Test 1:", repair_json(test1))
    
    # Test preamble
    test2 = """Here is the JSON output:
    {"key": "value"}
    That's the result."""
    
    print("Test 2:", repair_json(test2))
    
    # Test single quotes
    test3 = "{'key': 'value'}"
    print("Test 3:", repair_json(test3))
