import json,re,ch1,ch2,ch3
d={'chapters':[m.c.out() for m in (ch1,ch2,ch3)]}
json.dump(d,open('../lecture-A.json','w'),ensure_ascii=False,indent=1)
bad=[];ids=set();np=0
for ch in d['chapters']:
    oxids={o['id'] for o in ch['ox']}
    assert len(ch['mc'])<=10
    for L in ch['lessons']:
        for p in L['pages']:
            np+=1;n=p['html'].count('<b class="key">')
            if not 3<=n<=5: bad.append((p['id'],n))
            if len(p['oxIds'])>2: bad.append((p['id'],'ox'))
            if 'diagram' in p:
                s=p['diagram'];assert s.startswith('@startuml') and s.rstrip().endswith('@enduml') and '!include <awslib/AWSCommon>' in s
            for i in p['oxIds']: assert i in oxids
            assert p['id'] not in ids; ids.add(p['id'])
    for o in ch['ox']:
        assert o['explain'] and isinstance(o['answer'],bool); assert o['id'] not in ids; ids.add(o['id'])
    for q in ch['mc']:
        a=q['answer'];assert q['explain']; assert q['id'] not in ids; ids.add(q['id'])
        n=len(q['choices'])
        if isinstance(a,list): assert q['multi']==len(a) and all(1<=x<=n for x in a)
        else: assert 1<=a<=n and q['multi']==1
    print(ch['no'],len(ch['lessons']),sum(len(L['pages']) for L in ch['lessons']),len(ch['ox']),len(ch['mc']),sum('diagram' in p for L in ch['lessons'] for p in L['pages']))
print('pages',np,'bad',bad)
json.load(open('../lecture-A.json'))
