#!/usr/bin/env python3
"""Convert text to SVG path data using a local font (fontTools). Kerning via GPOS pair adjustments (format 1 & 2, first lookup set) is applied when --kern is given.
Usage: textpath.py --text "JAGA GLOBAL" --font /usr/share/fonts/opentype/inter/Inter-Bold.otf --size 100 --tracking 0.3 [--kern] [--x 0 --y 0]
Prints JSON: {d, width, capHeight, xHeight, ascender, descender, size, glyphs:[{char,x,adv}]}
y is the BASELINE. Path coordinates are SVG (y down)."""
import sys, json, argparse
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

def kern_table(font):
    k={}
    if 'GPOS' not in font: return k
    try:
        gpos=font['GPOS'].table
        for lookup in gpos.LookupList.Lookup:
            if lookup.LookupType!=2: continue
            for st in lookup.SubTable:
                if st.Format==1:
                    cov=st.Coverage.glyphs
                    for i,ps in enumerate(st.PairSet):
                        for pvr in ps.PairValueRecord:
                            v=getattr(pvr.Value1,'XAdvance',0) if pvr.Value1 else 0
                            if v: k.setdefault((cov[i],pvr.SecondGlyph),v)
                elif st.Format==2:
                    cov=st.Coverage.glyphs
                    c1=st.ClassDef1.classDefs; c2=st.ClassDef2.classDefs
                    for g1 in cov:
                        cl1=c1.get(g1,0)
                        for g2,cl2 in c2.items():
                            rec=st.Class1Record[cl1].Class2Record[cl2]
                            v=getattr(rec.Value1,'XAdvance',0) if rec.Value1 else 0
                            if v: k.setdefault((g1,g2),v)
    except Exception as e:
        print("kern warn:",e,file=sys.stderr)
    return k

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--text',required=True); ap.add_argument('--font',required=True)
    ap.add_argument('--size',type=float,default=100); ap.add_argument('--tracking',type=float,default=0.0,help='em units added after each glyph')
    ap.add_argument('--x',type=float,default=0); ap.add_argument('--y',type=float,default=0,help='baseline y')
    ap.add_argument('--kern',action='store_true'); ap.add_argument('--svg',action='store_true',help='print a standalone svg instead of json')
    a=ap.parse_args()
    font=TTFont(a.font); cmap=font.getBestCmap(); gs=font.getGlyphSet(); upem=font['head'].unitsPerEm; sc=a.size/upem
    hmtx=font['hmtx']; os2=font['OS/2']; hhea=font['hhea']
    kt=kern_table(font) if a.kern else {}
    cursor=0.0; ds=[]; glyphs=[]; prev=None
    for ch in a.text:
        if ord(ch) not in cmap: raise SystemExit(f"char {ch!r} missing in font")
        g=cmap[ord(ch)]
        if prev and (prev,g) in kt: cursor+=kt[(prev,g)]*sc
        pen=SVGPathPen(gs); tp=TransformPen(pen,(sc,0,0,-sc,a.x+cursor,a.y)); gs[g].draw(tp)
        d=pen.getCommands()
        if d: ds.append(d)
        glyphs.append({'char':ch,'x':round(a.x+cursor,3),'adv':round(hmtx[g][0]*sc,3)})
        cursor+=hmtx[g][0]*sc+a.tracking*a.size; prev=g
    width=cursor-a.tracking*a.size
    out={'d':' '.join(ds),'width':round(width,3),'capHeight':round(getattr(os2,'sCapHeight',0.7*upem)*sc,3),'xHeight':round(getattr(os2,'sxHeight',0.5*upem)*sc,3),
         'ascender':round(hhea.ascent*sc,3),'descender':round(hhea.descent*sc,3),'size':a.size,'glyphs':glyphs}
    if a.svg:
        cap=out['capHeight']; pad=a.size*0.1
        print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a.x-pad} {a.y-cap-pad} {width+2*pad} {cap+2*pad}"><path d="{out["d"]}" fill="#000"/></svg>')
    else:
        print(json.dumps(out))
main()
