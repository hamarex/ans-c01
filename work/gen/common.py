import re
def conv(s):
    s=re.sub(r'§(.+?)§',r'<b class="key">\1</b>',s)
    s=re.sub(r'¦(.+?)¦',r'<b class="trap">\1</b>',s)
    return s
def ul(*items): return '<ul>'+''.join('<li>%s</li>'%i for i in items)+'</ul>'
def tbl(head,*rows):
    h='<tr>'+''.join('<th>%s</th>'%c for c in head)+'</tr>'
    return '<table>'+h+''.join('<tr>'+''.join('<td>%s</td>'%c for c in r)+'</tr>' for r in rows)+'</table>'
def h5(t): return '<h5>%s</h5>'%t
def p(t): return '<p>%s</p>'%t
def limit(h,mx=5):
    ms=list(re.finditer(r'<b class="key">(.*?)</b>',h))
    n=len(ms)
    if n<=mx: return h
    keep={round(i*(n-1)/(mx-1)) for i in range(mx)}
    out=[];last=0
    for i,m in enumerate(ms):
        out.append(h[last:m.start()]);out.append(m.group(0) if i in keep else m.group(1));last=m.end()
    out.append(h[last:]);return ''.join(out)
class Ch:
    def __init__(s,no,title):
        s.no=no;s.title=title;s.lessons=[];s.ox=[];s.mc=[];s.pn=0
    def lesson(s,title,sections=None):
        s.lessons.append({'id':'c%02d-l%02d'%(s.no,len(s.lessons)+1),'title':title,'sections':sections or [],'pages':[]})
        s.cur=s.lessons[-1]
    def page(s,title,html,ox=(),diagram=None):
        L=s.cur;pid='%s-p%02d'%(L['id'],len(L['pages'])+1)
        ids=[]
        for (t,a,e) in ox:
            oid='c%02d-ox-%03d'%(s.no,len(s.ox)+1)
            s.ox.append({'id':oid,'text':t,'answer':a,'explain':conv(e),'sec':title,'lesson':L['id']})
            ids.append(oid)
        pg={'id':pid,'title':title,'cont':False,'html':limit(conv(html)),'oxIds':ids}
        if diagram: pg['diagram']=diagram
        L['pages'].append(pg)
    def q(s,field,lead,body,choices,answer,explain,pages,multi=None,diagram=None):
        d={'id':'c%02d-ct-%03d'%(s.no,len(s.mc)+1),'chapter':field,'lead':lead,'body':body,'choices':choices,'answer':answer,'multi':multi if multi else 1,'explain':explain,'pages':pages}
        if isinstance(answer,list): d['multi']=len(answer)
        if diagram: d['diagram']=diagram
        s.mc.append(d)
    def out(s):
        for L in s.lessons:
            L['html']=''.join(pg['html'] for pg in L['pages'])
        n=sum(len(L['pages']) for L in s.lessons)
        return {'no':s.no,'title':s.title,'headingCount':len(s.lessons),'basePages':n,'lessons':s.lessons,'ox':s.ox,'mc':s.mc}
