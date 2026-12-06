"""Verify scorebook navigation and extras at independently opened viewports."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('playable',type=Path);p.add_argument('--browser',required=True);p.add_argument('--evidence',required=True,type=Path);a=p.parse_args()
a.evidence.mkdir(parents=True,exist_ok=True)
rows=[]
with sync_playwright() as w:
 browser=getattr(w,a.browser).launch()
 for width in (320,390,480,481,600,768,1024,1440):
    p=browser.new_page(viewport={'width':width,'height':850},reduced_motion='reduce')
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    try:
        p.set_content(a.playable.read_text(),wait_until='domcontentloaded')
        p.wait_for_function('GCC8.read.storageReady()===true')
        p.evaluate('document.fonts.ready')
        p.evaluate('''() => {
            const dialog=document.getElementById('g8dialog');
            dialog.dataset.prompt='scorecard'; dialog.dataset.layout='detail';
            const clubs=[{name:'Melbourne Stars',abbr:'MEL',c:'#235b36'},{name:'Yorkshire',abbr:'YOR',c:'#315b91'}];
            const innings=clubs.map((club,i)=>({club,ink:'#fff',display:{score:'165/4',overs:'20.0'},extras:12,
                batting:[{player:{name:'Test batter'},dismissal:'not out',runs:80,balls:60,fours:8,sixes:2}],
                dnb:i?[]:['A very long player name','Muttiah Muralitharan','UnbrokenLongFixturePlayerName'],
                bowling:[{player:{name:'Test bowler'},overs:'4.0',runs:20,wickets:2,balls:24}],
                opposition:clubs[1-i].name,fall:[{wicket:1,runs:30,overs:'4.1'}]}));
            GCCV9.renderDialog(document.getElementById('g8dialogContent'),{title:'Match scorecard',body:{kind:'scorebook',innings,tieBreak:{}}});
            dialog.showModal();
        }''')
        nav=p.locator('.gccScorebookJump')
        data=nav.evaluate("""e=>{const r=n=>n.getBoundingClientRect(),s=n=>getComputedStyle(n);return {overflow:e.scrollWidth-e.clientWidth,groups:[...e.children].map(g=>({left:r(g).left,right:r(g).right,top:r(g).top,bg:s(g).backgroundColor,buttons:[...g.querySelectorAll('button')].map(b=>({height:r(b).height,width:r(b).width,top:r(b).top,overflow:b.scrollWidth-b.clientWidth,font:s(b).fontSize}))}))}}""")
        assert data['overflow']<=1 and len(data['groups'])==2,(width,data)
        for g in data['groups']:
            assert g['left']>=-1 and g['right']<=width+1 and len(g['buttons'])==2,(width,data)
            b,c=g['buttons'];assert all(v['height']>=48 and v['overflow']<=1 and v['font']=='14px' for v in (b,c)),(width,data)
            assert abs(b['width']-c['width'])<=1 and abs(b['top']-c['top'])<=1,(width,data)
        if abs(data['groups'][0]['top']-data['groups'][1]['top'])<=1:
            assert abs(data['groups'][0]['buttons'][0]['top']-data['groups'][1]['buttons'][0]['top'])<=1,(width,data)
        extras=p.locator('.gcc-extras').evaluate_all("""(rs,narrow)=>rs.every(e=>{const t=e.querySelector('.gcc-extras-total'),d=e.querySelector('.gcc-extras-dnb'),r=n=>n.getBoundingClientRect();return e.scrollWidth<=e.clientWidth+1&&getComputedStyle(t).whiteSpace==='nowrap'&&(!d||(narrow?r(d).top>=r(t).bottom:r(d).left>r(t).right))})""",width<=480)
        assert extras,(width,'extras')
        nav.locator('button').first.focus()
        assert nav.locator('button').first.evaluate('e=>e===document.activeElement')
        nav.screenshot(path=str(a.evidence/f'scorebook-nav-{width}.png'))
        assert not errors,errors
        rows.append({'width':width,**data,'extras':extras});print('PASS scorebook navigation',width,flush=True)
    finally:p.close()
 browser.close()
(a.evidence/'geometry.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==8
