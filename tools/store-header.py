"""The App Store page header, 5244 x 2950: the square at 10:10 with the bay behind, no labels and no low cloud.   python3 tools/store-header.py big  (without "big": a quick draft)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stage
st=stage.Stage(); big=len(sys.argv)>1
g=st.open('2027,5,12,10,9,30',(2622,1475) if big else (1311,738),2 if big else 1,'','clear',film=True); g.evaluate("""()=>{window.P=cityClock;cityFx.holdClock(true);__step(900,false,50);snapClock();document.body.classList.add('clean-ui');window.hideC=()=>{let n=0;for(const o of P.scene.children)if(o.renderOrder===5&&o.position.y>=22){o.layers.set(5);n++};return n}}""")
g.add_style_tag(content='body>*:not(canvas):not(#c){visibility:hidden!important}#c{visibility:visible!important}')
c="look(125,46,146,-.14,1.01)"
for i in range(2): print(g.evaluate(c+";hideC();__step(1,true,16)"))
g.evaluate("hideC();__step(1,true,1)"); g.screenshot(path=os.path.join(stage.ROOT, 'app/screens/store-2.0/header-5244x2950.png') if big else '/tmp/store-header.jpg',**({} if big else dict(type='jpeg',quality=88)),timeout=300000)
print(g.errs); st.close()
