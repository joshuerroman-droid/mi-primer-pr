"""Separa el logo vG en capas transparentes (V, G, corona, órbita) sin cambiar forma ni color."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import os
R=os.path.join(os.path.dirname(__file__),'..')
im=np.asarray(Image.open(R+'/../vagod-doomsday/public/vg-logo.jpg').convert('RGB')).astype(float)
mx=im.max(2); r,g,b=im[...,0],im[...,1],im[...,2]
hard=mx>90
kind=np.where((b>g+60)&hard,2,np.where((g>b+80)&hard,1,np.where(hard,0,-1)))
lab,n=nd.label(kind==1); sz=nd.sum(kind==1,lab,range(1,n+1)); 
comps=[(int(s),i+1,nd.center_of_mass(lab==i+1)) for i,s in enumerate(sz) if s>300]; print(comps)
cy=lambda i:[c for c in comps if c[1]==i][0][2][0]
crown=np.isin(lab,[c[1] for c in comps if c[2][0]<420]); G=np.isin(lab,[c[1] for c in comps if c[2][0]>=420])
for name,m in dict(v=kind==0,g=G,corona=crown,orbita=kind==2).items():
    if name in('v','orbita'):
        l,n=nd.label(m); s=nd.sum(m,l,range(1,n+1)); m=np.isin(l,[i+1 for i,q in enumerate(s) if q>300])
    core=nd.binary_erosion(m,iterations=3); idx=nd.distance_transform_edt(~core,return_distances=False,return_indices=True)
    col=im[idx[0],idx[1]]; near=nd.binary_dilation(m,iterations=3)
    a=np.clip(mx/np.maximum(col.max(2),1),0,1)*near; a[core]=1; a[a<.12]=0
    Image.fromarray(np.dstack([col,a*255]).astype('uint8'),'RGBA').save(f'{R}/public/logo/{name}.png'); print(name,m.sum())
c=Image.new('RGBA',(im.shape[1],im.shape[0]),(11,11,15,255))
for n in['v','g','orbita','corona']: c.alpha_composite(Image.open(f'{R}/public/logo/{n}.png'))
c.resize((600,600)).save('/tmp/logo.png')
