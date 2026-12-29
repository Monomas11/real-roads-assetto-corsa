# fixes.py : everything about the BASE of this road that the measurements get wrong and somebody has looked at.  The only base file to edit by hand.  After a change: bash circle/base.sh, then the sections that are touched.
# s = metres along the finished road (km x 1000), side: 1 = right, -1 = left in driving direction A -> B, l = metres from the road middle, right positive.
# 1. ROAD LINE (km of data/line0.npz as printed by newroad / drawn in out/look_NN.png; before the axis exists)
NEWROAD_OK=None      # suggestions of newroad.py that sit on the painted middle when looked at from above: [1.83, 2.4]; None = take none
FIX_LINE=[]          # [(km0,km1)] the found line went astray there: follow the shape of the map between two good points
TRACE_LINE=[]        # [[(E,N),(E,N),..]] the map is wrong too: road traced by hand, D96 metres (topsheet.py prints the middle of its picture), first and last point on the good line, or on the real road where it starts or ends
# 2. HEIGHTS
NO_BRIDGE=[]         # [(s0,s1)] no bridge there, only a dip in the height data (culvert, gully beside the road).  A bridge nobody knows from map, photo or Street View belongs here
BRIDGE=[]            # [(s0,s1)] a real bridge that was not found
OLDGROUND=[]         # [(s0,s1)] road rebuilt after the height flight: ignore the scan, go straight through
FLAT=[]              # [(s0,s1,l0,l1)] false hump in the ground (leftover bush or roof)
LEVEL=[]             # [(s0,s1,side,slope)] yard or extra lane nearly level in reality although the ground is steep: steepest slope, .04 = 4 %
# 3. BESIDE THE ROAD
KIND=[]              # [(s0,s1,side,kind,height or None)] what a steep side really is: 'bank' (grown over), 'rock', 'stone' (mortared wall), 'rubble', 'concrete'
RAILON=[]            # [(s0,s1,side)] guardrail in reality, none built
NORAIL=[]            # [(s0,s1,side)] no guardrail in reality, one built
WALKX=[]             # [(s0,s1,side)] pavement that the map does not know
WIDE=[]              # [(s0,s1,side,width)] shared foot and cycle path
KERB=[]              # [(side,[(s,l),..])] kerb line that leaves the road edge (behind a turning lane, a bay)
BAY=[]               # [(s0,s1,side,width)] bus bay, asphalt as deep as width beside the lane
ZEB=[]               # [s,..] zebra crossings painted by the spec files: the centre line stops there
NOMOUTH=[]           # [(s0,s1,side)] no side road here (the end of the one opposite only touches this edge)
ISL=[]               # [(s,side,l from the edge,radius)] kerbed round grass islands
R_=lambda a,b,l0,l1,t=6:[(a,l0),(a+t,l1),(b-t,l1),(b,l0)]      # simple place beside the road from s=a to s=b, l0 at the road (3.3), l1 its far side, t = taper
GRAV2=[]             # [R_(..)] gravel places
YARD2=[]             # [R_(..)] asphalt places, forecourts
