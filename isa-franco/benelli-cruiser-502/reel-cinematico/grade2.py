import numpy as np, cv2
def grade2(img):
    """Look del reel del Lamborghini: sol fuerte, contraste alto, sombras verde-azuladas, luces calidas."""
    x = img.astype(np.float32) / 255.0
    x = np.clip((x - 0.015) / 0.985, 0, 1) * 0.92          # baja un poco la exposicion
    # curva S
    x = np.where(x < 0.5, 0.5 * (2 * x) ** 1.42, 1 - 0.5 * (2 * (1 - x)) ** 1.22)
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    sh = np.clip(1 - Y * 2.0, 0, 1); hi = np.clip((Y - 0.40) * 1.7, 0, 1)
    x = x + sh * np.array([-0.035, 0.018, 0.050], np.float32) + hi * np.array([0.060, 0.020, -0.050], np.float32)
    Y = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = Y + (x - Y) * 1.12
    x = x * 0.985 + 0.012                                     # negros apenas levantados, como el reel
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
