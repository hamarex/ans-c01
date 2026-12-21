import re,json
def conv(s):
    s=re.sub(r'\[\[(.+?)\]\]',r'<b class="key">\1</b>',s)
    s=re.sub(r'\{\{(.+?)\}\}',r'<b class="trap">\1</b>',s)
    return s
def UL(*items): return '<ul>'+''.join(f'<li>{i}</li>' for i in items)+'</ul>'
def P(s): return f'<p>{s}</p>'
def H(s): return f'<h5>{s}</h5>'
def T(head,*rows):
    h='<tr>'+''.join(f'<th>{c}</th>' for c in head)+'</tr>'
    r=''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>' for row in rows)
    return f'<table>{h}{r}</table>'
def D(body):
    return '@startuml\n!include <awslib/AWSCommon>\n'+body.strip()+'\n@enduml'
class Chap:
    def __init__(s,no,title): s.no=no;s.title=title;s.lessons=[];s.ox=[];s.mc=[]
    def lesson(s,title,sections): 
        l={'id':f'c{s.no:02d}-l{len(s.lessons)+1:02d}','title':title,'sections':sections,'pages':[]}
        s.lessons.append(l); return l
    def page(s,l,title,html,ox=(),diagram=None):
        pid=f"{l['id']}-p{len(l['pages'])+1:02d}"
        ids=[]
        for (t,a,e) in ox:
            oid=f'c{s.no:02d}-ox-{len(s.ox)+1:03d}'
            s.ox.append({'id':oid,'text':t,'answer':a,'explain':conv(e),'sec':title,'lesson':l['id']}); ids.append(oid)
        pg={'id':pid,'title':title,'cont':False,'html':conv(html),'oxIds':ids}
        if diagram: pg['diagram']=diagram
        l['pages'].append(pg)
    def ct(s,domain,lead,body,choices,answer,explain,pages):
        q={'id':f'c{s.no:02d}-ct-{len(s.mc)+1:03d}','chapter':domain,'lead':lead,'body':body,'choices':choices,'answer':answer,'multi':len(answer) if isinstance(answer,list) else 1,'explain':explain,'pages':pages}
        if not isinstance(answer,list): q['multi']=1
        s.mc.append(q)
    def out(s):
        for l in s.lessons: l['html']=''.join(p['html'] for p in l['pages'])
        pc=sum(len(l['pages']) for l in s.lessons)
        return {'no':s.no,'title':s.title,'headingCount':len(s.lessons),'basePages':pc,'lessons':s.lessons,'ox':s.ox,'mc':s.mc}
