"""核对敬拜手册（2015 版 PDF）摘引：摘引须为原书逐字子串，印刷页码须列于页面末尾。
用法：python3 tools/verify_pdf.py [页面...]"""
import re,json,sys,glob,html
P={int(k):v for k,v in json.load(open('data/pdf/pdf2015.json',encoding='utf-8'))['pages'].items()}
n=lambda s: re.sub(r'\s+','',s)
files=sys.argv[1:] or sorted(glob.glob('*.html'))
tot=bad=0
for f in files:
    t=open(f,encoding='utf-8').read()
    matches = list(re.finditer(r'<q class="pdfq" data-p="(\d+)" data-span="(\d+)">(.*?)</q>',t,re.S))
    footer = t.partition('id="page-sources"')[2]
    for m in matches:
        p,s,x=int(m.group(1)),int(m.group(2)),html.unescape(m.group(3))
        tot+=1; src=n(''.join(P.get(i,'') for i in range(p,p+s+1)))
        if n(x) not in src or f'data-pdf-page="{p}"' not in footer: bad+=1; print('BAD',f,p,x[:60])
    if t.count('class="pdfq"')!=len(matches): bad+=1; print('BAD metadata missing',f)
print('pdf quotes',tot,'bad',bad); sys.exit(1 if bad else 0)
