"""Test the chapter 4 clock sequence in the assembled WebGL preview, including timeout and retry."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT=Path(__file__).resolve().parents[1]


def run(page):
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=True,
                                   args=['--enable-unsafe-swiftshader'])
        p=browser.new_page(viewport={'width':734,'height':454},reduced_motion='no-preference')
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        p.goto(page.resolve().as_uri()+'#9-paper')
        p.wait_for_function('typeof ready!=="undefined" && ready',timeout=65000)

        def check(expr):
            result=p.evaluate('Boolean('+expr+')')
            assert result,(expr,p.evaluate('[mode,retry,seconds,step,player.at,interact?.label,accessOpen]'))

        def use():
            p.wait_for_function('interact?.key==="E"',timeout=6000)
            p.keyboard.press('e')

        def check_reset():
            p.wait_for_function('!retry && step===chapter.required[0] && !document.body.classList.contains("cut")',timeout=11000)
            check('!accessOpen && seconds===-1 && dist(player.at,chapter.start)<9 && $("timer").hidden')
            check('!$("shade").style.backgroundColor && view.movers.xd_packet[2]<-30000 && !view.movers.xd_paper?.[2]')

        # Normal run. Inspect the HUD, complete the circuit and deliver.
        check('step===chapter.required[0] && seconds===-1 && mode===9 && !player.fly')
        for _ in range(2):
            p.keyboard.press('g')
            use()
            check('seconds>140 && seconds<=150 && !$("timer").hidden')
            check('view.movers.xd_paper[2]<-30000 && view.movers.xd_packet[2]<-30000 && !accessOpen')
        p.keyboard.press('g')
        p.wait_for_function('seconds===-1 && accessOpen',timeout=5000)
        check('$("timer").hidden && !phase() && view.movers.xd_packet[2]===0')
        # Direct bookmarks must not leave an old countdown in the next scene.
        p.evaluate('() => visitPin("site",chapter.required[1])')
        check('seconds>140 && step===chapter.required[1] && !accessOpen')
        p.evaluate('() => visitPin("door")')
        check('seconds===-1 && !phase() && accessOpen && view.movers.xd_packet[2]===0')
        p.evaluate('() => visitPin("site",0)')
        check('step===chapter.required[0] && seconds===-1 && !accessOpen && view.movers.xd_paper[2]===0')
        p.evaluate('() => visitPin("paper")')
        use()
        check('step===chapter.required[1] && seconds>140')
        check('paperSeconds===150 && seconds<=150')
        # Shorten only this browser run. Trigger timeout through the mission loop.
        p.evaluate('() => {seconds=.005;logic(.01);paused=true;}')
        check('retry>5.5 && seconds===-1 && document.body.classList.contains("cut") && $("timer").hidden')
        check('chapter.cut.shots.length===3 && chapter.cut.blasts.length===4')
        shots=p.evaluate("""() => {
           const states=[];
           for(const t of [.42,1.27,2.14,2.53,3.24,4.13,4.72,5.42]){
             retry=chapter.cut.duration-t;
             const q=cutPose(chapter.cut,t);
             draw();
             states.push([view.gl.getError(),q.bursts.length,q.eye,q.tint]);
           }
           return states;
        }""")
        assert all(x[0]==0 for x in shots) and sum(x[1]>0 for x in shots)>=4,shots
        assert shots[-1][3]=='rgba(2,2,2,1)' and len(set(tuple(x[2]) for x in shots))==8
        p.evaluate('() => {paused=false;}')
        check_reset()
        # A full-length replay and a skip with the keyboard and the mouse.
        p.evaluate('() => visitPin("timeout")')
        check_reset()
        for key in ['Escape','Space','Enter','r',None]:
            p.evaluate('() => visitPin("timeout")')
            check('retry>0')
            if key:
                p.keyboard.press(key)
            else:
                p.mouse.click(300,200)
            check_reset()
        p.emulate_media(reduced_motion='reduce')
        p.evaluate('() => {paused=true;visitPin("timeout");draw();}')
        check('calmCut && retry<.4 && $("shade").style.backgroundColor==="rgb(3, 3, 3)"')
        p.evaluate('() => {paused=false;}')
        check_reset()
        # Re-use the same local tab as a visitor following links from the plan.
        p.evaluate("location.hash='14-leftwc'")
        p.wait_for_function('mode===14 && !busy && interact?.label==="开门"',timeout=20000)
        check('Math.cos(player.yaw)>.98 && stallDoors.find(d=>d.id==="xd_wc_left").usable()')
        p.evaluate("location.hash='14-rightwc'")
        p.wait_for_function('mode===14 && !busy && Math.cos(player.yaw)<-.98 && interact?.label==="开门"')
        check('stallDoors.find(d=>d.id==="xd_wc_right").usable()')
        p.evaluate("location.hash='9-paper'")
        p.wait_for_function('mode===9 && !busy && step===chapter.required[0] && interact?.key==="E"')
        assert not errors,errors
        print(json.dumps(dict(chapter=4,steps=3,shots=3,blasts=4,frames=len(shots),
                              skips=5,reduced_motion=True,webgl_errors=errors)))
        browser.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('page',type=Path,nargs='?',default=ROOT/'dist'/'preview.html')
    run(parser.parse_args().page)
