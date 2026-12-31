import sys, pickle
exec(open("study/design/try2.py").read().split('if __name__')[0])
M=X("all"); r,S=ev(M,"cent"); r2,S2=ev(M,"nn")
pickle.dump((S,S2,list(y),ext),open("data/cv.pkl","wb"))
def two(d):
    o=sorted(d.items(),key=lambda x:-x[1]); return o[0][0],o[0][1],(o[1][1] if len(o)>1 else 0)
def curve(S,f):
    z=[]
    for i,d in S.items():
        a,s,t=two(d); z.append((f(s,t),a==y[i]))
    z.sort(key=lambda x:-x[0]); k=np.cumsum([b for _,b in z])/np.arange(1,len(z)+1)
    out=[]
    for p in (.99,.98,.97,.96,.95):
        g=[j for j in range(len(z)) if k[j]>=p]; j=max(g) if g else 0; out.append((p,round((j+1)/len(z),3),round(z[j][0],4)))
    return out
F={"score":lambda s,t:s,"gap":lambda s,t:s-t,"ratio":lambda s,t:s/(t+1e-6),"gapratio":lambda s,t:(s-t)/(s+t+.03),"gap+r":lambda s,t:(s-t)/(s+t+.1),"g2":lambda s,t:(s-t)/(s+t+.2),"ratio+c":lambda s,t:s/(t+.03),"geo":lambda s,t:(s-t)/(s+1e-9)**.5}
for n,f in F.items(): print("cent",n,curve(S,f))
for n,f in F.items(): print("nn",n,curve(S2,f))
