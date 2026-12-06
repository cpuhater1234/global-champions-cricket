"""Verify React DOM ownership and trade form reconciliation on the exact offline artifact."""
import hashlib
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
path=Path(sys.argv[1]); expected=sys.argv[2]
assert hashlib.sha256(path.read_bytes()).hexdigest()==expected
with sync_playwright() as w:
    browser=w.chromium.launch(executable_path=os.environ.get('GCC_CHROMIUM','/usr/bin/chromium'))
    p=browser.new_page(viewport={'width':390,'height':850})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(path.read_text(),wait_until='domcontentloaded')
    p.wait_for_function('!!window.GCCV9')
    # Isolated React root: fixtures verify component ownership, not engine dispatch.
    p.evaluate("""()=>{const host=document.createElement('div');host.id='decision-fixture';document.body.append(host);window.testDecision=(body)=>GCCV9.renderDialog(host,{title:'Decision test',body,player:false});}""")
    fixtures=[
        ({'kind':'swapChoices','context':'Swap context','metric':'Ability','outgoing':1,'options':[{'id':2,'name':'Replacement','detail':'Bowler','score':80,'tone':'#fff','unavailable':False}]},'[data-v9-xi-swap]','[data-action=swapSelectedWith]'),
        ({'kind':'tossChoice','pitch':'Dry conditions'},'[data-v9-toss]','[data-action=tossBat]'),
        ({'kind':'releaseReview','id':2,'name':'Player','before':15,'after':14,'vacancies':0,'nextVacancies':1,'warning':'Review the squad','remaining':1},'[data-v9-release]','[data-action=confirmRelease]'),
        ({'kind':'tradeReview','give':{'players':[{'id':1,'name':'A','role':'Batter'}],'picks':[]},'take':{'players':[{'id':2,'name':'B','role':'Bowler'}],'picks':[]},'impact':'','mid':False,'blocked':False},'[data-v9-trade-review]','[data-action=confirmTrade]'),
        ({'kind':'tradeOutcome','accepted':False,'message':'Offer declined'},'[data-v9-trade-outcome=declined]','[data-action=editTrade]'),
        ({'kind':'tradeOutcome','accepted':True,'message':'Offer accepted','incoming':['B'],'outgoing':['A'],'picksGiven':[],'picksReceived':[],'partner':'Club','tradesRemaining':1,'departuresRemaining':4},'[data-v9-trade-outcome=accepted]','[data-action=close]'),
        ({'kind':'drawReview','staying':14,'retired':1,'released':0,'vacancies':1,'rule':''},'[data-v9-draw-review]','[data-action=annualDraw]'),
        ({'kind':'finalCut','id':2,'count':16},'[data-v9-final-cut]','[data-action=confirmFinalCut]'),
    ]
    for data,root,action in fixtures:
        p.evaluate('body=>testDecision(body)',data)
        loc=p.locator('#decision-fixture '+root)
        assert loc.count()==1,(data,root)
        assert loc.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))"),root
        assert loc.locator(action).count(),(root,action)
        print('PASS native dialog fixture '+data['kind']+' '+str(data.get('accepted','')),flush=True)
    def field(key,selected,values):
        return {'input':key,'label':key,'selected':selected,'options':[{'value':v,'text':str(v) or 'Choose'} for v in values],'card':''}
    def builder(partner,selected,values):
        return {'kind':'tradeBuilder','context':'Trade context','rules':'Rules','partner':field('tradeClub',partner,['A','B']), 'status':'Trade status','sides':[{'kind':'give','label':'You give','icon':'','fields':[field('tradeOffer',1,['',1,2])]}, {'kind':'receive','label':'You receive','icon':'','fields':[field('tradeTarget',selected,values)]}], 'impact':'','blocked':not selected}
    p.evaluate('body=>testDecision(body)',builder('A',2,['',2,3]))
    root=p.locator('#decision-fixture [data-v9-trade-builder]')
    assert root.evaluate("e=>Object.keys(e).some(k=>k.startsWith('__reactFiber$'))")
    assert root.locator('[data-input=tradeTarget]').input_value()=='2'
    assert root.locator('[data-action=propose]').is_enabled()
    p.evaluate('body=>testDecision(body)',builder('B',None,['',4,5]))
    assert root.locator('[data-input=tradeClub]').input_value()=='B'
    assert root.locator('[data-input=tradeTarget]').input_value()==''
    assert root.locator('[data-action=propose]').is_disabled()
    p.evaluate('body=>testDecision(body)',builder('B',4,['',4,5]))
    assert root.locator('[data-input=tradeTarget]').input_value()=='4'
    assert root.locator('[data-action=propose]').is_enabled()
    assert not errors,errors
    print('PASS trade builder ownership, partner change, target reset and valid selection',flush=True)
    browser.close()
