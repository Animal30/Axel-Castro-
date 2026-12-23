import cv2, numpy as np, sys
def load(p):
    cap=cv2.VideoCapture(p); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(cv2.resize(f,(135,240)))
    return fr
R=load('/home/user/dl_df14/ref.mp4'); O=load(sys.argv[1]); a,b,st=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); out=sys.argv[5]
idx=list(range(a,b,st)); cols=16; rows=[]
for k in range(0,len(idx),cols):
    ch=idx[k:k+cols]
    r1=np.hstack([cv2.putText(R[i].copy(),f'{i}',(3,14),0,0.45,(0,255,255),1) for i in ch]+[np.zeros((240,135,3),np.uint8)]*(cols-len(ch)))
    r2=np.hstack([O[i] for i in ch]+[np.zeros((240,135,3),np.uint8)]*(cols-len(ch)))
    rows+= [r1,r2,np.zeros((6,135*cols,3),np.uint8)]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
