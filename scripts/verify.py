"""Check an HTML file just produced by build.py in offline desktop and mobile Chromium."""
import argparse, os, shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('html',type=Path);a.add_argument('--browser',help='Path to an available Chromium executable')
a.add_argument('--screens',type=Path,help='Optional directory for visual inspection')
args=a.parse_args()
if args.screens:args.screens.mkdir(parents=True,exist_ok=True)
def check_annotations(browser, page, width, errors):
    """Exercise an isolated copy. No test data are written into the deliverable."""
    page.goto(args.html.resolve().as_uri())
    assert page.locator('#r-count').inner_text()=='0', 'Expected a fresh generated paper'
    section=page.locator('main .para>.zh').first
    if not section.count():section=page.locator('main h1 .zh').first
    section.evaluate("""el=>{
      el.scrollIntoView({block:'center'});
      const range=document.createRange();
      range.selectNodeContents(el);
      const selection=getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
    }""")
    page.click('#r-add')
    note='阅读测试 <1> & “2”'
    page.fill('#r-text',note)
    page.click('#r-save')
    assert section.locator('mark.r-mark').count()
    page.click('[data-lang=en]')
    page.click('#r-toggle')
    page.click('#r-undo')
    assert page.locator('#r-count').inner_text()=='0'
    page.click('#r-redo')
    page.click('#r-items .r-excerpt')
    assert section.locator('mark.r-mark').first.is_visible()
    if page.locator('main .visual').count():
        page.locator('main .visual').first.click()
        page.click('#r-zoom-pen')
        page.click('[data-pen=ring]')
        box=page.locator('#viewer img').bounding_box()
        for k in [.29,.61]:
            page.mouse.move(box['x']+k*box['width'],box['y']+k*box['height'])
            if k==.29:page.mouse.down()
        page.mouse.up()
        page.click('#r-done')
        page.click('#in')
        assert page.locator('#viewer .r-layer path').count()==1
        page.click('#close')
        assert page.locator('main .r-layer path').count()==1
    count=page.locator('#r-count').inner_text()
    with TemporaryDirectory() as folder:
        page.click('#r-toggle')
        with page.expect_download() as out:page.click('#r-html')
        copy=Path(folder)/'export.html'
        out.value.save_as(copy)
        if not page.locator('#r-storage.problem').count():
            page.reload()
            assert page.locator('#r-count').inner_text()==count
        else:print('Browser storage unavailable, testing embedded copy alone')
        terms=(Path(__file__).resolve().parents[1]/'LICENSE').read_text(encoding='utf-8')
        assert terms in copy.read_text(encoding='utf-8'), 'Reader license missing in exported HTML'
        fresh=browser.new_page(offline=True,viewport=page.viewport_size)
        fresh.on('pageerror',lambda e:errors.append(str(e)))
        fresh.set_default_timeout(5000)
        fresh.goto(copy.as_uri())
        assert fresh.locator('#r-count').inner_text()==count
        fresh.click('#r-toggle')
        assert note in fresh.locator('#r-items').inner_text()
        assert fresh.locator('main .r-layer path').count()==int(count)-1
        fresh.close()
    assert not errors,errors
    print('Annotations OK:',width)

with sync_playwright() as pw:
    chrome=args.browser or os.environ.get('CHROMIUM_PATH')
    if not chrome and not Path(pw.chromium.executable_path).exists():chrome=shutil.which('chromium') or shutil.which('google-chrome')
    browser=pw.chromium.launch(executable_path=chrome,headless=True)
    for width,height in [(1366,900),(390,844)]:
        page=browser.new_page(offline=True,viewport={'width':width,'height':height})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(5000)
        page.goto(args.html.resolve().as_uri())
        page.evaluate('window.scrollTo(0,0)')
        page.evaluate('document.fonts.ready')
        if args.screens:page.screenshot(path=str(args.screens/f'cover-{width}.png'))
        info=page.evaluate("""()=>({
          missing:[...document.querySelectorAll('a[href^="#"]')].filter(x=>!document.getElementById(x.hash.slice(1))).map(x=>x.hash),
          broken:[...document.images].filter(x=>!x.naturalWidth).length,
          duplicate:document.querySelectorAll('[id]').length-new Set([...document.querySelectorAll('[id]')].map(x=>x.id)).size,
          incomplete:[...document.querySelectorAll('.paired')].filter(x=>!x.querySelector('.zh')?.textContent.trim()||!x.querySelector('.en')?.textContent.trim()).length,
          assets:[...document.querySelectorAll('[src]')].filter(x=>!x.getAttribute('src').startsWith('data:image/')).length
        })""")
        assert not any(info.values()),info
        heading=page.locator('main h2').nth(page.locator('main h2').count()//2)
        heading.evaluate('el=>el.scrollIntoView()')
        for mode in ['en','both','zh']:
            page.locator('[data-lang="'+mode+'"]').click()
            assert page.locator('html').get_attribute('data-mode')==mode
            assert page.locator('h1 .zh').is_visible()==(mode!='en')
            assert page.locator('h1 .en').is_visible()==(mode!='zh')
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+2')
            pos=heading.bounding_box()['y']
            if pos<0 or pos>height:print('Inspect scroll anchor',width,mode,pos)
            if mode=='both' and args.screens:page.screenshot(path=str(args.screens/f'parallel-{width}.png'))
        for button in ['.visual','.wide']:
            if not page.locator(button).count():continue
            page.locator(button).first.click()
            assert page.locator('#light').is_visible()
            if button=='.visual':
                page.locator('#in').click()
                assert page.locator('#viewer img').evaluate('el=>el.naturalWidth>0')
            page.locator('#close').click()
        assert not errors,errors
        print('OK:',width,info)
        check_annotations(browser,page,width,errors)
        page.close()
    browser.close()
