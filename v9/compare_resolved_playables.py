"""Compare a rebuilt candidate with its pre-extraction baseline."""
from html.parser import HTMLParser
from pathlib import Path
import hashlib
import sys
class Styles(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False); self.items=[]; self.current=None
    def handle_starttag(self,tag,attrs):
        if tag.lower()=='style': self.current=[]
    def handle_data(self,data):
        if self.current is not None: self.current.append(data)
    def handle_endtag(self,tag):
        if tag.lower()=='style' and self.current is not None:
            self.items.append(''.join(self.current).encode('utf-8')); self.current=None
def parse(path):
    p=Styles(); p.feed(Path(path).read_text(encoding='utf-8')); p.close(); return p.items
def main():
    before,after=map(Path,sys.argv[1:3]); a,b=before.read_bytes(),after.read_bytes()
    print('BASE SHA256',hashlib.sha256(a).hexdigest(),'bytes',len(a),flush=True)
    print('NEW  SHA256',hashlib.sha256(b).hexdigest(),'bytes',len(b),flush=True)
    sa,sb=parse(before),parse(after)
    print('STYLE COUNTS',len(sa),len(sb),flush=True)
    for i in range(max(len(sa),len(sb))):
        x=sa[i] if i<len(sa) else b''; y=sb[i] if i<len(sb) else b''
        if x!=y:
            n=0
            while n<min(len(x),len(y)) and x[n]==y[n]: n+=1
            print('STYLE DIFF',i,'old/new bytes',len(x),len(y),'old/new sha256',hashlib.sha256(x).hexdigest(),hashlib.sha256(y).hexdigest(),'first diff',n,'old',repr(x[max(0,n-40):n+80]),'new',repr(y[max(0,n-40):n+80]),flush=True)
    if a!=b:
        n=0
        while n<min(len(a),len(b)) and a[n]==b[n]: n+=1
        print('FIRST HTML DIFF',n,'old',repr(a[max(0,n-60):n+100]),'new',repr(b[max(0,n-60):n+100]),flush=True)
    assert a==b,'Resolved CSS ownership migration changed the playable bytes'
if __name__=='__main__': main()
