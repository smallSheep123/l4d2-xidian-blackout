"""Check local pressure decisions independently of native Director RNG."""
if __package__:
    from .focus_cases import INTRO
else:
    from focus_cases import INTRO

CHASE=INTRO+r"""
local d=Human(4,jobs[required[0]].at)
d.bot=true
roster.append(d)
a.at=jobs[required[0]].at
b.at=a.at+Vector(96,0,0)
bot.at=a.at+Vector(-110,0,0)
Press(required[0])
check(paperRun && paperLeg==0 && index==required[1],"paper not held")
wall=true
wakes <- []
function RushVictim(h,r){wakes.append(r)}
function nearbyPack(n,moving){
    for(local j=0;j<n;j++){
        local z=Human(200+j,jobs[required[0]].at+Vector(360+j*27,0,0))
        z.speed=moving?191.0:0.0
        crowd.append(z)
    }
}
function runFor(n){for(local j=0;j<n;j++)tick(0.25)}
"""
def cases():
    checks=[]
    def test(name,code):
        checks.append((9,'pack / '+name,CHASE+code))
    test('healthy fallback and legal distances',r"""
        runFor(22)
        check(sequence>=6 && sequence<=13,"no compact first group")
        foreach(i,t in paperRecent){
            local v=coves[i]
            foreach(h in roster)check((h.at-v).Length()>=580,"spawned on a survivor")
            check(!Shelter(v) && fabs(a.at.z-v.z)<=86,"wrong area")
        }
        runFor(20)
        check(sequence<=13 && !Fired("director.ForcePanicEvent"),"stacked native event")
    """)
    test('low difficulty ceiling',r"""
        packEasy=true
        runFor(42)
        check(sequence>0 && sequence<=6,"easy group")
    """)
    test('native queue wins then local fallback',r"""
        Director.pending=8
        runFor(18)
        check(sequence==0,"queue doubled")
        Director.pending=0
        runFor(12)
        check(sequence>=3,"quiet road after draining")
        Director.pending=6
        local before=sequence;runFor(14)
        check(sequence==before && !paperLeft,"failed to yield mid-burst")
    """)
    test('already running',r"""
        nearbyPack(16,true)
        runFor(37)
        check(!sequence && !wakes.len() && paperRun,"group on top of native horde")
    """)
    test('idle crowd is roused without spawning',r"""
        nearbyPack(16,false)
        runFor(7)
        check(wakes.len()==1 && wakes[0]<360+12*27 && !sequence,"wake overshoot")
    """)
    test('open lawn all visible',r"""
        wall=false;runFor(40)
        check(sequence==0,"visible pop-in")
    """)
    test('switch, receipt, shelter',r"""
        runFor(12)
        wall=false;a.at=jobs[required[1]].at;b.at=a.at
        Press(required[1]);check(paperLeg==1 && !paperLeft,"wrong relay arc")
        a.at=jobs[required[2]].at;b.at=a.at
        tick();check(paperLeg==2 && exitState==1 && paperRun,"wrong receipt arc")
        wall=true;runFor(24)
        check(sequence>2,"no second route")
        local prev=sequence
        a.at=platform;b.at=platform;runFor(20)
        check(!paperRun && !paperLeft && sequence==prev && Fired("director.EndScript")==1,"pursued into shelter")
    """)
    for tag,setup in [('special','bot.held=true'),('hurt','a.health=15;b.health=19'),
            ('incap','b.down=true'),('car','CarAlarm()'),('dead','tick(0.9);bot.dead=true'),
            ('tank','local z=Human(28,departure);z.survivor=false;z.zombieType=8;roster.append(z)')]:
        test(tag,setup+r"""
            nearbyPack(7,false);runFor(27)
            check(sequence==0 && !wakes.len(),"no relief")
        """)
    test('after rescue',r"""
        b.held=true;runFor(8);b.held=false;runFor(12)
        check(!sequence,"no recovery period")
        runFor(40);check(sequence>0,"permanent suppression")
    """)
    test('no held timer after defeat',r"""
        tick(3.0);tick(212)
        check(!paperLeft && !paperRun && Fired("xd_final_cut.Trigger")==1,"leftover pack")
    """)
    for protected in ('','b.held=true','Director.pending=5','a.at=departure;b.at=departure'):
        checks.append((9,'road / '+protected,INTRO+r"""
            a.at=coves[coves.len()/2];b.at=a.at;bot.at=a.at
            wall=true;nextRush=0.0;nextSpawn=0.0
            """+protected+r"""
            for(local i=0;i<32;i++){clock+=0.25;Flank(clock,roster)}
            check("""+('sequence==0' if protected else 'sequence>=8 && sequence<=13')+r""","road pacing")
        """))
    return checks
