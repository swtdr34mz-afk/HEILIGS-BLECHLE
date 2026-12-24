# the same table as in src/PluginProcessor.cpp: (player, strength, softer in colour)
L.part.argtypes=[v,i,i,f,f]
def parts(n):
    if n<41: return [(3,1,0),(1,.72,0)] if n>33 else [(3,1,0)]
    if n<53: return [(1,1,0),((3 if n<47 else 2),.72,0)]
    if n<60: return [(2,1,0),(1,.72,0)]
    h=min(1,(n-59)/10); return [(2,1-.22*h,0),(0,.48+.14*h-.02*max(0,n-74)-(.05 if n>75 else 0),.14)]+([(1,.6,0)] if n<65 else [])
on_part=lambda e,i,k,q:L.part(e,i,k,q[0],q[1])
