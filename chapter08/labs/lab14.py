import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

# NCHW input; OIHW kernels; scalar stride, padding, dilation
def conv2d(x, w, bias, stride=1, padding=0, dilation=1):
    n, cin, h, width = x.shape
    cout, wc, kh, kw = w.shape
    assert cin == wc and bias.shape == (cout,)
    assert stride > 0 and dilation > 0 and padding >= 0
    eh, ew = dilation*(kh-1)+1, dilation*(kw-1)+1
    oh = (h+2*padding-eh)//stride + 1
    ow = (width+2*padding-ew)//stride + 1
    assert oh > 0 and ow > 0
    px = np.pad(x, ((0,0),(0,0),(padding,padding),
                    (padding,padding)))
    out = np.empty((n, cout, oh, ow))
    for i in range(oh):
        for j in range(ow):
            r, c = i*stride, j*stride
            patch = px[:, :, r:r+eh:dilation, c:c+ew:dilation]
            out[:, :, i, j] = np.einsum("nchw,ochw->no", patch, w) + bias
    return out

image = np.array([[0,0,0,3,3],
                  [0,0,0,3,3],
                  [0,0,0,3,3],
                  [0,0,0,3,3],
                  [0,0,0,3,3]], dtype=float)[None,None]
kernel = np.array([[-1,0,1],[-1,0,1],[-1,0,1]])[None,None]
out = conv2d(image, kernel, np.zeros(1))
expected = np.tile([0., 9., 9.], (3,1))
np.testing.assert_allclose(out[0,0], expected)
print("Valid edge response:")
print(out[0,0].astype(int))
print("Padding 1, stride 2:",
      conv2d(image, kernel, np.zeros(1), 2, 1).shape)
print("Dilation 2:",
      conv2d(image, kernel, np.zeros(1), dilation=2).shape)

rng = np.random.default_rng(42)
x = rng.normal(size=(2, 3, 6, 7))
w = rng.normal(size=(4, 3, 3, 3))
b = rng.normal(size=4)
patches = sliding_window_view(x, (3,3), axis=(2,3))
reference = np.einsum("nchwij,ocij->nohw", patches, w)
reference += b[None,:,None,None]
np.testing.assert_allclose(conv2d(x,w,b), reference)
print("Multi-channel reference check: PASS")
