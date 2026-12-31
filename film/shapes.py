import sys,math
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import pathops
def flat(font,glyph,n=9):
    gs=font.getGlyphSet();path=pathops.Path();gs[glyph].draw(path.getPen(glyphSet=gs));path.simplify(fix_winding=True,keep_starting_points=False)
    out=[];cur=[]
    for op,a in path.segments:
        if op=='moveTo':cur=[a[0]]
        elif op=='lineTo':cur.append(a[0])
        elif op=='qCurveTo':
            pts=list(a);s=cur[-1]
            for i in range(len(pts)-1):
                c=pts[i];e=pts[i+1] if i==len(pts)-2 else((c[0]+pts[i+1][0])/2,(c[1]+pts[i+1][1])/2)
                cur+=[((1-t)**2*s[0]+2*t*(1-t)*c[0]+t*t*e[0],(1-t)**2*s[1]+2*t*(1-t)*c[1]+t*t*e[1]) for t in(k/n for k in range(1,n+1))];s=e
        elif op=='curveTo':
            s=cur[-1];b,c,e=a
            cur+=[tuple((1-t)**3*s[i]+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*e[i] for i in(0,1)) for t in(k/n for k in range(1,n+1))]
        elif op in('closePath','endPath'):
            if len(cur)>2:out.append(cur if cur[0]!=cur[-1] else cur[:-1])
    return out
def area(c):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))/2
def inside(p,c):
    r=False
    for a,b in zip(c,c[1:]+c[:1]):
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:r=not r
    return r
def parts(cs):
    cs=sorted(cs,key=lambda c:-abs(area(c)));outs=[]
    for c in cs:
        depth=sum(inside(c[0],d) for d in cs if d is not c)
        if depth%2==0:outs.append((c,[]))
        else:
            for o in reversed(outs):
                if inside(c[0],o[0]):o[1].append(c);break
    return outs
if __name__=='__main__':
    serif,marks,sans,dest=sys.argv[1:5]
    f=instantiateVariableFont(TTFont(serif),{'wght':800,'opsz':11});cap=f['OS/2'].sCapHeight;cm=f.getBestCmap();lines=[]
    def put(name,ps,s,ox=0,oy=0):
        for o,hs in ps:
            lines.append(f'part {name}')
            for k,c in[('o',o)]+[('h',h) for h in hs]:lines.append(k+' '+' '.join(f'{(x-ox)*s:.5f} {(y-oy)*s:.5f}' for x,y in c))
    for ch in 'ABCDEFGHIKLMNOPQRSTUVWXY':
        if ord(ch) in cm:
            put(ch,parts(flat(f,cm[ord(ch)])),1/cap);lines.append(f'wide {ch} {f["hmtx"][cm[ord(ch)]][0]/cap:.5f}')
    n=TTFont(sans);nc=n.getBestCmap();em=n['head'].unitsPerEm
    for ch in sorted(set('github.com/juddisjudd/blood-drive')):
        put(ch,parts(flat(n,nc[ord(ch)],5)),1/em);lines.append(f'wide {ch} {n["hmtx"][nc[ord(ch)]][0]/em:.5f}')
    m=TTFont(marks);mc=m.getBestCmap();L=parts(flat(m,mc[0xE11E]))
    wheel=[(500+232*math.cos(2*math.pi*k/96),357+232*math.sin(2*math.pi*k/96)) for k in range(96)]
    put('logo',[(L[0][0],[wheel])],1/1000,500,357)
    put('wheel',[(wheel,L[0][1])]+L[1:],1/1000,500,357)
    put('arrow',parts(flat(m,mc[0xE300])),1/1000,0,900)
    open(dest,'w',newline='\n').write('\n'.join(lines)+'\n');print(len(lines),'lines; cap',cap)
