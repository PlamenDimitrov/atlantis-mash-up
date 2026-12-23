import sys
def ed(fn, reps):
    s=open(fn,encoding='utf8').read()
    for a,b in reps:
        if s.count(a)<1: print('MISSING',fn,a[:70]); continue
        s=s.replace(a,b)
    open(fn,'w',encoding='utf8').write(s)
