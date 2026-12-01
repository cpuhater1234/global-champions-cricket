"""Check that functional roster tags and finals ground are native React, and dialogs reject HTML."""
import hashlib,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); assert hashlib.sha256(path.read_bytes()).hexdigest()==sys.argv[2]
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'))
    p=b.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(path.read_text(),wait_until='domcontentloaded');p.wait_for_function('!!window.GCCV9')
    assert p.evaluate("()=>!GCCV9.ownsDialog('<p>legacy</p>')&&!GCCV9.ownsDialog({kind:'unknown'})&&GCCV9.ownsDialog({kind:'guide'})&&GCCV9.ownsDialog({kind:'clubConfirm'})")
    assert p.evaluate("()=>{const h=document.createElement('div');try{GCCV9.renderDialog(h,{title:'Invalid',body:'<p>legacy</p>'});return false}catch(e){return h.childNodes.length===0&&e.message==='Unsupported dialog presentation'}}")
    print('PASS string and unknown dialog rejection before DOM mutation',flush=True)
    assert p.evaluate("""() => {
        const host = document.createElement('div');
        for (const [screen, props] of [['toString', {}], ['season', null]]) {
            if (GCCV9.ownsStage(screen, props)) return false;
            try { GCCV9.renderStage(host, screen, props); return false; }
            catch (error) { if (error.message !== 'Unsupported stage presentation') throw error; }
        }
        return !host.hasChildNodes();
    }""")
    print('PASS invalid stage input rejected before mounting a React root', flush=True)
    p.evaluate('''()=>{const h=document.createElement('div');h.id='fixture';document.body.append(h);const player={id:3,name:'Fixture player',role:'BAT',roleLabel:'Batter',rating:{value:77,band:'solid',tone:'#fff'},status:[{text:'Good form'},{text:'OUT',tone:'alert'},{text:'Commitment active',tone:'promise'},{text:'<b>Literal</b>'}],full:false};GCCV9.renderStage(h,'team',{desk:{kicker:'2009',count:0,swapping:false},venue:{name:'Ground'},pane:'squad',bench:[player,{...player,id:4,status:[]}],order:[],brief:{decisions:[]}})}''')
    tag=p.locator('#fixture [data-v9-roster-status]'); assert tag.count()==1
    assert tag.locator('>span').all_text_contents()==['Good form','OUT','Commitment active','<b>Literal</b>']
    assert tag.locator('.g8pulsealert').inner_text()=='OUT' and tag.locator('.g8pulsepromise').inner_text()=='Commitment active'
    assert tag.locator('b').count()==0 and tag.locator('span').evaluate_all("es=>es.every(e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$')))")
    print('PASS native roster tag ownership, empty state, styling classes and literal text',flush=True)
    p.evaluate('''()=>{const h=document.querySelector('#fixture'),club={name:'Home',colour:'#333',ink:'#fff',label:'Home'};GCCV9.renderStage(h,'finals',{outcome:'',header:{year:2009,name:'Grand Final',actions:[]},bracket:{stage:'gf-ready',fixtures:[{home:club,away:{...club,name:'Away',label:'Away'}}],ground:{name:'Fixture Ground',trait:'Spin friendly',weather:'Dry'},stadium:''},footer:{played:0,note:'Fixture'}})}''')
    ground=p.locator('#fixture [data-v9-final-ground]');assert ground.count()==1 and 'Fixture Ground' in ground.text_content() and 'Spin friendly' in ground.text_content() and 'Dry' in ground.text_content()
    assert ground.locator('h3').evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    print('PASS native Grand Final ground note and data',flush=True)
    assert not errors,errors
    b.close()
