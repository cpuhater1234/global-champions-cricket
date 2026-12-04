import argparse
import hashlib, json, os
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description='Verify the exact Tier 2 playable in a real browser.')
parser.add_argument('playable', type=Path)
parser.add_argument('--browser', choices=('chromium','firefox','webkit'), required=True)
parser.add_argument('--sha256', required=True)
parser.add_argument('--evidence', type=Path, required=True)
args=parser.parse_args()
label=args.browser
playable=args.playable.resolve()
sha256=hashlib.sha256(playable.read_bytes()).hexdigest()
assert sha256==args.sha256
output=args.evidence/label
output.mkdir(parents=True,exist_ok=True)
rows=[]
errors=[]
with sync_playwright() as pw:
    browser=getattr(pw,label).launch(executable_path=os.environ.get('GCC_BROWSER') or None)
    page=browser.new_page(viewport={'width':1280,'height':800},reduced_motion='reduce')
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.add_init_script('let seed=101;Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);')
    page.goto(playable.as_uri())
    page.wait_for_function('GCC8.read.storageReady()===true')
    stage=page.locator('#g8stage')
    def go(action,*args):
        assert page.evaluate('([action,args])=>GCC8.dispatch(action,args)',[action,list(args)]),action
    def computed(selector, prop):
        return page.locator(selector).first.evaluate('(element, property)=>getComputedStyle(element).getPropertyValue(property)', prop)

    def contrast(selector, background_selector):
        return page.locator(selector).first.evaluate(r"""(element, backgroundSelector)=>{
          const luminance = rgb => rgb.match(/[\d.]+/g).slice(0,3).reduce((sum,channel,index)=>{
            const s=Number(channel)/255;
            return sum+[.2126,.7152,.0722][index]*(s<=.04045?s/12.92:((s+.055)/1.055)**2.4);
          },0);
          const ink=luminance(getComputedStyle(element).color);
          const paper=luminance(getComputedStyle(document.querySelector(backgroundSelector)).backgroundColor);
          return (Math.max(ink,paper)+.05)/(Math.min(ink,paper)+.05);
        }""",background_selector)

    def audit(screen):
        for width,height in [(1280,800),(390,844)]:
            page.set_viewport_size({'width':width,'height':height})
            checks={}
            if screen=='draft':
                assert computed('.gccV9Desk .gccPrimitiveScreenHeader','background-color')=='rgb(29, 38, 64)'
                assert computed('.gccV9Desk .gccPrimitiveScreenHeader','border-left-width')=='4px'
                assert computed('.gccuiPool .gccPrimitiveSectionHeader','background-color')=='rgb(29, 38, 64)'
            if screen=='xi':
                assert computed('.gccPrimitiveSelectionRail','border-left')=='3px solid rgb(234, 241, 255)'
                assert computed('.gccPrimitiveSelectionRail .gccPrimitiveActionBar','display')==('grid' if width==390 else 'flex')
            if screen in ('matchday','matchday-svg'):
                assert computed('.gccPrimitivePanel.gccuiFixture','background-color')=='rgb(30, 39, 66)'
                checks['decision_label_contrast']=contrast('.gccuiFixture .gccDecisionRailItem dt','.gccPrimitivePanel.gccuiFixture')
                assert checks['decision_label_contrast']>=7,checks
            if screen=='matchday-svg':
                crest=page.locator('.gccuiFixtureClub svg[data-qa-crest]')
                assert crest.is_visible()
                bounds=crest.bounding_box()
                assert bounds['width']>=24 and bounds['height']>=24,bounds
                checks['crest_contrast']=contrast('svg[data-qa-crest]','.gccuiFixtureClub')
                assert checks['crest_contrast']>=3,checks
            if screen=='finals-consequences':
                consequence='.gccuiFinalDecision > [data-v9-consequences]'
                assert page.locator(consequence).is_visible()
                assert computed(consequence,'background-color')=='rgb(30, 39, 66)'
                checks['consequence_contrast']=contrast(consequence+' .gccuiConsequenceCount',consequence)
                assert checks['consequence_contrast']>=7,checks
            if screen in ('draft','xi','matchday'):
                control=page.locator('.gccPrimitiveActionBar > button:enabled:visible').first
                # Enter keyboard modality before programmatic focus isolates the control under test.
                page.keyboard.press('Tab')
                control.focus()
                checks['keyboard_focus']=control.evaluate("""e=>({visible:e.matches(':focus-visible'),style:getComputedStyle(e).outlineStyle,width:getComputedStyle(e).outlineWidth})""")
                assert checks['keyboard_focus']=={'visible':True,'style':'solid','width':'3px'},(screen,width,checks)
            page.mouse.move(0,0)
            page.evaluate('''async()=>{await document.fonts.ready;document.activeElement?.blur();scrollTo(0,0);document.querySelector('dialog[open]')?.scrollTo(0,0);for(let i=0;i<4;i++)await new Promise(requestAnimationFrame)}''')
            data=page.evaluate('''() => {
              const style=(el,props)=>Object.fromEntries(props.map(name=>[name,getComputedStyle(el).getPropertyValue(name)]));
              const visible=el=>el.getBoundingClientRect().width>0&&el.getBoundingClientRect().height>0;
              const props=['display','background-color','border-top-width','border-left-width','border-left-color','border-radius','padding','gap','color','font-family','font-variant-numeric','grid-template-columns','overflow-x','outline-style','box-shadow'];
              const nodes=[...document.querySelectorAll('[data-v9-primitive], [data-v9-primitive] h1, [data-v9-primitive] h2, .gccDecisionRailGrid, .gccDecisionRailItem dt, [data-v9-primitive="action-bar"] > button')].filter(visible).map(el=>({type:el.dataset.v9Primitive||el.tagName,classes:el.className,text:el.textContent.trim().slice(0,80),width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height,overflow:el.scrollWidth-el.clientWidth,style:style(el,props)}));
              const artwork=[...document.querySelectorAll('#g8stage .gccV9PreviewBadge,#g8stage .g8badge,#g8hud .g8hudclub .g8badge')].filter(visible).map(el=>({text:el.textContent,svg:!!el.querySelector('svg'),img:el.querySelector('img')?.complete??null,width:el.getBoundingClientRect().width,height:el.getBoundingClientRect().height,style:style(el,['background-color','color'])}));
              const ratings=[...document.querySelectorAll('#g8stage .g8rowrating,#g8stage [data-v9-rating],#g8stage .gccInlineRating,#g8stage .gccRatingScore,#g8stage .gccRatingValue')].filter(visible).slice(0,4).map(el=>style(el,['font-family','font-variant-numeric']));
              const rules=[];
              function collect(list){
                for(const rule of list){
                  if(rule instanceof CSSStyleRule)rules.push(rule);
                  else if(rule instanceof CSSMediaRule&&matchMedia(rule.conditionText).matches)collect(rule.cssRules);
                  else if(rule instanceof CSSSupportsRule&&CSS.supports(rule.conditionText))collect(rule.cssRules);
                }
              }
              for(const sheet of document.styleSheets){try{collect(sheet.cssRules)}catch{}}
              const trace=[];
              const probes={'background-color':'rgb(4, 5, 6)','border-left-width':'13px','padding-top':'17.125px','display':'inline-grid','font-variant-numeric':'slashed-zero'};
              for(const el of [...document.querySelectorAll('[data-v9-primitive],.gccDecisionRailGrid')].filter(visible)){
                const matching=rules.filter(rule=>{try{return el.matches(rule.selectorText)}catch{return false}});
                for(const [prop,marker] of Object.entries(probes)){
                  for(const rule of matching){
                    if(!rule.style.getPropertyValue(prop))continue;
                    const original=rule.style.cssText;
                    rule.style.setProperty(prop,marker,rule.style.getPropertyPriority(prop));
                    const wins=getComputedStyle(el).getPropertyValue(prop)===marker;
                    rule.style.cssText=original;
                    if(wins){trace.push({primitive:el.dataset.v9Primitive||el.className,classes:el.className,prop,selector:rule.selectorText});break}
                  }
                }
              }
              return {trace,active:document.activeElement.tagName,overflow:document.documentElement.scrollWidth-innerWidth,nodes,artwork,ratings,fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>[f.family,f.weight])};
            }''')
            if screen in ('draft','xi','matchday'):
                assert data['active']=='BODY' and data['overflow']==0,data
                assert all(node['style']['outline-style']=='none' for node in data['nodes'] if node['type']=='BUTTON'),data
            rows.append({'screen':screen,'width':width,'height':height,'checks':checks,**data})
            page.screenshot(path=str(output/f'{screen}-{width}.png'),animations='disabled')
            print(label,screen,width,'focus',data['active'],'overflow',data['overflow'],'elements',len(data['nodes']),flush=True)
            (output/'cascade.json').write_text(json.dumps({'sha256':sha256,'browser':browser.version,'errors':errors,'rows':rows},indent=2))
    for action in ('play','world','revealAll','clubs'):go(action)
    stage.locator('[data-action=club]').first.click()
    for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft','skipPick'):go(action)
    audit('draft')
    for i in range(15):
        if i:go('skipPick')
        go('draftPlayer',json.loads(stage.locator('[data-action=draftPlayer]:enabled').first.get_attribute('data-args'))[0])
        if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
    go('team')
    for i in range(11):
        available=stage.locator('[data-action=select]:enabled')
        index=available.evaluate_all('bs=>bs.findIndex(b=>GCC8.R.isKeeper(GCC8.G.byId(JSON.parse(b.dataset.args)[0])))') if not i else 0
        go('select',json.loads(available.nth(max(0,index)).get_attribute('data-args'))[0])
    audit('xi')
    go('lodge')
    audit('matchday')
    # The shipped badge formatter uses abbreviations. Supply a test-only crest
    # through the actual Matchday data adapter, then restore normal career data.
    page.evaluate('''()=>{
      const original=GCC8.storyFixture;
      window.restoreFixtureBadge=()=>{GCC8.storyFixture=original};
      GCC8.storyFixture=(...args)=>{
        const fixture=original(...args);
        fixture.home={...fixture.home,colour:'#172141',ink:'#f1f5ff',
          badge:'<svg data-qa-crest role="img" aria-label="QA club crest" width="40" height="40" viewBox="0 0 40 40"><path fill="currentColor" d="M4 3h32v19c0 7-8 13-16 16C12 35 4 29 4 22z"/></svg>'};
        return fixture;
      };
    }''')
    go('careerSection','fixtures')
    go('careerSection','matchday')
    assert page.locator('svg[data-qa-crest]').count()==1
    audit('matchday-svg')
    page.evaluate('restoreFixtureBadge()')
    go('careerSection','fixtures')
    go('careerSection','matchday')
    for i in range(14):
        go('watchNext')
        if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
        start=page.get_by_role('button',name='Start match',exact=True)
        if start.is_visible():start.click()
        if stage.get_attribute('data-view')!='result':go('matchSkip')
        if not i:audit('results')
        go('matchday')
        if stage.get_attribute('data-view')=='team':go('lodge')
    go('postSeason')
    if stage.get_attribute('data-view')=='team':go('lodge');go('postSeason')
    if stage.get_attribute('data-view')=='finals':
        audit('finals')
        for i in range(2):
            go('simulateFinals')
            if page.locator('#g8dialog [data-action=tossBat]:visible').count():go('tossBat')
            start=page.get_by_role('button',name='Start match',exact=True)
            if start.is_visible():start.click()
            if stage.get_attribute('data-view')!='result':go('matchSkip')
            if stage.get_attribute('data-view')=='result':go('finalsReturn')
            go('advanceFinals' if not i else 'review')
    go('offseason')
    audit('offseason')
    go('offseasonPane','players')
    stage.locator('[data-action=trade]').first.click()
    trade=page.locator('[data-v9-trade-builder=react]')
    target=trade.locator('[data-input=tradeTarget]')
    target.select_option(target.locator('option[value]:not([value=""]):not([disabled])').first.get_attribute('value'))
    audit('trade')
    trade.locator('[data-action=propose]').click()
    audit('trade-review')
    page.keyboard.press('Escape')
    # Teams need a recorded consequence in a knockout match before this
    # component appears. Exercise that state with the production Finals renderer.
    page.evaluate('''()=>{
      const stage=document.querySelector('#g8stage');
      GCCV9.releaseStage(stage);
      stage.dataset.view='finals';
      stage.innerHTML='<div class="gccui gccuiFinals">'+GCCV9.finalsHeader({
        year:2008,name:'Finalists decided',actions:[],
        consequences:{events:[{label:'Selection concern',text:'Review the named XI.'}],urgent:0,concerns:1,positive:0}
      })+'</div>';
    }''')
    audit('finals-consequences')
    assert not errors,errors
