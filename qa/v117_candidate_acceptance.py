from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright
root=Path.cwd()
fixtures=json.loads((root/os.getenv('GCC_LAYOUT_FIXTURES', 'qa/p0-layout/v8_markup_snapshot.json')).read_text())
failures = []
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('GCC_CHROMIUM'),args=['--no-sandbox'])
 for width in (1440,390,320):
  page=b.new_page(viewport={'width':width,'height':900})
  page.goto((root/os.getenv('GCC_LAYOUT_BUILD', 'PLAY_v117.html')).as_uri())
  for key,fixture in fixtures.items():
   page.evaluate('''f=>{const el=id=>document.getElementById(id);const d=el('g8dialog');if(d.open)d.close();
     for(const part of ['stage','hud','dialog'])el({stage:'g8stage',hud:'g8hud',dialog:'g8dialogContent'}[part]).innerHTML=f[part];
     if(f.dialog){d.dataset.prompt=f.prompt||'';d.showModal();}else delete d.dataset.prompt;
     const walker=document.createTreeWalker(el('g8app'),NodeFilter.SHOW_TEXT);
     while(walker.nextNode()){const n=walker.currentNode;n.nodeValue=n.nodeValue.replaceAll('Mumbai Indians','Royal Challengers Bengaluru').replaceAll('Sachin Tendulkar','Chaminda Vaas-Perera');}
     el('g8stage').querySelectorAll('.gccuiLiveSide').forEach((side,index) => {
       side.querySelector('h2').textContent = 'Royal Challengers Bengaluru';
       side.querySelector(':scope > div > strong').textContent = index === 0 ? '0/0' : '287/2';
       side.querySelector(':scope > div > strong').classList.remove('gccuiWaitingScore');
     });
     const card = el('g8dialogContent');
     const innings = card.querySelectorAll('.gcc-scoreinnings');
     const scores = ['0/0', '287/2'];
     const overs = ['0.0 overs', '20.0 overs'];
     innings.forEach((section,index) => {
       const heading = section.querySelector('header h2');
       const score = section.querySelector('header strong');
       const detail = score.querySelector('small');
       heading.textContent = index === 0 ? 'Royal Challengers Bengaluru' : heading.textContent;
       score.firstChild.nodeValue = scores[index] + ' ';
       detail.textContent = '(' + overs[index] + ')';
       const name = section.querySelector('tbody tr td');
       if (name) name.textContent = 'Chaminda Vaas-Perera';
     });
   }''',fixture)
   if key == 'matchPlayback':
    assert page.locator('.gccuiLiveSide > div > strong').all_text_contents() == ['0/0', '287/2']
   if key == 'result-scorecard':
    assert page.locator('.gcc-scoreinnings header strong').all_text_contents() == ['0/0 (0.0 overs)', '287/2 (20.0 overs)']
   for table in page.locator('.gcc-scoreinnings .g8table, .gcc-crease table').all():
    if table.is_visible():
     assert table.evaluate("""el => {
        const header = [...(el.tHead?.rows[0]?.cells || [])];
        const row = [...(el.tBodies[0]?.rows[0]?.cells || [])];
        if (header.length !== row.length) return false;
        return header.every((cell,i) => {
         const a = cell.getBoundingClientRect(), b = row[i].getBoundingClientRect();
         return Math.abs(a.left-b.left) <= 1 && Math.abs(a.right-b.right) <= 1;
        });
     }"""), (width,key,'score table columns')
   if fixture['dialog']:
    focus_in_dialog = "document.querySelector('#g8dialog').contains(document.activeElement)"
    assert page.evaluate(focus_in_dialog), (width, key, 'initial modal focus')
    page.keyboard.press('Tab')
    if page.evaluate("document.activeElement === document.body"):
     page.keyboard.press('Tab')
    assert page.evaluate(focus_in_dialog), (width, key, 'modal focus')
   if key == 'season-prepare':
    body = page.locator('#g8dialog .g8modalbody')
    assert body.evaluate("el => getComputedStyle(el).backgroundColor") == 'rgb(238, 233, 239)'
    for summary in body.locator('.g8disclosure > summary').all():
     assert summary.evaluate("el => getComputedStyle(el).color") == 'rgb(49, 39, 57)'
   if key == 'review':
    assert page.locator('.gccuiReview .g8contributors .g8eyebrow').first.evaluate(
     "el => getComputedStyle(el).color") == 'rgb(116, 53, 30)'
   issues=page.evaluate('''()=>{const problems=[];const w=document.documentElement.clientWidth;if(document.documentElement.scrollWidth>w+1)problems.push('page scroll '+document.documentElement.scrollWidth);
      for(const el of document.querySelectorAll('#g8stage button,#g8dialog button,#g8hud button')) {
        const r=el.getBoundingClientRect();if(!r.width||!r.height)continue;
        let a=el.parentElement;while(a&&getComputedStyle(a).overflowX!=='auto'&&getComputedStyle(a).overflowX!=='scroll')a=a.parentElement;
        if(!a&&(r.right>w+2||r.left<-2))problems.push('offscreen '+el.textContent.trim().slice(0,60));
        if(el.scrollWidth>el.clientWidth+2)problems.push('button overflow '+el.textContent.trim().slice(0,60));
      }
      for(const header of document.querySelectorAll('.gcc-scoreinnings>header')) {
        const title=header.querySelector('h2').getBoundingClientRect(), score=header.querySelector('strong').getBoundingClientRect();
        const overlapX=Math.min(title.right,score.right)-Math.max(title.left,score.left);
        const overlapY=Math.min(title.bottom,score.bottom)-Math.max(title.top,score.top);
        if(overlapX>1&&overlapY>1)problems.push('overlapping scorecard heading');
        if(header.scrollWidth>header.clientWidth+2)problems.push('clipped scorecard heading');
      }
      return [...new Set(problems)];}''')
   if issues: failures.append((width,key,issues))
   page.screenshot(path=f'qa/acceptance/screens/{width}/{key}.png', animations='disabled', full_page=True)
  print(f'Checked {len(fixtures)} screens at {width}px',flush=True)
  page.close()

Path('qa/acceptance/layout-findings.json').write_text(json.dumps(failures,indent=2)+'\n')
assert not failures, failures
