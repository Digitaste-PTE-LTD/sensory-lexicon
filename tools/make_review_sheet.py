import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as gl
C='cmn eng jpn kor spa fra ita hin arb ind tha por rus deu tur'.split()
ZH=dict(zip(C,'普通话 英语 日语 韩语 西班牙语 法语 意大利语 印地语 阿拉伯语 印尼语 泰语 葡萄牙语 俄语 德语 土耳其语'.split()))
EN=dict(zip(C,'Mandarin,English,Japanese,Korean,Spanish,French,Italian,Hindi,Arabic,Indonesian,Thai,Portuguese,Russian,German,Turkish'.split(',')))
D='site/data/'; J=lambda p: json.load(open(p,encoding='utf-8'))
A=J(D+'anchors.json'); IT={i['id']:i for i in A['items']}
wb=Workbook(); ov=wb.active; ov.title='说明'
HF=Font(bold=True); HB=PatternFill('solid',fgColor='EFEBE2'); W=Alignment(wrap_text=True,vertical='top')
def head(ws,r,vals,widths):
    for i,(v,w) in enumerate(zip(vals,widths),1):
        c=ws.cell(r,i,v); c.font=HF; c.fill=HB; c.alignment=W; ws.column_dimensions[gl(i)].width=w
def put(ws,r,vals):
    for i,v in enumerate(vals,1):
        c=ws.cell(r,i,v); c.alignment=W
        if isinstance(v,str) and v[:1] in '=+-@': c.data_type='s'
rows=[]; ch=wb.create_sheet('Changes made')
head(ch,1,['Language','Kind','Entry','Part','New text','Reason'],[14,10,26,10,56,56]); cr=2
for c in C:
    LX={x['id']:x for x in J(D+f'lexicon-{c}.json')}; X=J(D+f'i18n-{c}.json') if os.path.exists(D+f'i18n-{c}.json') else {'items':{},'cards':{}}
    own={'cmn':'zh','eng':'en'}.get(c,'nat')
    ws=wb.create_sheet(EN[c]); ws.sheet_view.rightToLeft=False
    head(ws,1,['No.','Entry','Question','Our guess','Answer','Correct wording','What the atlas says now','English','Kind','Id'],[6,24,46,38,16,30,46,26,8,18]); ws.freeze_panes='C2'
    n=0
    for l in open(f'data/review/{c}/doubts.tsv',encoding='utf-8'):
        f=l.rstrip('\n').split('\t')
        if len(f)<5: continue
        n+=1
        if f[0]=='card' and f[1] in LX:
            x=LX[f[1]]; cd=X['cards'].get(f[1],{}); g=(x.get('gloss') or {})
            gl_=g.get(own) if own!='nat' else cd.get('gloss'); df=(x.get('def') or {}).get(own); nt=(x.get('note') or {}).get(own) if own!='nat' else cd.get('note')
            now='\n'.join(t for t in (gl_,df,nt) if t); put(ws,n+1,[n,x['w'],f[3],f[4],None,None,now,g.get('en'),'word',f[1]])
        else:
            i=IT.get(f[1],{}); name=X['items'].get(f[1]) or f[2]; put(ws,n+1,[n,name,f[3],f[4],None,None,name,i.get('en'),'food',f[1]])
    dv=DataValidation(type='list',formula1='"Keep,Change,Remove,Not sure"',allow_blank=True); ws.add_data_validation(dv); dv.add(f'E2:E{n+1}')
    k=0
    for l in open(f'data/review/{c}/fixes.tsv',encoding='utf-8'):
        f=l.rstrip('\n').split('\t')
        if len(f)<4: continue
        k+=1; e=LX[f[1]]['w'] if f[1] in LX else (IT.get(f[1],{}).get('en') or f[1])
        put(ch,cr,[EN[c],'word' if f[0]=='card' else 'food',e,f[2],f[3],f[4] if len(f)>4 else '']); cr+=1
    rows.append((ZH[c],EN[c],n,k,len(LX)))
ch.freeze_panes='A2'; wb.move_sheet('Changes made',offset=len(C))
head(ov,1,['语言','分页','待确认','已改','词条总数','已回答','审校人'],[14,16,10,10,12,10,24])
for r,(z,e,n,k,t) in enumerate(rows,2): put(ov,r,[z,e,n,k,t,f"=COUNTA('{e}'!E2:E{n+1})",None])
r=len(rows)+2; put(ov,r,['合计',None,f'=SUM(C2:C{r-1})',f'=SUM(D2:D{r-1})',f'=SUM(E2:E{r-1})',f'=SUM(F2:F{r-1})',None])
for i in range(1,8): ov.cell(r,i).font=HF
ov.freeze_panes='A2'
for i,t in enumerate(['怎么用：每种语言一页，发给一位母语者。每行一个问题，在 Answer 选一项，需要改就在 Correct wording 写正确的说法。','For reviewers: open the page of your language. Read the question, pick an answer, and write the correct wording if it should change. Our guess is only a guess.','Answer: Keep = right as it stands. Change = use the wording in the next column. Remove = nobody says this. Not sure = ask someone else.'],r+2):
    ov.cell(i,1,t)
wb.save('/tmp/rv/review.xlsx'); print(sum(x[2] for x in rows),sum(x[3] for x in rows),wb.sheetnames)
