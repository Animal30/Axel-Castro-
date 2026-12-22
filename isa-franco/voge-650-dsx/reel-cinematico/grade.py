import numpy as np, cv2
def grade(img, strength=1.0):
    """img uint8 RGB -> uint8 RGB. Atardecer oscuro tipo reel de referencia: baja exposicion, negros densos,
    sombras verde-azuladas, rojos vivos y el resto desaturado."""
    x = img.astype(np.float32) / 255.0
    # exposicion y techo suave (cielo de mediodia -> cielo de atardecer)
    x = x * 0.66
    x = x / (1.0 + 0.70 * x) * 1.50
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    # saturacion selectiva: rojos casi intactos, el resto apagado
    hsv = cv2.cvtColor(np.clip(img, 0, 255), cv2.COLOR_RGB2HSV).astype(np.float32)
    h = hsv[..., 0]; sat = hsv[..., 1] / 255.0
    red = ((h < 10) | (h > 168)).astype(np.float32)
    red = cv2.GaussianBlur(red, (0, 0), 3)[..., None] * np.clip(sat * 2.2, 0, 1)[..., None]
    blue = ((h > 90) & (h < 135)).astype(np.float32)[..., None]
    s = (0.42 - 0.22 * blue) + 0.85 * red
    x = Y + (x - Y) * s
    # curva: negros densos, medios bajos
    x = np.clip(x, 0, 1)
    x = np.where(x < 0.5, 0.5 * (2 * x) ** 1.45, 1 - 0.5 * (2 * (1 - x)) ** 1.10)
    # split toning: sombras verde/azul, luces calidas
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    sh = np.clip(1 - Y * 2.2, 0, 1); hi = np.clip((Y - 0.45) * 2, 0, 1)
    x = x + sh * np.array([-0.006, 0.010, 0.006], np.float32) + hi * np.array([0.045, 0.018, -0.030], np.float32)
    x = x * 0.93 + 0.010
    Hh = x.shape[0]; g = np.clip((np.arange(Hh, dtype=np.float32) / Hh - 0.55) / 0.45, 0, 1)
    x = x * (1 - 0.30 * g * g)[:, None, None]
    out = np.clip(x, 0, 1) * 255.0
    if strength < 1: out = img.astype(np.float32) * (1 - strength) + out * strength
    return out.astype(np.uint8)
