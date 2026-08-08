import re
from pathlib import Path

md = Path(r'C:\Capstone2026\su26-sep490_g70\03-Design\Report4_Software_Design_Specification.md').read_text(encoding='utf-8')

def analyze_plantuml(block, name):
    lines = [l.strip() for l in block.splitlines() if l.strip() and not l.strip().startswith('@')]
    participants = set()
    for l in lines:
        for pat in [
            r'participant\s+"([^"]+)"',
            r'participant\s+(\S+)',
            r'actor\s+"([^"]+)"',
            r'actor\s+(\S+)',
            r'database\s+"([^"]+)"',
            r'database\s+(\S+)',
        ]:
            m = re.search(pat, l, re.I)
            if m:
                participants.add(m.group(1).strip())
    msg_pat = re.compile(r'\S+\s*(?:->>|->|-->>|-->>|-->)\s*\S+')
    messages = [l for l in lines if msg_pat.search(l) and not l.lower().startswith('note')]
    blocks = re.findall(r'\b(alt|else|opt|loop|par|break|critical|group)\b', block, re.I)
    text_lower = block.lower()
    flags = {
        'validation': any(k in text_lower for k in ['valid', 'validate', 'invalid', '400', '422']),
        'error_paths': any(k in text_lower for k in ['error', 'fail', 'exception', '403', '401', '404', '500']) or 'else' in blocks,
        'multiple_services': sum(1 for p in participants if 'service' in p.lower()) >= 2,
        'repo_db': any(k in text_lower for k in ['repository', 'repo', 'database', 'db', 'postgres', 'redis', 'jpa']),
    }
    return {
        'name': name,
        'participants': len(participants),
        'participant_list': sorted(participants),
        'messages': len(messages),
        'control_blocks': len(blocks),
        'block_types': blocks,
        'flags': flags,
    }

sections = [
    ('2.1 Login', r'### 2\.1 Login', r'### 2\.2 '),
    ('2.13 Create Booking', r'### 2\.13 Create Booking', r'### 2\.14 '),
    ('2.35 Lock Operation Plan', r'### 2\.35 Lock Operation Plan', r'### 2\.36 '),
    ('2.54 Ingest Telemetry', r'### 2\.54 Ingest Telemetry', r'### 2\.55 '),
]

results = []
for name, start_pat, end_pat in sections:
    m = re.search(start_pat, md)
    m2 = re.search(end_pat, md[m.end():]) if m else None
    chunk = md[m.start():m.end()+m2.start()] if m and m2 else ''
    blocks = re.findall(r'`plantuml\s*(.*?)`', chunk, re.S | re.I)
    if not blocks:
        blocks = re.findall(r'@startuml\s*(.*?)@enduml', chunk, re.S | re.I)
    # narrative: 2.x.2 section text outside plantuml
    narrative = re.sub(r'`plantuml.*?`', '', chunk, flags=re.S|re.I)
    alt_mentions = len(re.findall(r'\b(alt|alternative|if |else|error|invalid|fail)\b', narrative, re.I))
    step_mentions = len(re.findall(r'^\s*\d+\.', narrative, re.M))
    for block in blocks:
        r = analyze_plantuml(block, name)
        r['narrative_alt_mentions'] = alt_mentions
        r['numbered_steps_in_section'] = step_mentions
        r['section_chars'] = len(chunk)
        results.append(r)
        print(name, r)

# all sequence diagrams count
all_blocks = re.findall(r'`plantuml\s*(.*?)`', md, re.S | re.I)
seq_blocks = [b for b in all_blocks if 'sequence' in b.lower() or '->>' in b or 'participant' in b.lower()]
print('Total plantuml blocks:', len(all_blocks))
print('Likely sequence blocks:', len(seq_blocks))
if seq_blocks:
    agg = [analyze_plantuml(b, 'all') for b in seq_blocks]
    print('Avg participants:', sum(a['participants'] for a in agg)/len(agg))
    print('Avg messages:', sum(a['messages'] for a in agg)/len(agg))
    print('Avg control_blocks:', sum(a['control_blocks'] for a in agg)/len(agg))
