import re
from pathlib import Path
from docx import Document

doc_path = Path(r'C:\Capstone2026\su26-sep490_g70\Report4_Software Design Specification.docx')
doc = Document(str(doc_path))

def blips_in_para(p):
    n = 0
    for el in p._element.iter():
        if el.tag.split('}')[-1] == 'blip':
            n += 1
    return n

paras = [p.text.strip() for p in doc.paragraphs]
# feature blocks: 2.x Title until next 2.y at same level
features = []
i = 0
while i < len(paras):
    t = paras[i]
    if re.match(r'^2\.\d+\s+\S', t) and not re.match(r'^2\.\d+\.\d+', t):
        start = i
        title = t
        i += 1
        while i < len(paras):
            if re.match(r'^2\.\d+\s+\S', paras[i]) and not re.match(r'^2\.\d+\.\d+', paras[i]):
                break
            i += 1
        block = paras[start:i]
        has_seq = any('sequence diagram' in x.lower() for x in block)
        seq_idx = next((j for j,x in enumerate(block) if 'sequence diagram' in x.lower()), None)
        imgs_after_seq = 0
        if seq_idx is not None:
            abs_idx = start + seq_idx
            for j in range(abs_idx, min(abs_idx+6, len(doc.paragraphs))):
                imgs_after_seq += blips_in_para(doc.paragraphs[j])
        text_lines = [x for x in block if x and 'diagram' not in x.lower() or 'sequence' not in x.lower()]
        narrative_len = sum(len(x) for x in block if 'class diagram' not in x.lower() and 'sequence diagram' not in x.lower())
        features.append({
            'title': title,
            'paras': len(block),
            'has_seq': has_seq,
            'imgs_near_seq': imgs_after_seq,
            'narrative_chars': narrative_len,
            'subsections': [x for x in block if re.match(r'^2\.\d+\.\d+', x)],
        })
    else:
        i += 1

print('Feature sections (2.x):', len(features))
print('With sequence diagram heading:', sum(1 for f in features if f['has_seq']))
print('Avg imgs near seq (6 paras):', sum(f['imgs_near_seq'] for f in features if f['has_seq'])/max(1, sum(1 for f in features if f['has_seq'])))

# tables
print('Tables in doc:', len(doc.tables))
for ti, table in enumerate(doc.tables[:3]):
    rows = [[c.text.strip() for c in row.cells] for row in table.rows]
    print('Table', ti, 'rows', len(rows), 'sample', rows[0][:3] if rows else [])

# List all 2.x feature titles
print('\nAll 2.x features:')
for f in features:
    print(' ', f['title'][:70], '| seq:', f['has_seq'], '| imgs:', f['imgs_near_seq'], '| subs:', len(f['subsections']))

# Document title / intro
for j in range(min(30, len(paras))):
    if paras[j]:
        print('INTRO', j, paras[j][:120])
