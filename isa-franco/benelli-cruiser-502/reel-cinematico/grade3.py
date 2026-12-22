import numpy as np
# Look del reel de referencia: sombras profundas casi neutras (apenas teal), medios neutros, altas calidas, mucho contraste.
WB = np.array([1.04, 1.0, 0.93], np.float32)
def grade2(img):
    x = img.astype(np.float32) / 255.0
    x = np.clip(x * WB, 0, 1)
    x = np.clip((x - 0.02) / 0.98, 0, 1) * 0.94
    x = np.where(x < 0.5, 0.5 * (2 * x) ** 1.60, 1 - 0.5 * (2 * (1 - x)) ** 1.30)
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    sh = np.clip(1 - Y * 2.2, 0, 1); hi = np.clip((Y - 0.40) * 1.7, 0, 1)
    x = x + sh * np.array([-0.022, 0.010, 0.030], np.float32) + hi * np.array([0.030, 0.010, -0.020], np.float32)
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = Y + (x - Y) * 1.05
    x = x * 0.985 + 0.010
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
