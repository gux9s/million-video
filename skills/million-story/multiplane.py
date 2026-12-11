"""Flat-art Skia camera choreography; no modeler or 3D assets."""
from math import isfinite
DEPTH={"foreground":.72,"actor":1.0,"midground":1.8,"background":4.0,"sky":8.0}
MOVES={
    "hold":((0,0,1,0),(0,0,1,0)),
    "drift":((-24,0,1.035,0),(24,-8,1.035,0)),
    "push":((0,0,1,0),(0,-12,1.055,.035)),
    "reveal":((-65,8,1.035,.035),(40,0,1.02,0)),
    "pull":((0,0,1.06,.04),(0,0,1,0)),
}
def camera_values(u,preset="drift",strength=1.0):
    if preset not in MOVES or not isfinite(u) or not isfinite(strength) or not 0<=strength<=1:
        raise ValueError("Invalid camera preset, time or strength")
    t=min(1,max(0,u)); t=t*t*(3-2*t)
    a,b=MOVES[preset]
    return tuple(n+(x+(y-x)*t-n)*strength for n,x,y in zip((0,0,1,0),a,b))
def move(frame,preset="drift",strength=1.0,focus=None):
    if getattr(frame,"cam3",None) is not None: raise ValueError("Use the flat camera")
    x,y,z,d=camera_values(frame.u,preset,strength)
    cx,cy=focus if focus is not None else (frame.W/2,frame.H/2)
    frame.camera(x=cx+x,y=cy+y,zoom=z,dolly=d,roll=0)
def depth_layers(frame,entries):
    items=[]
    for layer,depth,blur in entries:
        d=DEPTH[depth] if isinstance(depth,str) else float(depth)
        if not isfinite(d) or d<=.2 or not isfinite(blur) or not 0<=blur<=12: raise ValueError("Invalid depth or blur")
        items.append((layer,d,blur))
    for layer,d,blur in sorted(items,key=lambda item:item[1],reverse=True):
        frame.layer(layer,depth=d,blur=blur)
