import json,random,re
import b_c4,b_c5
chs=[]
for m in (b_c4,b_c5):
    c=m.c
    rnd=random.Random(c.no*7)
    for q in c.mc:
        if not q['body']: q['body']='50超のアカウントを持つ組織でFirewall Managerを利用する。'
        ans=q['answer'] if isinstance(q['answer'],list) else [q['answer']]
        idx=list(range(len(q['choices']))); rnd.shuffle(idx)
        q['choices']=[q['choices'][i] for i in idx]
        new=sorted(idx.index(a-1)+1 for a in ans)
        q['answer']=new  # validate.js は単一選択でも配列を要求する
    chs.append(c.out())
json.dump({'chapters':chs},open('lecture-B.json','w'),ensure_ascii=False,indent=1)
# verify
d=json.load(open('lecture-B.json'));bad=0;np=0;no=0
for ch in d['chapters']:
    ids=set()
    for l in ch['lessons']:
        for p in l['pages']:
            np+=1;k=p['html'].count('class="key"')
            if not 3<=k<=5: print('KEY',p['id'],k);bad+=1
            if len(p['oxIds'])>2: print('OX',p['id']);bad+=1
            if p.get('diagram') and not (p['diagram'].startswith('@startuml') and p['diagram'].endswith('@enduml')): bad+=1
            if re.search(r'<(?!/?(p|h5|ul|li|table|tr|th|td|b)\b)',p['html'].replace('<b class','<b class')): print('TAG',p['id'])
    assert len(ch['mc'])<=10
    for q in ch['mc']:
        n=q['multi'];a=q['answer']
        assert isinstance(a,list) and len(a)==n and q['explain'] and all(1<=x<=len(q['choices']) for x in (a if isinstance(a,list) else [a]))
    for o in ch['ox']: assert o['explain']; 
    allids=[o['id'] for o in ch['ox']]+[q['id'] for q in ch['mc']]
    assert len(allids)==len(set(allids)); no+=len(ch['ox'])
    print(ch['no'],len(ch['lessons']),'lessons',sum(len(l['pages']) for l in ch['lessons']),'pages',len(ch['ox']),'ox',len(ch['mc']),'mc')
print('pages',np,'bad',bad,'diagrams',sum(1 for ch in d['chapters'] for l in ch['lessons'] for p in l['pages'] if 'diagram' in p))
