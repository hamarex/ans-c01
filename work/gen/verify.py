import json,re
d=json.load(open('../lecture-C.json'))
bad=0;npg=0;nox=0;nct=0
for c in d['chapters']:
    ids=set()
    assert len(c['mc'])<=10
    for l in c['lessons']:
        for p in l['pages']:
            npg+=1
            k=p['html'].count('class="key"')
            if not 3<=k<=5: print('KEY',p['id'],k,p['title']);bad+=1
            if len(p['oxIds'])>2: print('OX',p['id']);bad+=1
            if re.search(r'<(?!/?(p|h4|h5|ul|li|table|tr|th|td|b)[ >])',p['html']): print('TAG',p['id'],re.findall(r'<(?!/?(?:p|h4|h5|ul|li|table|tr|th|td|b)[ >])[^>]*>',p['html']));bad+=1
            if 'diagram' in p:
                assert p['diagram'].startswith('@startuml') and p['diagram'].rstrip().endswith('@enduml')
    oxs={o['id'] for o in c['ox']}; nox+=len(oxs)
    assert all(i in oxs for l in c['lessons'] for p in l['pages'] for i in p['oxIds'])
    assert all(o['explain'] for o in c['ox'])
    for q in c['mc']:
        nct+=1
        assert q['explain'] and q['id'] not in ids; ids.add(q['id'])
        n=len(q['choices'])
        if isinstance(q['answer'],list):
            assert q['multi']==len(q['answer']) and all(1<=a<=n for a in q['answer'])
        else: assert 1<=q['answer']<=n and 'multi' not in q
    print(c['no'],len(c['lessons']),sum(len(l['pages']) for l in c['lessons']),len(c['ox']),len(c['mc']))
print('pages',npg,'ox',nox,'ct',nct,'bad',bad)
