"""Assemble reviewed bilingual blocks into a standalone article. No network calls."""
import argparse, base64, collections, html, json, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
sys.dont_write_bytecode=True
from annotate import annotate

def text(x):
    if not isinstance(x,str) or not x.strip():raise ValueError(f'Expected nonempty text, got {str(x)[:60]}')
    return x.strip()

def esc(x):return html.escape(str(x),quote=True)

def inline(x):
    s=esc(x).replace('\n','<br>')
    return re.sub(r'&lt;(/?(?:sub|sup|em|strong|i|b|code))&gt;',r'<\1>',s)

def dual(z,e,tag='span'):
    return f'<{tag} class="zh" lang="zh-CN">{z}</{tag}><{tag} class="en" lang="en">{e}</{tag}>'

def ui(z,e):return '<span class="ui">'+dual(z,e)+'</span>'

def paired(z,e,kind='para'):
    return f'<div class="paired anchor {kind}">'+dual(z,e,'div')+'</div>'

def both(x):
    if not isinstance(x,list) or len(x)!=2:raise ValueError(f'Expected [zh,en], got {str(x)[:60]}')
    return text(x[0]),text(x[1])

def shared(x):
    return dual(*map(inline,both(x))) if isinstance(x,list) else inline(x)

def mathml(s):
    if '<!' in s or '<?' in s:raise ValueError('Use plain MathML')
    node=ET.fromstring(s)
    allowed=set('math mrow mi mn mo ms mtext mfrac mspace msub msup msubsup munder mover munderover mroot msqrt mtable mtr mtd mstyle mpadded mmultiscripts mprescripts none mphantom'.split())
    attrs=set('display mathvariant mathsize stretchy largeop movablelimits lspace rspace width height depth linethickness columnalign rowalign rowspacing columnspacing accent accentunder fence separator form scriptlevel displaystyle'.split())
    for el in node.iter():
        el.tag=el.tag.removeprefix('{http://www.w3.org/1998/Math/MathML}')
        lang=el.attrib.pop('lang',None) if el.tag=='mtext' else None
        if el.tag not in allowed or set(el.attrib)-attrs:raise ValueError(f'Unsupported MathML {el.tag} {el.attrib}')
        if lang is not None:
            if lang not in ('zh-CN','en'):raise ValueError('Expected zh-CN or en for MathML text')
            el.set('lang',lang)
            el.set('class','zh' if lang=='zh-CN' else 'en')
        count={'mfrac':2,'msub':2,'msup':2,'msubsup':3,'mover':2,'munder':2,'munderover':3,'mroot':2}.get(el.tag)
        if count and len(el)!=count:raise ValueError('Check MathML children in '+el.tag)
    if node.tag!='math':raise ValueError('Use a math root')
    node.set('display','block')
    return ET.tostring(node,encoding='unicode',short_empty_elements=False)

expand='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5"/></svg>'
labels={'fig':('图','Figure'),'table':('表','Table'),'alg':('算法','Algorithm'),'eq':('式','Eq.')}
linkpat=re.compile(r'(?<![a-zA-Z])(?P<kind>Fig(?:ure)?s?\.?|Tables?|Algorithms?|Equations?|Eq\.?|图|表|算法|式)\s*(?P<opening>[（(])?(?P<num>[A-Z]?\d+(?:[.-]\d+)*)(?(opening)[）)])|\[(?:\d+[–,\s-]*)+\]',re.I)

class Reader:
    def __init__(self, folder, data):
        self.base=folder.resolve()
        self.data=data
        self.blocks=data['items']
        self.sources={}
        if (folder/'source.json').exists():
            self.sources=json.loads((folder/'source.json').read_text(encoding='utf-8'))['blocks']
        self.outline=[];self.index=[];self.links={};self.ids=[];self.audit=[]
        self.stats=collections.Counter()
        self.section=0
        for i,b in enumerate(self.blocks,1):
            if isinstance(b,list):
                z,e=both(b);b={'type':'p','zh':z,'en':e};self.blocks[i-1]=b
            k=b.get('type','p')
            if k not in {*labels,'h','p','ref','bullet','prompt','keywords','note'}:raise ValueError(f'Item {i}: unknown type {k}')
            self.stats[k]+=1
            id_=f'b{i}'
            if k=='h':
                level=int(b.get('level',1))
                if level not in (1,2,3):raise ValueError(f'Item {i}: level is 1, 2 or 3')
                if level==1:self.section+=1
                if self.section==0:raise ValueError('Begin headings at level 1')
                id_=f's{self.section}'+(f'-{i}' if level>1 else '')
            if k in labels or k=='ref':
                n=str(b.get('n','')).strip()
                if n:
                    if (k,n) in self.links:raise ValueError(f'Duplicate {k} {n}')
                    self.links[k,n]=id_
            self.ids.append(id_)
        if not self.section:raise ValueError('Add at least one top-level heading')
    def source(self,e):
        e=text(e)
        if re.fullmatch(r'@\d+\.\d+(?:\+\d+\.\d+)*',e):
            return ' '.join(self.sources[i] for i in e[1:].split('+'))
        return e
    def fmt(self,s):
        def anchor(k,n,label):
            dest=self.links.get((k,n))
            return label if not dest else f'<a href="#{dest}">{label}</a>'
        def repl(m):
            k=m['kind']
            if k is None:
                return '<span class="cite">'+re.sub(r'\d+',lambda v:anchor('ref',v[0],v[0]),m[0])+'</span>'
            k=k.lower()
            t='fig' if k=='图' or k.startswith('fig') else 'table' if k=='表' or k.startswith('tab') else 'alg' if k=='算法' or k.startswith('alg') else 'eq'
            return anchor(t,m['num'],m[0])
        return linkpat.sub(repl,inline(s))
    def image(self,filename,alt,eq=False):
        from PIL import Image
        path=(self.base/text(filename)).resolve()
        if self.base not in path.parents:raise ValueError('Keep images in the input folder')
        with Image.open(path) as pic:
            w,h=pic.size
            mime={'PNG':'png','JPEG':'jpeg','WEBP':'webp'}[pic.format]
            pic.verify()
        raw=base64.b64encode(path.read_bytes()).decode('ascii')
        if eq:w=int(min(w, max(100, w*96/float(self.current.get('dpi',240)))))
        dim=f'width="{w}"' if eq else f'width="{w}" height="{h}"'
        kind='eqpic' if eq else ('art portrait' if h > w*1.2 else 'art')
        return f'<img class="{kind}" {dim} alt="{esc(alt)}" src="data:image/{mime};base64,{raw}">'
    def table(self,b):
        def cell(v):
            # A spanned value represents one source cell, never a duplicated measurement.
            if not isinstance(v,dict):return v,1
            span=v.get('colspan',1)
            if type(span) is not int or not 1<=span<=1000:raise ValueError('Invalid colspan')
            return v['value'],span
        rows=b['rows']
        if len(rows)<2 or not rows[0]:raise ValueError('Provide header and data rows')
        cols=sum(cell(v)[1] for v in rows[0])
        tab=f'<div class="sidehint" hidden>'+ui('左右滑动查看完整表格　↔','Scroll horizontally for all columns　↔')+'</div><div class="scroll" tabindex="0"><table class="paper'+(' long' if cols>6 else ' compact' if cols<=3 else '')+'"><thead>'
        for j,row in enumerate(rows):
            if not isinstance(row,list):raise ValueError('Each table row must be a list')
            if j and len(row)==1 and cols>1 and not isinstance(row[0],dict):
                tab+=f'<tr class="group"><th colspan="{cols}"><span>{shared(row[0])}</span></th></tr>'
                continue
            cells=[cell(v) for v in row]
            width=sum(span for v,span in cells)
            if width!=cols:raise ValueError(f'Table row {j+1}, expected {cols} columns, got {width}')
            tab+='<tr>'
            for i,(v,span) in enumerate(cells):
                extra=f' colspan="{span}"' if span>1 else ''
                body=dual(*map(self.fmt,both(v))) if isinstance(v,list) else self.fmt(str(v))
                if i==0 or j==0:
                    tab+='<th scope="'+('row' if j else 'col')+'"'+extra+'>'+body+'</th>'
                else:
                    num=bool(re.fullmatch(r'[+–−.,%/\d±\s*-]+',str(v)))
                    tab+=f'<td class="{"numeric" if num else ""}"{extra}>'+body+'</td>'
            tab+='</tr>'
            if j==0:tab+='</thead><tbody>'
        return tab+'</tbody></table></div>'
    def block(self,b,id_):
        self.current=b
        t=b.get('type','p');n=esc(b.get('n',''))
        if t=='eq':
            if 'mathml' in b:body=mathml(b['mathml'])
            elif 'image' in b:body=self.image(b['image'],b.get('alt','Equation '+n),True)
            else:body=inline(text(b['formula']))
            number='('+n+')' if n else ''
            return f'<div id="{id_}" class="equation anchor"><div class="mathbox" tabindex="0"><div>{body}</div></div><span>{number}</span></div>'
        e=self.source(b['en'])
        if t=='ref':
            title='<div class="zh refzh" lang="zh-CN">'+inline(b['zh'])+'</div>' if b.get('zh') else ''
            return f'<ol class="refs"><li class="anchor" id="{id_}"><span class="idx">'+('['+n+']' if n else '')+'</span><div>'+title+'<div lang="en">'+inline(e)+'</div></div></li></ol>'
        z=text(b['zh'])
        if t=='h':
            lv=int(b.get('level',1));parent=id_.split('-')[0];tag=f'h{lv+1}'
            self.outline.append(f'<a href="#{id_}" class="lv{lv}" data-parent="{parent}">'+(f'<span class="navnum">{n}</span>' if n else '')+ui(esc(z),esc(e))+'</a>')
            return f'<{tag} class="anchor" id="{id_}">'+(f'<span class="num">{n}</span>' if n else '')+'<span>'+dual(inline(z),inline(e))+'</span></'+tag+'>'
        if t not in labels:
            def nums(s):return sorted(re.findall(r'\d+(?:\.\d+)?',s.replace(',','')))
            if nums(e)!=nums(z):self.audit.append(f'{id_}  {e[:60]}')
            return paired(self.fmt(z),self.fmt(e),{'p':'para','note':'tnote','keywords':'keywords'}.get(t,'para '+t))
        lz,le=labels[t];lz=(lz+' '+n).strip();le=(le+' '+n).strip()
        short=b.get('short') or [z.split('。')[0][:26],e.split('. ')[0][:65]]
        sz,se=both(short)
        self.index.append(f'<a class="lv2" href="#{id_}"><span class="navnum">'+ui(lz,le)+'</span>'+ui(esc(sz),esc(se))+'</a>')
        cz='<b>'+lz+'</b>　'+self.fmt(z);ce='<b>'+le+'</b>　'+self.fmt(e)
        caption=paired(cz,ce,'caption')
        note=paired(*map(self.fmt,both(b['note'])),'tnote') if b.get('note') else ''
        if t=='table' and 'rows' in b:
            original=''
            if b.get('source_image'):
                pic=self.image(b['source_image'],lz+' · '+sz+' / '+le+' · '+se)
                original=('<details class="original"><summary>'+ui('查看原表','View original table')+
                          '</summary><figure><button class="visual" aria-label="放大原表 / Enlarge original table">'+
                          pic+f'<span class="expand">{expand}</span></button></figure></details>')
            return (f'<section class="tabular anchor" id="{id_}"><div class="tabletop">{caption}'
                    f'<button class="wide" aria-label="展开表格 / Expand table">{expand}</button></div>'+
                    self.table(b)+note+original+'</section>')
        if t=='alg' and 'steps' in b:
            alg=f'<section class="algorithm" id="{id_}"><h4 class="anchor">'+dual(cz,ce)+'</h4>'
            for j,p in enumerate(b['steps'],1):
                if len(p)==3:label=shared(p[0]);p=p[1:]
                else:label=str(j)
                alg+='<div class="step anchor"><b>'+label+'</b>'+paired(*map(self.fmt,both(p)),'line')+'</div>'
            return alg+note+'</section>'
        pic=self.image(b['image'],sz+' / '+se)
        gloss='<details class="zh notes"><summary>图表内文字译文</summary><p>'+inline(b['gloss'])+'</p></details>' if b.get('gloss') else ''
        return f'<figure class="picture anchor" id="{id_}"><button class="visual" aria-label="放大 / Enlarge {esc(se)}">{pic}<span class="expand">{expand}</span></button><figcaption>{caption}</figcaption>{note}{gloss}</figure>'
    def render(self):
        d=self.data
        z,e=both(d['title'])
        brand=esc(d.get('journal','中英双语论文 · Bilingual Reader'))
        meta='<i></i>'.join(ui(*map(inline,both(v))) if isinstance(v,list) else inline(v) for v in d.get('meta',[]))
        out=[f'<div id="top" class="anchor mast"><div class="meta">{meta}</div><h1>'+dual(inline(z),inline(e))+'</h1>']
        if d.get('authors'):out.append('<div class="authors">'+shared(d['authors'])+'</div>')
        if d.get('affiliations'):
            out.append('<details class="aff"><summary>'+ui('作者单位与通信信息','Affiliations and contact')+'</summary>')
            for line in d['affiliations']:out.append('<div>'+shared(line)+'</div>')
            out.append('</details>')
        out.append('</div>')
        for j,(b,id_) in enumerate(zip(self.blocks,self.ids),1):
            try:out.append(self.block(b,id_))
            except Exception as exc:raise ValueError(f'Item {j} ({b.get("type","p")}): {exc}') from exc
        vals={'TITLE':esc(z),'TOC':''.join(self.outline),'INDEX':''.join(self.index),'ARTICLE':'\n'.join(out),'BRAND':brand,'FOOTER':brand}
        template=(Path(__file__).resolve().parents[1]/'assets/reader.html').read_text(encoding='utf8')
        return re.sub(r'@@([A-Z]+)@@',lambda m:vals[m[1]],template)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('paper',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    if a.output.suffix.lower()!='.html':p.error('Specify an .html output file')
    reader=Reader(a.paper.parent,json.loads(a.paper.read_text(encoding='utf8')))
    result=annotate(reader.render())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(result,encoding='utf8')
    print('Built',a.output,dict(reader.stats))
    if reader.audit:print('Check numeric tokens, including differences from units or number words:\n'+'\n'.join(reader.audit),file=sys.stderr)
