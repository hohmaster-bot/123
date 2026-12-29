# Makes the three seamless textures as PNG: python3 textures.py <folder>
import sys,os; from parch import *
def arr(im): im=im.convertToFormat(QImage.Format_RGB888); return np.frombuffer(im.constBits(),np.uint8).reshape(im.height(),im.bytesPerLine())[:,:im.width()*3].reshape(im.height(),im.width(),3).astype(np.float32)
def wrap(a,n,ax):                                   # the last n lines flow into the first ones: the seam disappears
    a=np.moveaxis(a,ax,0); L=len(a)-n; o=a[:L].copy(); t=np.linspace(0,1,n,dtype=np.float32)[:,None,None]; o[:n]=a[L:]*(1-t)+a[:n]*t; return np.moveaxis(o,0,ax)
if __name__=="__main__":
    d=sys.argv[1]; os.makedirs(d,exist_ok=True)
    cv2.imwrite(d+"/parchment_desk_wood.png",wrap(arr(wood(1536+160,1056,1)),160,1)[...,::-1].clip(0,255).astype(np.uint8))
    cv2.imwrite(d+"/parchment_paper.png",wrap(wrap(arr(paper(1024+160,1024+160,1)),160,0),160,1)[...,::-1].clip(0,255).astype(np.uint8))
    t=texture(); t.setDevicePixelRatio(1); t.save(d+"/gold_weave.png")
