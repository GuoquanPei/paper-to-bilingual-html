"""Produce a page ledger for reading, aligning and checking an English paper."""
from pathlib import Path
import argparse, json, re, subprocess
import fitz

def clean(s):
    return ' '.join(s.replace('\u00ad','').replace('ﬁ','fi').replace('ﬂ','fl').split())

def scan(src, dest, ocr=False):
    doc=fitz.open(src)
    if doc.needs_pass:
        raise ValueError("A readable, decrypted PDF is required")
    dest.mkdir(parents=True,exist_ok=True)
    blocks={}; pages=[]; ledger=[]
    for i,page in enumerate(doc,1):
        scale=min(1.75,1200/max(page.rect))
        page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,annots=False).save(dest/f'page-{i:03}.png')
        meta={'page':i,'size':list(page.rect)[2:],'rotation':page.rotation,'images':[], 'blocks':[]}
        pages.append(meta)
        ledger.append(f"\n=== {i}  {page.rect.width:.1f} × {page.rect.height:.1f} pt  rotation {page.rotation} ===")
        for j,img in enumerate(page.get_image_info(),1):
            r=fitz.Rect(img['bbox'])*page.rotation_matrix
            if r.width<12 or r.height<12: continue
            region=[round(c,2) for c in r]
            meta['images'].append(region)
            ledger.append(f"Image {i}.{j}  {img['width']} × {img['height']}  {region}")
        raw=[x for x in page.get_text('blocks',sort=False) if x[6]==0 and x[4].strip()]
        if sum(len(x[4]) for x in raw)<100:
            meta['sparse']=True
            ledger.append('CHECK: little selectable text. Inspect preview for scanned text, equations or plates.')
            if ocr:
                px=page.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False,annots=False)
                rr=subprocess.run(['tesseract','stdin','stdout','-l','eng'],input=px.tobytes('png'),capture_output=True,check=True)
                (dest/f'ocr-{i:03}.txt').write_bytes(rr.stdout)
        for j,b in enumerate(raw,1):
            key=f'{i}.{j}'
            region=[round(c,2) for c in fitz.Rect(b[:4])*page.rotation_matrix]
            text=clean(b[4])
            blocks[key]=text
            meta['blocks'].append({'id':key,'box':region,'lines':b[4].strip()})
            ledger.append(f"@{key} {region} {text}")
    (dest/'source.json').write_text(json.dumps({'name':src.name,'blocks':blocks,'pages':pages},ensure_ascii=False,indent=1),encoding='utf-8')
    (dest/'ledger.txt').write_text('\n'.join(ledger),encoding='utf-8')
    print(f"{len(doc)} pages, {len(blocks)} blocks. Verify reading order, line-end hyphens, and sparse pages: {[p['page'] for p in pages if p.get('sparse')]}")
    doc.close()

def crop(src,dest,coords,dpi):
    if not 72<=dpi<=900 or dest.suffix.lower()!='.png':raise ValueError('Use PNG and 72–900 dpi')
    doc=fitz.open(src)
    n=int(coords[0])
    if not 1<=n<=len(doc):raise ValueError('Page out of range')
    page=doc[n-1]
    rect=fitz.Rect(*map(float,coords[1:])) & page.rect
    if rect.is_empty:raise ValueError('Empty clip')
    scale=min(dpi/72,5500/max(rect.width,rect.height))
    px=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=rect,alpha=False,annots=False)
    dest.parent.mkdir(parents=True,exist_ok=True)
    px.save(dest)
    print(n,rect,px.width,px.height)
    doc.close()

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('pdf',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--ocr',action='store_true',help='Run local English OCR on sparse pages')
    a.add_argument('--clip',nargs=5,metavar=('PAGE','LEFT','TOP','RIGHT','BOTTOM'))
    a.add_argument('--dpi',type=int,default=240)
    opt=a.parse_args()
    if opt.clip:crop(opt.pdf,opt.out,opt.clip,opt.dpi)
    else:scan(opt.pdf,opt.out,opt.ocr)
