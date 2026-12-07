# -*- coding: utf-8 -*-
"""Small CPU evaluator for the two *bundled* float models, not general TFLite.
Runs in Python 2.7 + NumPy 1.11. No MediaPipe, TensorFlow, JAX, or network.
TFLite tensor layout NHWC; float16 constants expanded to float32 once.
"""
from __future__ import division
import collections
import struct
import ctypes
import os
import numpy as np

# On Xenial, libopenblas-base supplies an optimized 32-bit SGEMM. Use it
# directly when available, since the distribution NumPy may use reference BLAS.
_BLAS=None
try:
    _lib=ctypes.CDLL('libopenblas.so.0')
    _blas=_lib.cblas_sgemm
    _blas.argtypes=[ctypes.c_int]*6+[ctypes.c_float,ctypes.c_void_p,ctypes.c_int,
        ctypes.c_void_p,ctypes.c_int,ctypes.c_float,ctypes.c_void_p,ctypes.c_int]
    _blas.restype=None
    _BLAS=_blas
except (OSError,AttributeError):
    pass

def matmul(a,b):
    if _BLAS is None: return np.dot(a,b)
    a=np.ascontiguousarray(a,dtype=np.float32); b=np.ascontiguousarray(b,dtype=np.float32)
    m,k=a.shape; k2,n=b.shape
    if k!=k2: raise ValueError('SGEMM dimension mismatch')
    c=np.empty((m,n),np.float32)
    # CBLAS row-major, no transpose, 32-bit integer interface.
    _BLAS(101,111,111,m,n,k,1.,a.ctypes.data,k,b.ctypes.data,n,0.,c.ctypes.data,n)
    return c

def backend(): return 'OpenBLAS SGEMM' if _BLAS is not None else 'NumPy dot'

class FlatBuffer(object):
    def __init__(self, data): self.b = data
    def u(self, p, fmt='I'): return struct.unpack_from('<'+fmt, self.b, p)[0]
    def field(self, p, i):
        if not p: return 0
        v=p-self.u(p,'i'); off=4+2*i
        return p+self.u(v+off,'H') if off<self.u(v,'H') and self.u(v+off,'H') else 0
    def scalar(self,p,i,fmt='i',default=0):
        q=self.field(p,i); return self.u(q,fmt) if q else default
    def ref(self,p,i):
        q=self.field(p,i); return q+self.u(q) if q else 0
    def vec(self,p,i):
        q=self.ref(p,i); return list(struct.unpack_from('<%di'%self.u(q),self.b,q+4)) if q else []
    def tables(self,p,i):
        q=self.ref(p,i); return [x+self.u(x) for x in range(q+4,q+4+4*self.u(q),4)] if q else []
    def raw(self,p,i):
        q=self.ref(p,i); return self.b[q+4:q+4+self.u(q)] if q else b''


def pad_for(x, kh, kw, sh, sw, same, oh, ow, value=0):
    if not same: return x
    ph=max((oh-1)*sh+kh-x.shape[1],0)
    pw=max((ow-1)*sw+kw-x.shape[2],0)
    if ph or pw:
        return np.pad(x,((0,0),(ph//2,ph-ph//2),(pw//2,pw-pw//2),(0,0)),mode='constant',constant_values=value)
    return x


def activation(x, typ):
    if typ==0: return x
    if typ==1: return np.maximum(x,0,out=x)
    if typ==3: return np.clip(x,0,6,out=x)
    raise ValueError('Unsupported activation %d'%typ)


class Model(object):
    def __init__(self, data):
        f=FlatBuffer(data); r=f.u(0); sg=f.tables(r,2)[0]
        codes=[max(f.scalar(x,0,'b'),f.scalar(x,3)) for x in f.tables(r,1)]
        buffers=f.tables(r,4); tensors=f.tables(sg,0)
        self.shapes=[tuple(f.vec(t,0)) for t in tensors]
        self.inputs=f.vec(sg,1); self.outputs=f.vec(sg,2)
        self.const={}; self.ops=[]; self.use=collections.Counter()
        for i,t in enumerate(tensors):
            raw=f.raw(buffers[f.scalar(t,2,'I')],0)
            if raw:
                dtype={0:'<f4',1:'<f2',2:'<i4'}[f.scalar(t,1,'b')]
                self.const[i]=np.frombuffer(raw,dtype=dtype).reshape(self.shapes[i])
        for o in f.tables(sg,3):
            code=codes[f.scalar(o,0,'I')]; ins=f.vec(o,1); outs=f.vec(o,2); opt=f.ref(o,4)
            if len(outs)!=1 or code not in (0,2,3,4,6,9,14,17,22,23,34,40,54): raise ValueError('Unsupported model operator')
            out=outs[0]
            if code==6:
                self.const[out]=self.const[ins[0]].astype(np.float32); continue
            byte_fields={0:(0,),2:(1,),3:(0,3),4:(0,4),9:(0,)}.get(code,())
            options=tuple(f.scalar(opt,i,'b' if i in byte_fields else 'i') for i in range(5))
            # Conv/depthwise strides and depth multiplier, pool activation have different options.
            if code==17: options=tuple(f.scalar(opt,i,'b' if i in (0,5) else 'i') for i in range(6))
            if code==23: options=(f.scalar(opt,2,'?',False),f.scalar(opt,3,'?',False))
            self.ops.append((code,ins,out,options)); self.use.update(ins)
        # Cache transposed matrices as contiguous for BLAS.
        for code,ins,out,opt in self.ops:
            if code in (3,9):
                w=self.const[ins[1]]; self.const[ins[1]]=np.ascontiguousarray(w.reshape(w.shape[0],-1).T)
        self.use.update(self.outputs)
        self.weight_shapes={i:self.shapes[i] for i in self.const}

    def run(self, data):
        v=dict(self.const); v[self.inputs[0]]=np.ascontiguousarray(data,dtype=np.float32).reshape(self.shapes[self.inputs[0]])
        use=self.use.copy()
        for code,ins,out,o in self.ops:
            a=v[ins[0]]; shape=self.shapes[out]
            if code in (3,4):
                w=v[ins[1]]; b=v[ins[2]]; oh,ow=shape[1:3]
                kh,kw=self.shapes[ins[1]][1:3]; sw,sh=o[1:3]
                x=pad_for(a,kh,kw,sh,sw,o[0]==0,oh,ow)
                if code==3:
                    if kh==kw==1: cols=x[:,::sh,::sw,:].reshape(-1,x.shape[-1])
                    else:
                        cols=np.empty((oh,ow,kh,kw,x.shape[-1]),np.float32)
                        for y in range(kh):
                            for k in range(kw): cols[:,:,y,k,:]=x[0,y:y+oh*sh:sh,k:k+ow*sw:sw,:]
                        cols=cols.reshape(oh*ow,-1)
                    z=matmul(cols,w).reshape(shape); z+=b; z=activation(z,o[3])
                else:
                    if o[3]!=1: raise ValueError('Depthwise multiplier not 1')
                    z=np.zeros(shape,np.float32)
                    for y in range(kh):
                        for k in range(kw): z+=x[:,y:y+oh*sh:sh,k:k+ow*sw:sw,:]*w[:,y,k,:]
                    z+=b; z=activation(z,o[4])
            elif code==0: z=activation(a+v[ins[1]],o[0])
            elif code==54: z=np.maximum(a,0)+np.minimum(a,0)*v[ins[1]]
            elif code==17:
                sw,sh,kw,kh=o[1:5]; oh,ow=shape[1:3]
                x=pad_for(a,kh,kw,sh,sw,o[0]==0,oh,ow,-np.inf)
                z=x[:,:oh*sh:sh,:ow*sw:sw,:].copy()
                for y in range(kh):
                    for k in range(kw): np.maximum(z,x[:,y:y+oh*sh:sh,k:k+ow*sw:sw,:],out=z)
                z=activation(z,o[5])
            elif code==34: z=np.pad(a,v[ins[1]].tolist(),mode='constant')
            elif code==22: z=a.reshape(shape)
            elif code==2: z=activation(np.concatenate([v[i] for i in ins],axis=o[0]),o[1])
            elif code==23:
                oh,ow=shape[1:3]; h,w=a.shape[1:3]
                # TFLite half_pixel_centers (as used by this model), or legacy origin.
                if o[0]: ys=np.linspace(0,h-1,oh); xs=np.linspace(0,w-1,ow)
                elif o[1]: ys=(np.arange(oh)+.5)*h/oh-.5; xs=(np.arange(ow)+.5)*w/ow-.5
                else: ys=np.arange(oh)*h/oh; xs=np.arange(ow)*w/ow
                ys=np.clip(ys,0,h-1); xs=np.clip(xs,0,w-1)
                y0=ys.astype(np.int32); x0=xs.astype(np.int32)
                fy=(ys-y0).astype(np.float32).reshape(1,oh,1,1); fx=(xs-x0).astype(np.float32).reshape(1,1,ow,1)
                b=a[:,y0,:,:]*(1-fy)+a[:,np.minimum(y0+1,h-1),:,:]*fy
                z=b[:,:,x0,:]*(1-fx)+b[:,:,np.minimum(x0+1,w-1),:]*fx
            elif code==40: z=np.mean(a,axis=tuple(v[ins[1]].tolist())).reshape(shape)
            elif code==9: z=activation(matmul(a.reshape(-1,a.shape[-1]),v[ins[1]])+v[ins[2]],o[0]).reshape(shape)
            elif code==14: z=1/(1+np.exp(-np.clip(a,-80,80)))
            else: raise ValueError('Unsupported operation')
            if z.shape!=shape: raise ValueError('Shape mismatch at %d: %s vs %s'%(code,z.shape,shape))
            v[out]=z
            for i in ins:
                use[i]-=1
                if not use[i] and i not in self.const: del v[i]
        return [v[i] for i in self.outputs]
