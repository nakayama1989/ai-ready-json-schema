import argparse
import json
import sys
from pathlib import Path
from .generator import JSONSchemaGenerator

def main():
    parser = argparse.ArgumentParser(
        description="ai-ready-json-schema: Generate OpenAI Structured Outputs JSON Schema from sample JSON."
    )
    parser.add_argument("file", help="Path to sample JSON file")
    parser.add_argument("-t", "--title", default="AIResponseSchema", help="Schema title")
    parser.add_argument("-o", "--output", help="Output file path (default: stdout)")
    args = parser.parse_args()

    json_path = Path(args.file).resolve()
    if not json_path.exists():
        print(f"Error: File '{json_path}' not found.", file=sys.stderr)
        sys.exit(1)

    try:
        content = json_path.read_text(encoding="utf-8")
        schema = JSONSchemaGenerator.generate_schema(content, title=args.title)
        formatted_json = json.dumps(schema, indent=2)

        if args.output:
            out_path = Path(args.output).resolve()
            out_path.write_text(formatted_json, encoding="utf-8")
            print(f"Schema successfully saved to: {out_path}")
        else:
            print(formatted_json)
    except Exception as e:
        print(f"Error generating schema: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
