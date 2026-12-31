import sys
exec(open("study/design/try2.py").read().split('if __name__')[0])
def loc(M,g,lap=0.0,sub=1.0):
    out={}
    for f in range(10):
        a=fold!=f; A=M[a].tocsr(); ya=y[a]; cl=np.unique(ya); pos={c:i for i,c in enumerate(cl)}
        d=np.asarray((A>0).sum(0)).ravel(); idf=np.log((A.shape[0]+1)/(d+1)); W=sp.diags(idf)
        G=sp.csr_matrix((np.ones(len(ya)),(np.searchsorted(cl,ya),range(len(ya)))),(len(cl),len(ya)))
        nl=np.asarray(G.sum(1)).ravel()
        C=(sp.diags(1/nl)@(G@A)).tocsr()   # share of files with the piece
        Ce=(sp.diags(1/np.maximum(nl,1))@(G@l2(A@W))).tocsr()
        for i in np.where((fold==f)&np.array([bool(e) for e in ext]))[0]:
            c=[pos[x] for x in sh[ext[i]] if x in pos]
            if not c: out[i]={"?":0}; continue
            q=(M[i]@W); idx=q.indices; qv=q.data/np.sqrt((q.data**2).sum()+1e-9)
            S=C[c].toarray(); w=S*idf; 
            if g=="icf": k=(S>0).sum(0); w=w*(np.log((len(c)+1)/(k+1))+lap)
            if g=="icfe": k=(S>0).sum(0); w=Ce[c].toarray()*(np.log((len(c)+1)/(k+1))+lap)
            if g=="rel": w=w*(S/(S.sum(0)+1e-9))**sub
            w=w/np.sqrt((w**2).sum(1,keepdims=True)+1e-9); s=w[:,idx]@qv
            out[i]=dict(zip(cl[c],s))
    return np.mean([max(v,key=v.get)==y[i] for i,v in out.items()]),out
if __name__=="__main__":
    M=X("all")
    for k in (("icf",.3),("icf",1),("icfe",.3),("icfe",1),("rel",0,.5),("rel",0,1),("rel",0,2)): print(k,round(loc(M,*k)[0],4),flush=True)
