"""BLEU-4 и косинус частот слов, Python 3."""
import re, math, html
from pathlib import Path
from collections import Counter
def tokens(s):
    return re.findall(r"[a-z0-9]+",s.lower())
def grams(a,n):
    return Counter(tuple(a[i:i+n]) for i in range(len(a)-n+1))
def metrics(a,b):
    x,y=Counter(a),Counter(b)
    cos=sum(x[k]*y[k] for k in x)/math.sqrt(sum(i*i for i in x.values())*sum(i*i for i in y.values()))
    score=1
    for n in range(1,5):
        h=grams(a,n)
        score*=sum((h & grams(b,n)).values())/sum(h.values())
    return 100*min(1,math.exp(1-len(b)/len(a)))*score**0.25,cos
ref=tokens(Path('reference_en.txt').read_text(encoding='utf8'))
out='<meta charset="utf-8"><style>body{max-width:740px;margin:3em auto;font:18px/1.6 Georgia}mark{color:#ae1631;background:#fff2ec}</style><h1>Перевод терминов</h1>Красным показаны отклонения от словаря и менее точные обозначения. Это редакционные замечания, не обязательно смысловые ошибки.'
for f in sorted(Path('raw').glob('*.txt')):
    s=f.read_text(encoding='utf8')
    a=s[:re.search('(?im)^.*?keywords.*',s).end()]
    print(f.stem,*['%.3f'%v for v in metrics(tokens(a),ref)],sep='|')
    marked=html.escape(s)
    for pattern in [r'criterion (?:of closeness|for closeness|for goodness of fit)',r'interpolating polynomial',r'APPROXIMATION (?:USING THE LEAST-SQUARES METHOD|USING LEAST-SQUARES FITTING|BY THE METHOD OF LEAST SQUARES)',r'a measure of (?:the )?goodness of fit']:
        marked=re.sub(pattern,r'<mark>\g<0></mark>',marked,flags=re.I)
    out+='<h2>'+f.stem+'</h2>'+marked.replace('\n','<br>')
Path('translations.html').write_text(out,encoding='utf8')
