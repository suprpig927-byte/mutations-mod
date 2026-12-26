import world as W, lab as L, collections
cap={}
def show(name,title,v,*a,**k): cap[name]=v
W.show=show; L.grassfix()
for n in ('haven','prison1','prison2','crater'): W.SCN[n]()
t=L.TH['radiation']; cap['lab_s']=L.surface(t); cap['lab_1']=L.b1(t); cap['lab_2']=L.b2(t)
key={id(o):kk for kk,o in list(W._sh.items())}; key2={id(o):kk for kk,o in W.C_.items()}
if __name__=='__main__':
    for n,v in cap.items():
        c=collections.Counter(id(b) for b in v.v.values()); o={id(b):b for b in v.v.values()}
        xs=[p for p in v.v]; print('==',n,len(v.v),[ (min(p[i] for p in xs),max(p[i] for p in xs)) for i in range(3)])
        print('; '.join(f"{o[i].side}|{key.get(i,('',''))[1:] or ''}|{'S' if o[i].shape is not L.FULL else ''}|{o[i].t or ''}|{o[i].alpha or ''}:{m}" for i,m in c.most_common()))
