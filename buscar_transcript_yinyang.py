import json

transcript_path = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\.system_generated\logs\transcript.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        data = json.loads(line)
        content = data.get('content', '')
        if isinstance(content, str) and ('amarill' in content.lower() and 'yin' in content.lower()):
            step = data.get('step_index')
            src = data.get('source')
            print(f"Step {step} ({src}): {content[:150]}...")

