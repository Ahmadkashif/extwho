import sys; sys.argv=["x"]
exec(open("study/design/try2.py").read().split('if __name__')[0])
M=X("all"); r,S=ev(M,"cent"); r2,S2=ev(M,"nn")
import collections
cnt=collections.Counter()
none=0; L=[]
for i in S:
    a=np.sum((y==y[i])&(fold!=fold[i])); none+=a==0
    o=sorted(S[i],key=S[i].get,reverse=True)
    if o[0]!=y[i]: L.append((ext[i],y[i],o[0],int(a),[round(S[i].get(c,0),3) for c in (o[0],y[i])],max(S2[i],key=S2[i].get)==y[i],tr[i][1].split('/')[-1],len(P[i])))
print(r,"no other sample",none,len(S)); [print(*x) for x in sorted(L)]
good=np.mean([max(S[i],key=lambda c:S[i][c]+S2[i].get(c,0))==y[i] for i in S]);print("cent+nn",good)
