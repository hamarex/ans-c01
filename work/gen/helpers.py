import re
def K(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<b class="key">\1</b>', s)
    return s.replace('<code>','').replace('</code>','')
def tbl(rows):
    o='<table>'
    for i,r in enumerate(rows):
        tag='th' if i==0 else 'td'
        o+='<tr>'+''.join(f'<{tag}>{c}</{tag}>' for c in r)+'</tr>'
    return o+'</table>'
def ct(lead, body, choices, answer, explain, pages, multi=None, diagram=None):
    d=dict(lead=lead, body=body, choices=choices, answer=answer, explain=explain, pages=pages)
    if multi: d['multi']=multi
    if diagram: d['diagram']=diagram
    return d
