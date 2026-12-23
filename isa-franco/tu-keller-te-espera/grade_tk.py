import numpy as np
_LUT = None
def grade(img):
    """Look calido y luminoso del reel de referencia: balance calido, medios mas claros, negros apenas levantados, mas saturacion."""
    a = img.astype(np.float32) / 255
    a = a * np.array([1.05, 1.0, 0.90], np.float32)
    a = np.clip(a, 0, 1) ** 0.80
    a = 0.035 + a * 0.965
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * 1.38
    # curva S suave para no perder contraste
    a = a + 0.06 * (a - 0.5) * (1 - np.abs(2 * a - 1))
    return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
