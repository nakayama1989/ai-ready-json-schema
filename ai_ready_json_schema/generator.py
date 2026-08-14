import json
from pathlib import Path
from typing import Dict, Any

MAX_DEPTH = 10
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

class JSONSchemaGenerator:
    @staticmethod
    def infer_type(val: Any, depth: int = 0) -> Dict[str, Any]:
        """Recursively infer JSON Schema types with security depth limits."""
        if depth > MAX_DEPTH:
            raise ValueError(f"Exceeded maximum JSON nesting depth ({MAX_DEPTH}). Potential DoS structure.")

        if val is None:
            return {"type": "null"}
        elif isinstance(val, bool):
            return {"type": "boolean"}
        elif isinstance(val, int):
            return {"type": "integer"}
        elif isinstance(val, float):
            return {"type": "number"}
        elif isinstance(val, str):
            return {"type": "string"}
        elif isinstance(val, list):
            if not val:
                return {"type": "array", "items": {}}
            item_schemas = [JSONSchemaGenerator.infer_type(item, depth + 1) for item in val[:10]]
            return {"type": "array", "items": item_schemas[0]}
        elif isinstance(val, dict):
            properties = {}
            required = []
            for k, v in val.items():
                if not isinstance(k, str):
                    continue
                properties[k] = JSONSchemaGenerator.infer_type(v, depth + 1)
                required.append(k)
            return {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False  # OpenAI Structured Outputs standard
            }
        return {"type": "string"}

    @classmethod
    def generate_schema(cls, json_str: str, title: str = "AIResponseSchema") -> Dict[str, Any]:
        """Generate OpenAI Structured Output compatible JSON Schema from JSON string."""
        if len(json_str.encode('utf-8')) > MAX_FILE_SIZE_BYTES:
            raise ValueError("Input JSON exceeds maximum file size limit (5MB).")

        data = json.loads(json_str)
        schema_body = cls.infer_type(data, depth=0)

        schema = {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "title": title,
            "type": schema_body.get("type", "object")
        }
        if "properties" in schema_body:
            schema["properties"] = schema_body["properties"]
            schema["required"] = schema_body.get("required", [])
            schema["additionalProperties"] = False

        return schema
