from pathlib import Path
import re, textwrap
src = Path('docs/overseas_ai_live_action_short_drama_plan.md')
out = Path('docs/overseas_ai_live_action_short_drama_plan.pdf')
text = src.read_text(encoding='utf-8')
# minimal PDF using built-in CJK CID font STSong-Light
pages=[]
width,height=595,842
margin=54
font_size=11
leading=17
max_chars=34
lines=[]
for raw in text.splitlines():
    if raw.startswith('# '):
        lines.append(('title', raw[2:]))
        lines.append(('space',''))
    elif raw.startswith('## '):
        lines.append(('h2', raw[3:]))
    elif raw.startswith('### '):
        lines.append(('h3', raw[4:]))
    elif not raw.strip():
        lines.append(('space',''))
    else:
        indent = 2 if raw.startswith('- ') else 0
        s = raw
        # simple CJK-aware wrapping
        chunks = textwrap.wrap(s, width=max_chars-indent, break_long_words=True, replace_whitespace=False)
        for i,c in enumerate(chunks or ['']):
            lines.append(('body', '　'*indent + c))

def esc_utf16(s):
    return '<' + s.encode('utf-16-be').hex().upper() + '>'
content_pages=[]
y=height-margin
ops=[]
for kind,line in lines:
    size={'title':20,'h2':15,'h3':13,'body':font_size,'space':font_size}[kind]
    lead=24 if kind=='title' else 21 if kind=='h2' else 19 if kind=='h3' else leading
    if y < margin+lead:
        content_pages.append(ops); ops=[]; y=height-margin
    if kind!='space':
        ops.append(f'BT /F1 {size} Tf 1 0 0 1 {margin} {y} Tm {esc_utf16(line)} Tj ET')
    y -= lead
content_pages.append(ops)
objects=[]
def add(obj):
    objects.append(obj); return len(objects)
# placeholders
catalog=add('')
pages_obj=add('')
font=add('<< /Type /Font /Subtype /Type0 /BaseFont /STSong-Light /Encoding /UniGB-UCS2-H /DescendantFonts [4 0 R] >>')
desc=add('<< /Type /Font /Subtype /CIDFontType0 /BaseFont /STSong-Light /CIDSystemInfo << /Registry (Adobe) /Ordering (GB1) /Supplement 2 >> /DW 1000 >>')
page_ids=[]
for ops in content_pages:
    stream='\n'.join(ops).encode('latin1')
    cont=add(f'<< /Length {len(stream)} >>\nstream\n' + stream.decode('latin1') + '\nendstream')
    pid=add(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] /Resources << /Font << /F1 3 0 R >> >> /Contents {cont} 0 R >>')
    page_ids.append(pid)
objects[0]='<< /Type /Catalog /Pages 2 0 R >>'
kids = ' '.join(f'{pid} 0 R' for pid in page_ids)
objects[1]=f'<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>'

pdf = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
offsets=[]
for i,obj in enumerate(objects, start=1):
    offsets.append(len(pdf))
    pdf.extend(f'{i} 0 obj\n{obj}\nendobj\n'.encode('latin1'))
xref_pos=len(pdf)
pdf.extend(f'xref\n0 {len(objects)+1}\n0000000000 65535 f \n'.encode('latin1'))
for off in offsets:
    pdf.extend(f'{off:010d} 00000 n \n'.encode('latin1'))
pdf.extend(f'trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n'.encode('latin1'))
out.write_bytes(pdf)
print(f'Wrote {out} ({len(page_ids)} pages, {len(pdf)} bytes)')
