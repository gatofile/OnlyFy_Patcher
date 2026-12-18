#!/usr/bin/env python3
"""Change manifest installation identity for an authorized local appearance test.
No executable code, entitlement, authentication, or integrity-check modifications.
"""
import argparse, copy, hashlib, struct, zipfile, shutil
from pathlib import Path
OLD='com.spotify.music'
NEW='com.onlyfy.player'
MANIFEST='AndroidManifest.xml'

def sha(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def modify_manifest(b):
    assert struct.unpack_from('<HHI',b)==(3,8,len(b))
    t,h,size,count,styles,flags,start,style_start=struct.unpack_from('<HH6I',b,8)
    if (t,h,styles,flags,style_start)!=(1,28,0,0,0): raise ValueError('Unsupported manifest string pool')
    offsets=list(struct.unpack_from('<'+'I'*count,b,8+h))
    data=bytearray(b[8+start:8+size]); strings=[]
    for p in offsets:
        n=struct.unpack_from('<H',data,p)[0]
        if n&0x8000: raise ValueError('Long UTF16 string unsupported')
        strings.append(data[p+2:p+2+n*2].decode('utf-16le'))
    def get(i):return None if i==0xffffffff else strings[i]
    def add(s):
        if s in strings:return strings.index(s)
        raw=s.encode('utf-16le');i=len(strings);strings.append(s);offsets.append(len(data));data.extend(struct.pack('<H',len(raw)//2)+raw+b'\0\0');return i
    tail=bytearray(b[8+size:]); p=0; stack=[]; changes=[]
    while p<len(tail):
        t,h,size=struct.unpack_from('<HHI',tail,p)
        if size<8 or p+size>len(tail):raise ValueError('Invalid XML chunk')
        if t==0x102:
            _,n,ast,asz,ac,*_=struct.unpack_from('<II6H',tail,p+16);tag=get(n);parent=stack[-1] if stack else None;stack.append(tag)
            for i in range(ac):
                o=p+16+ast+i*asz;ns,n,raw,vs,r,vt,val=struct.unpack_from('<IIIHBBI',tail,o);attr=get(n);value=get(val) if vt==3 else None;new=None
                if tag=='manifest' and attr=='package':
                    if value!=OLD:raise ValueError('Unexpected original package')
                    new=NEW
                elif tag in ('application','activity','activity-alias') and attr=='label' and (tag=='application' or val==0x7f12030a):new='OnlyFy'
                elif tag=='provider' and parent=='application' and attr=='authorities':
                    if vt==1:
                        value={0x7f12240c:'com.spotify.music.partnerai',0x7f121b7f:'com.spotify.mobile.android.mediaapi'}.get(val)
                    if not value:raise ValueError('Unknown provider authority')
                    if value.startswith(OLD+'.'):new=NEW+value[len(OLD):]
                    else:new=NEW+'.'+value.rsplit('.',1)[-1]
                elif attr in ('permission','readPermission','writePermission','taskAffinity') or (tag in ('permission','uses-permission','uses-permission-sdk-23') and attr=='name'):
                    if value and value.startswith(OLD+'.'):new=NEW+value[len(OLD):]
                elif attr in ('name','targetActivity','backupAgent','appComponentFactory') and tag in ('application','activity','activity-alias','service','receiver','provider') and value and (value.startswith('.') or '.' not in value):
                    new=OLD+('.' if not value.startswith('.') else '')+value
                if new is not None and value!=new:
                    idx=add(new);struct.pack_into('<I',tail,o+8,idx);struct.pack_into('<B',tail,o+15,3);struct.pack_into('<I',tail,o+16,idx);changes.append((tag,attr,value,new))
        elif t==0x103: stack.pop()
        p+=size
    if stack:raise ValueError('Unbalanced XML')
    data.extend(b'\0'*((-len(data))%4));start=28+4*len(offsets);pool=struct.pack('<HH6I',1,28,start+len(data),len(offsets),0,0,start,0)+struct.pack('<'+'I'*len(offsets),*offsets)+data
    return struct.pack('<HHI',3,8,8+len(pool)+len(tail))+pool+tail,changes

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('target',type=Path);a=p.parse_args()
    if a.target.exists():raise FileExistsError(a.target)
    with zipfile.ZipFile(a.source) as z:
        new,changes=modify_manifest(z.read(MANIFEST))
        with zipfile.ZipFile(a.target,'x',allowZip64=False) as out:
            for e in z.infolist():
                if e.filename==MANIFEST:out.writestr(copy.copy(e),new)
                else:
                    with z.open(e) as f,out.open(copy.copy(e),'w') as g:shutil.copyfileobj(f,g,1024*1024)
        with zipfile.ZipFile(a.target) as out:
            assert out.testzip() is None and out.namelist()==z.namelist()
            for e in z.infolist():
                if e.filename!=MANIFEST: assert hashlib.sha256(z.read(e)).digest()==hashlib.sha256(out.read(e.filename)).digest(),e.filename
    for row in changes:print(row)
    print('Changed manifest only. Unsigned output:',a.target)
if __name__=='__main__':main()
