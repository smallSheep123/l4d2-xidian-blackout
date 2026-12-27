"""Building-specific reveals outside the occupied checkpoints.

Geometry is authored in the incoming facade's local frame, looking out
of the room. All fixed parts are reproduced on both maps. Where the
footpath meets the jamb obliquely, a chamfered steel panel can be seen
from the walk as well as straight on. Keep the native swing free.
"""
from .fixtures import rod
from .planar import wall


def fit(r):
    from .shelter import _Frame
    s=r.s
    i=r.index
    x,y,yaw=r.spec['ports'][0]
    f=_Frame(x,y,(yaw+180)%360,r.z)
    def piece(x,y,z,X,Y,Z,key,art=None,side=1):
        q=s.box(*f.volume(x,y,z,X,Y,Z),key,
                sides={f.face[side]:art} if art else None,
                mode='fit' if art else 'tile')
        q.full=q.visual_only=True
        return q
    def bar(a,b,w,key='wr_zinc',n=5):
        rod(s,f.point(*a),f.point(*b),w,key,n)
    def light(x,y,z,tone,radius):
        s.pools.append((*f.point(x,y,z),tone,radius))

    # Paint on the real pier. Each mark stops short of the conduit above
    # the door and the posted room ID. No free-standing black sign box.
    if i in (1,7,13) and r.entering:
        from source import HIDE
        l,h,z={1:(-112,-49,51),7:(-136,-85,86),13:(-119,-59,52)}[i]
        piece(8,l,z,9,h,z+h-l,HIDE,'scare_sh_soot' if i!=13 else 'scare_sh_refuge')
        light(53,-90,103,(60,58,46),144)

    if i==1:
        # Recessed duty hatch under the east spectator gallery.
        piece(8,64,46,14,195,119,'wc_metal','sh_privacy')
        piece(8,60,40,21,199,46,'wc_sill')
        for k in (64,101,171,191):piece(14,k,46,16,k+4,119,'wc_metal')
        piece(14,64,95,17,195,99,'wc_metal')
        piece(14,71,111,19,164,133,'iron','shift_duty')
        piece(9,76,68,15,94,94,'wc_flat','hl_paper2')
        bar((13,-122,8),(13,-122,143),3,'wc_metal')
    elif i==2:
        # Enamel above a splash tile band, with a draining threshold.
        piece(8,-129,26,10,-43,33,'ws_seagreen')
        piece(8,43,26,10,74,33,'ws_seagreen')
        piece(8,-129,114,13,-52,133,'wc_metal','shift_change')
        piece(33,-47,6,50,47,7,'wc_metal','shift_tread',5)
    elif i==3:
        # One caged wall lamp and a small louver beneath the deep soffit.
        piece(8,62,48,13,133,113,'wc_metal','ed_louvre')
        piece(9,57,43,20,138,48,'wc_sill')
        piece(8,-132,115,21,-58,119,'wr_zinc')
        piece(10,-128,112,19,-62,115,'tube')
    elif i==4:
        # The public face of the mail window continues into the return.
        piece(8,74,49,18,301,130,'so_stack','sh_privacy')
        for a in (76,144,213,295):
            piece(18,a,49,21,a+4,130,'wr_oak')
        piece(18,74,93,21,301,97,'wr_oak')
        piece(9,67,43,32,308,49,'wc_sill')
        piece(18,224,55,20,247,88,'paper','hl_paper0')
        piece(18,251,58,20,279,89,'paper','hl_paper2')
        piece(8,62,130,25,312,136,'so_stack')
        piece(12,93,127,19,199,130,'tube')
        piece(8,-44,137,36,44,145,'iron')
        piece(11,-28,134,31,28,137,'tube')
        light(41,157,115,(84,75,59),240)
    elif i==5:
        piece(5,64,53,13,148,121,'wr_oak','hl_board')
        for j,y in enumerate((70,93,119)):
            piece(13,y,61+5*j,14,y+20,95+5*j,'paper','hl_paper'+str(j))
        piece(5,81,121,19,151,126,'wc_sill')
        bar((14,164,6),(14,164,154),3,'wc_metal')
    elif i==6:
        # Incoming dry risers and the older red identification bands.
        for y in (135,151):
            bar((16,y,6),(16,y,132),5.3,'wr_zinc',7)
            bar((16,y,132),(8,y,132),5.3,'wr_zinc',7)
            for z in (34,99):bar((16,y,z),(16,y,z+7),5.8,'svc_oxide',7)
        piece(8,58,55,14,123,115,'wc_metal','ed_louvre')
        piece(8,58,117,13,123,133,'wc_flat','shift_service')
        for a in (-206,-160):
            piece(8,a,34,13,a+38,119,'iron','ed_louvre')
    elif i==7:
        piece(8,-156,24,11,-42,50,'ws_seagreen')
        piece(8,-157,50,14,-42,53,'wc_sill')
        piece(8,-143,62,13,-78,82,'wc_metal','name_b')
        piece(8,61,42,14,199,125,'wr_oak','hl_board')
        for j,y in enumerate((68,99,133,167)):
            piece(14,y,55+(j%3)*4,15,y+26,98+(j%3)*4,'paper','hl_paper'+str(j%3))
        piece(8,59,37,21,202,42,'wc_sill')
        piece(8,59,125,21,202,131,'wr_oak')
        piece(12,74,123,19,181,125,'tube')
        light(30,123,111,(75,65,52),142)
    elif i==8:
        # The steel lip on the return hatch projects just past its hood.
        piece(8,-122,32,14,-57,104,'iron')
        piece(14,-120,34,16,-59,77,'wc_metal','ed_louvre')
        piece(14,-120,92,16,-59,103,'wc_metal')
        piece(14,-123,77,24,-56,81,'wr_zinc')
        piece(8,-124,108,13,-57,125,'wr_oak','shift_return')
        piece(8,129,32,15,183,122,'iron','ed_louvre')
    elif i==9:
        piece(8,49,59,14,114,124,'wr_oak','hl_board')
        piece(14,56,68,15,82,107,'paper','hl_paper1')
        piece(14,85,80,15,110,115,'paper','hl_paper0')
        piece(8,-198,54,16,-124,116,'wc_metal','sh_roller')
        piece(8,-199,49,21,-123,54,'wr_oak')
        piece(8,-198,116,13,-124,134,'iron','shift_copy')
    elif i==10:
        piece(8,53,68,13,88,115,'svc_steel','sh_breaker')
        bar((11,70,115),(11,70,136),1.75,'wr_zinc')
    elif i==11:
        piece(5,65,61,14,150,119,'wc_sill','hl_board')
        piece(14,73,69,15,99,110,'paper','hl_paper1')
        piece(14,104,72,15,138,114,'paper','hl_paper0')
        piece(5,62,119,22,154,123,'wc_metal')
    elif i==12:
        # The narrow pier in the middle belongs to the original building.
        piece(8,-78,27,14,-52,112,'wc_metal','ed_louvre')
        piece(8,-79,112,15,-51,118,'wr_zinc')
        piece(33,-46,6,49,46,7,'iron','shift_tread',5)
    elif i==13:
        piece(8,59,32,14,187,118,'wr_oak','sh_roller')
        piece(8,54,27,21,192,32,'wr_oak')
        piece(8,54,118,21,192,123,'iron')
        piece(14,64,65,15,93,108,'paper','hl_paper0')
        piece(8,62,123,14,161,143,'iron','shift_post')
    elif i==14:
        # The ground-floor strip is behind the actual student residence.
        # Three frosted lights above a stone sill stop before its corner.
        piece(8,72,58,14,321,131,'lv_clay','sh_privacy')
        for a in (72,153,234,315):piece(14,a,58,17,a+6,131,'iron')
        piece(14,72,106,16,321,110,'wc_metal')
        piece(8,67,50,23,326,58,'wc_sill')
        piece(8,70,131,19,324,138,'stone')
        piece(8,-50,132,57,50,141,'wc_metal')
        piece(17,-35,129,43,35,132,'tube')
        for y in (-46,46):bar((9,y,113),(51,y,132),2.5,'iron')
        light(38,179,137,(56,66,70),225)

    # The next chapter begins at a different door on the same campus
    # footprint. Continue the host facade around it, including the bays
    # which can only be seen by looking back on the way out.
    x,y,yaw=r.spec['ports'][1]
    f=_Frame(x,y,yaw,r.z)
    if i==1:
        piece(8,57,58,14,180,116,'wc_metal','ed_louvre')
        piece(8,54,52,23,183,58,'wc_sill')
        piece(8,57,117,13,180,143,'iron','name_sport')
        for y in (-119,-106):
            bar((13,y,6),(13,y,146),3,'wr_zinc')
            for z in (19,115):piece(8,y-4,z,17,y+4,z+3,'wc_metal')
    elif i==2:
        piece(8,42,26,10,126,33,'ws_seagreen')
        piece(8,-74,26,10,-43,33,'ws_seagreen')
        piece(8,51,54,13,120,112,'wr_zinc','lv_notice')
        piece(8,47,112,18,124,116,'wc_sill')
    elif i==4:
        piece(8,-147,48,13,-60,108,'so_stack','ed_louvre')
        piece(8,-152,42,22,-55,48,'wc_sill')
        piece(8,59,57,15,190,128,'wr_oak','lv_notice')
        piece(8,55,128,24,194,135,'so_stack')
        piece(10,63,125,19,186,128,'tube')
        piece(8,-58,140,32,58,149,'iron')
        piece(13,-37,136,26,37,140,'tube')
        bar((16,213,5),(16,213,154),4,'wc_metal',7)
        for h in (30,88,139):piece(8,207,h,22,219,h+4,'iron')
        light(86,70,123,(84,73,53),216)
    elif i==5:
        piece(5,59,44,12,170,119,'iron','ed_louvre')
        piece(5,56,39,20,173,44,'stone')
        piece(5,-175,74,11,-85,97,'lv_clay','shift_ding')
        for y in (-73,-62):bar((10,y,9),(10,y,132),1.8,'wr_zinc',5)
    elif i==6:
        piece(8,-261,27,13,-133,122,'wc_metal','ed_louvre')
        for y in (-252,-195,-138):piece(13,y,27,16,y+4,122,'iron')
        piece(8,-263,21,23,-131,27,'wc_sill')
        piece(8,-120,61,13,-55,106,'iron','sh_breaker')
        for y in (68,86):
            bar((14,y,6),(14,y,133),5,'wr_zinc',7)
            bar((14,y,133),(8,y,133),5,'wr_zinc',7)
            bar((14,y,83),(14,y,91),5.5,'svc_oxide',7)
    elif i==7:
        piece(8,54,76,13,109,94,'wr_oak','name_b')
    elif i==8:
        piece(8,64,48,12,161,109,'wc_sill','sh_privacy')
        piece(8,58,41,22,167,48,'wc_sill')
        piece(12,107,48,15,111,109,'iron')
        piece(8,-121,71,12,-52,94,'wc_metal','name_e')
    elif i==9:
        piece(8,-182,56,15,-60,116,'wr_oak','sh_privacy')
        for y in (-180,-143,-103,-66):piece(15,y,56,18,y+4,116,'iron')
        piece(8,-187,50,25,-55,56,'wc_sill')
        piece(8,53,77,13,119,99,'wc_metal','name_g')
    elif i==11:
        piece(5,63,73,12,163,99,'iron','shift_zhu')
        piece(5,-173,55,12,-72,113,'wc_metal','lv_notice')
        piece(5,-176,113,23,-67,117,'wr_zinc')
        for y in (-188,181):bar((11,y,8),(11,y,152),3,'wr_zinc',6)
    elif i==13:
        piece(8,-277,55,15,-145,117,'wr_oak','ed_louvre')
        piece(8,-281,49,22,-141,55,'wc_sill')
        piece(8,-129,61,13,-55,113,'iron','lv_notice')
    elif i==14:
        piece(8,-186,55,16,-68,117,'iron','sh_privacy')
        piece(8,-191,48,23,-63,55,'wc_sill')
        piece(16,-135,55,19,-130,117,'wc_metal')
        piece(8,68,28,13,159,121,'wc_metal','ed_louvre')
        piece(8,-53,137,49,53,146,'iron')
        piece(14,-41,134,38,41,137,'tube')
        for y in (-46,46):bar((9,y,117),(40,y,137),2.5,'wr_zinc')
        light(46,-12,118,(77,77,65),199)

