import numpy as np
# Atardecer oscuro (formato del reel de la Voge) adaptado a una moto negra con sol fuerte:
# menos exposicion, negros densos, poco color salvo los rojos, sombras teal, altas apenas calidas, piso oscurecido.
def grade(img):
    x = img.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    red = np.clip((r - np.maximum(g, b)) * 4.0, 0, 1)[..., None]
    x = x * np.array([1.0, 0.99, 0.93], np.float32) * 0.70
    x = np.where(x < 0.5, 0.5 * (2 * x) ** 1.55, 1 - 0.5 * (2 * (1 - np.clip(x, 0, 1))) ** 1.15)
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = Y + (x - Y) * (0.62 + 0.75 * red)
    sh = np.clip(1 - Y * 2.4, 0, 1); hi = np.clip((Y - 0.45) * 1.8, 0, 1)
    x = x + sh * np.array([-0.004, 0.008, 0.010], np.float32) + hi * np.array([0.030, 0.012, -0.018], np.float32)
    h = x.shape[0]; yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    x = x * (1 - 0.28 * np.clip((yy - 0.55) / 0.45, 0, 1))
    x = x * 0.97 + 0.006
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
