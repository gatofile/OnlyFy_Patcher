#!/usr/bin/env python3
"""OnlyFy 0.2.02: cosmetic surface refinement for the exact 0.2.01 test build."""
import argparse, copy, hashlib, shutil, struct, zipfile
from pathlib import Path
REFERENCE='1d660452ec17160950609440cc9447223ee4b804332a7f3bf384d6aabe33249a'
COLORS = {
    35603052:(0xff141414,0xff101010),35603068:(0xff212121,0xff1d1d1d),
    35603100:(0xff141414,0xff101010),35603116:(0xff2b2b2b,0xff242424),
    35603324:(0xff1f1f1f,0xff121212),35603340:(0xff2a2a2a,0xff222222),
    35603356:(0xff191919,0xff0d0d0d),35603372:(0xff1f1f1f,0xff141414),
    35604188:(0xff141414,0xff101010),35604204:(0xff212121,0xff1d1d1d),
    35604236:(0xff141414,0xff101010),35604252:(0xff2b2b2b,0xff242424),
    35605340:(0xff121212,0xff000000),35605532:(0xff121212,0xff101010),
    35607964:(0xff121212,0xff000000),35607980:(0xe6121212,0xe6000000),
    35610012:(0xff1b1b1b,0xff121212),35610028:(0xff232323,0xff202020),
    35610044:(0xff171717,0xff0d0d0d),35610060:(0xff1b1b1b,0xff141414),
    35615820:(0xff3a3a3a,0xff292929),
}
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def word(data,off,old,new):
    if struct.unpack_from('<I',data,off)[0]!=old:raise ValueError(f'Unexpected value at {off}')
    struct.pack_into('<I',data,off,new)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('target',type=Path);a=p.parse_args()
    if sha(a.source)!=REFERENCE:raise ValueError('Unsupported input: expected exact signed OnlyFy 0.2.01')
    if a.target.exists():raise FileExistsError(a.target)
    with zipfile.ZipFile(a.source) as z:
        resources=bytearray(z.read('resources.arsc'))
        for off,(old,new) in COLORS.items():word(resources,off,old,new)
        manifest=bytearray(z.read('AndroidManifest.xml'))
        word(manifest,63548,149442989,149442990)
        changes={'resources.arsc':resources,'AndroidManifest.xml':manifest}
        with zipfile.ZipFile(a.target,'x',allowZip64=False) as out:
            for e in z.infolist():
                if e.filename in changes:out.writestr(copy.copy(e),changes[e.filename])
                else:
                    with z.open(e) as f,out.open(copy.copy(e),'w') as g:shutil.copyfileobj(f,g,1024*1024)
        with zipfile.ZipFile(a.target) as out:
            assert out.testzip() is None and out.namelist()==z.namelist()
            for e in z.infolist():
                if e.filename not in changes:assert hashlib.sha256(z.read(e)).digest()==hashlib.sha256(out.read(e.filename)).digest(),e.filename
                else:assert out.read(e.filename)==changes[e.filename]
    print(f'Validated {len(COLORS)} cosmetic color changes and versionCode; all other archive entries unchanged.')
if __name__=='__main__':main()
