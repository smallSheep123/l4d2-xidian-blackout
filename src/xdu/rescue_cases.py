"""Drive the last pour and the mission clock with real positions on map 15."""
START=r"""
local a=Human(1,departure), b=Human(2,departure), c=Human(3,departure), d=Human(4,departure)
roster=[a,b,c,d]
tick()
function pump(n){for(local i=0;i<n;i++)tick()}
function pending(){
    check(exitState==3 && Fired("xd_radio.FinaleEscapeFinished")==0 &&
          Fired("xd_stats.RollStatsCrawl")==0 && focusNow=="truck","premature escape")
}
function win(){
    pump(10)
    check(exitState==4,"stranded survivors")
    Finish();FuelDone();Board();tick();Finish()
    check(Fired("xd_rescue.Enable")==1 && Fired("xd_rescue_entry.Enable")==1 &&
          Fired("xd_rescue.Disable")==1 && Fired("xd_rescue_entry.Disable")==1,"bad triggers")
    check(Fired("xd_radio.FinaleEscapeVehicleReadyForSurvivors")==1 &&
          Fired("xd_radio.FinaleEscapeFinished")==1 && Fired("xd_stats.RollStatsCrawl")==1 &&
          Fired("xd_black.Fade")==1 && Fired("xd_cue_rescue.EndHint")==1,"victory not unique")
    check(focusNow=="" && Fired("xd_focus_truck.StopGlowing")==1,"truck still highlighted")
}
Called();Depart()
for(local i=0;i<12;i++)FuelDone()
a.at=platform+Vector(154,145,0)
b.at=platform+Vector(478,145,0)
c.at=platform+Vector(304,30,0)
d.at=platform+Vector(310,260,0)
Board();Finish()
check(exitState==2 && Fired("xd_rescue.Enable")==0 && !Fired("xd_radio.FinaleEscapeFinished"),"only 12 cans")
FuelDone();Finish();pending()
"""


def cases():
    out=[]
    def add(name,code):
        out.append((15,'rescue / '+name,START+code))
    add('already around truck before enable', 'win()')
    add('opposite sides of both volumes', 'a.at=platform+Vector(-30,-68,0);b.at=platform;win()')
    add('roof and late arrival', 'a.at=platform+Vector(315,145,98);b.at=fuelPort;pump(14);pending();b.at=platform;win()')
    add('repeated output during ready', 'tick();Finish();tick();Finish();Finish();pending();win()')
    add('one player and three distant AI', '''
    b.bot=true;c.bot=true;d.bot=true;b.at=departure;c.at=fuelPort;d.down=true
    pump(5);pending();win()
    ''')
    add('two humans and stuck AI', 'c.bot=true;d.bot=true;c.at=departure;d.at=departure;win()')
    add('spectator and dead player', 'c.survivor=false;d.dead=true;d.at=departure;c.at=departure;win()')
    add('bots alone', 'a.bot=true;b.bot=true;c.bot=true;d.bot=true;pump(10);Finish();tick(2.);Finish();pending();d.bot=false;win()')
    add('no survivors', 'roster=[];pump(10);Finish();tick(2.);Finish();pending();roster=[a];win()')
    add('late join and handoff', 'roster=[a,b];pump(3);roster=[a,b,c];c.at=departure;pump(12);pending();c.bot=true;win()')
    add('disconnected straggler', 'd.at=departure;pump(12);pending();roster=[a,b,c];win()')
    add('regroup after leaving', 'pump(3);a.at=departure;tick();pending();a.at=platform;tick();pending();win()')
    for flag in ('held','down'):
        add('delayed rescue '+flag,f'''
        pump(3);d.{flag}=true;tick();Finish();pending()
        local before=chats.len();pump(15);pending()
        check(chats.len()==before,"repeated chat")
        d.{flag}=false;tick();pending();win()
        ''')
    for pos in ('platform+Vector(400,-90,0)','platform+Vector(154,145,250)',
                'platform+Vector(305,145,-70)','fuelPort','radioAt','departure'):
        add('exclude '+pos,f'd.at={pos};pump(12);Finish();pending();d.at=platform;win()')
    return out
