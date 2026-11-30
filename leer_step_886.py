import json

with open(r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        obj = json.loads(line)
        if obj.get('step_index') in [884, 885, 886]:
            print(f"Step {obj.get('step_index')}:")
            print(obj.get('content', ''))
            for c in obj.get('tool_calls', []):
                print("Tool call:", c)

