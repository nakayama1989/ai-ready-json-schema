import unittest
import json
from ai_ready_json_schema.generator import JSONSchemaGenerator

class TestJSONSchemaGenerator(unittest.TestCase):
    def test_schema_generation(self):
        sample = '{"name": "Alice", "age": 30, "tags": ["admin", "dev"], "active": true}'
        schema = JSONSchemaGenerator.generate_schema(sample, title="UserSchema")
        
        self.assertEqual(schema["title"], "UserSchema")
        self.assertEqual(schema["type"], "object")
        self.assertIn("properties", schema)
        self.assertEqual(schema["properties"]["name"]["type"], "string")
        self.assertEqual(schema["properties"]["age"]["type"], "integer")
        self.assertEqual(schema["properties"]["active"]["type"], "boolean")
        self.assertEqual(schema["additionalProperties"], False)

    def test_depth_limit(self):
        nested = {}
        curr = nested
        for i in range(15):
            curr["level"] = {}
            curr = curr["level"]
        
        json_str = json.dumps(nested)
        with self.assertRaises(ValueError):
            JSONSchemaGenerator.generate_schema(json_str)

if __name__ == "__main__":
    unittest.main()
