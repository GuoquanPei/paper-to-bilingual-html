"""Add the self-contained annotation UI to a trusted, previously generated reader."""
from pathlib import Path
import argparse,hashlib

def annotate(source):
    if 'id="r-data"' in source:
        raise ValueError('Reader already has annotations. Preserve existing notes.')
    if not all(key in source for key in ('id="modes"', 'id="viewer"', 'id="light"', 'class="toolbar"', '<main>', '</main>', '</body>')):
        raise ValueError('Unsupported HTML. Rebuild with the reader template first.')
    article=source.split('<main>',1)[1].split('</main>',1)[0]
    key=hashlib.sha256(article.encode('utf-8')).hexdigest()[:32]
    ui=(Path(__file__).resolve().parents[1]/'assets/markup.html').read_text(encoding='utf-8')
    # The exported reader keeps this comment when it serializes a new copy.
    license_text=(Path(__file__).resolve().parents[1]/'LICENSE').read_text(encoding='utf-8')
    if '--' in license_text:
        raise ValueError('License contains an invalid HTML comment delimiter')
    ui='<!-- Reader code license / 阅读器代码许可\n'+license_text+'-->\n'+ui
    before,sep,after=source.rpartition('</body>')
    return before+ui.replace('__PAPER_KEY__',key)+sep+after

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('reader',type=Path)
    a.add_argument('output',type=Path)
    opt=a.parse_args()
    if opt.output.suffix.lower()!='.html' or opt.reader.resolve()==opt.output.resolve():
        a.error('Choose a new .html file, keeping your original intact.')
    out=annotate(opt.reader.read_text(encoding='utf-8'))
    opt.output.parent.mkdir(exist_ok=True,parents=True)
    opt.output.write_text(out,encoding='utf-8')
