"""Compare native draft interaction across WebKit versions and resize exposure."""
import argparse,json,os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from threading import Thread
from hashlib import sha256
from playwright.sync_api import sync_playwright
from check_responsive_layout import resize_viewport
p=argparse.ArgumentParser()
p.add_argument('playable',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--mode',choices=('fixed','resize'),required=True);p.add_argument('--seed',type=int,default=101);p.add_argument('--evidence',type=Path,required=True)
a=p.parse_args();a.evidence.mkdir(parents=True,exist_ok=True)
assert sha256(a.playable.read_bytes()).hexdigest()==a.sha256
def resources():
 rows=[]
 # Walk all descendants of this Python process, including differently named renderer workers.
 import subprocess
 entries={}
 for line in subprocess.check_output(['ps','-eo','pid=,ppid=,rss=,args='],text=True).splitlines():
  fields=line.split(maxsplit=3)
  if len(fields)==4:entries[int(fields[0])]=(int(fields[1]),int(fields[2]),fields[3])
 descendants={os.getpid()}
 while True:
  children={pid for pid,(ppid,_,_) in entries.items() if ppid in descendants}
  if children<=descendants:break
  descendants|=children
 for pid in sorted(descendants):
  if pid in entries:
   parent,rss,cmd=entries[pid]
   rows.append({'pid':pid,'parent':parent,'rss_kib':rss,'command':cmd[:180]})
 return rows
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=a.playable.resolve().parent))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as w:
 browser=w.webkit.launch()
 page=browser.new_page(viewport={'width':390,'height':850},reduced_motion='reduce')
 errors=[];crashes=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('crash',lambda _: (crashes.append(True),print('PAGE_CRASH',flush=True)))
 page.add_init_script("let seed="+str(a.seed)+";Math.random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)")
 page.goto(f'http://127.0.0.1:{server.server_port}/{a.playable.name}',wait_until='domcontentloaded')
 page.wait_for_function('GCC8.read.storageReady()===true');page.evaluate('document.fonts.ready')
 def go(action):assert page.evaluate('a=>GCC8.dispatch(a,[])',action),action
 def stress():
  if a.mode=='resize':
   for width in (320,390,768,1024,1440,390):resize_viewport(page,{'width':width,'height':850})
 def save_evidence(label, extra=None):
  row={'label':label,'processes':resources(),'errors':errors[:],'crashes':len(crashes),**(extra or {})}
  (a.evidence/(label+'.json')).write_text(json.dumps(row,indent=2))
  print('RESOURCE',json.dumps(row),flush=True)
 try:
  for action in ('play','world','revealAll','clubs'):go(action)
  page.locator('#g8stage [data-action=club]').first.click()
  for action in ('confirmClub','signingSkip','draftDraw','revealAll','beginDraft'):go(action)
  stress()
  for index in range(15):
   go('skipPick')
   pick=page.locator('#g8stage [data-action=draftPlayer]:enabled').first
   target=json.loads(pick.get_attribute('data-args'))[0]
   before=page.evaluate('GCC8.roster().map(p=>p.id)')
   save_evidence(f'pick-{index:02d}-before',{'target':target,'roster':before,'dom':page.evaluate('document.querySelectorAll("*").length')})
   pick.click(timeout=30000)
   after=page.evaluate('GCC8.roster().map(p=>p.id)')
   assert len(after)==len(before)+1 and target in after,(index,target,after)
   print('NATIVE_PICK_PASS',index,target,flush=True)
   if page.locator('#g8dialog[open]').count():page.keyboard.press('Escape')
   if index in (0,5,10):
    # Keep normal scout and squad interactions in both variants; only resize exposure differs.
    if page.locator('.gccuiPlayerScout').count():
     page.locator('.gccuiPlayerScout').first.click()
     page.locator('#g8dialog[open]').wait_for()
     stress()
     page.keyboard.press('Escape')
    page.locator('#g8stage [data-action=draftSquad]').click()
    page.locator('#g8dialog').get_by_role('button',name='Analysis',exact=True).click()
    stress()
    page.keyboard.press('Escape')
   assert not errors,errors
  go('team')
  assert page.evaluate('GCC8.roster().length')==15
  assert not errors and not crashes,(errors,crashes)
  save_evidence('completed',{'roster':page.evaluate('GCC8.roster().map(p=>p.id)')})
  print('PASS all 15 native selections and XI transition',flush=True)
 except Exception:
  save_evidence('failure')
  raise
 finally:browser.close()
server.shutdown()
