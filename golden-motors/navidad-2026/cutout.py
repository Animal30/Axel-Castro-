"""Cut a car out of a photo with BiRefNet-lite (MIT, ONNX, CPU).
usage: python3 cutout.py src.png out_rgba.png [x0 y0 x1 y1]
Model: huggingface.co/onnx-community/BiRefNet_lite-ONNX onnx/model.onnx -> ~/.cache/birefnet/model.onnx (downloaded once)."""
import sys, os, subprocess, numpy as np
from PIL import Image
import onnxruntime as ort
M = os.path.expanduser('~/.cache/birefnet/model.onnx')
if not os.path.exists(M):
    os.makedirs(os.path.dirname(M), exist_ok=True)
    subprocess.run(['curl', '-sL', '-o', M, 'https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx'], check=True)

def matte(im):
    s = ort.InferenceSession(M, providers=['CPUExecutionProvider'])
    x = np.asarray(im.convert('RGB').resize((1024, 1024), Image.BICUBIC), np.float32) / 255
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    y = s.run(None, {'input_image': x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
    y = 1 / (1 + np.exp(-y))
    return Image.fromarray((y * 255).clip(0, 255).astype(np.uint8)).resize(im.size, Image.BICUBIC)

if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGB')
    if len(sys.argv) > 3: im = im.crop(tuple(int(v) for v in sys.argv[3:7]))
    a = matte(im); im.putalpha(a); im.save(sys.argv[2]); print(im.size)
