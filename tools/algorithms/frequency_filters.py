import numpy as np


def ideal_filter(image, cutoff=0.1, highpass=False):
    """Centered ideal circular LPF or its HPF complement. Cutoff=r/min(H,W)."""
    if image.ndim != 2 or image.size == 0 or not np.isfinite(image).all():
        raise ValueError("Expected a nonempty finite grayscale image.")
    if not np.isfinite(cutoff) or not 0 < cutoff <= 0.5:
        raise ValueError("Cutoff ratio must be in (0, 0.5].")
    h, w = image.shape
    spectrum = np.fft.fftshift(np.fft.fft2(image.astype(np.float64)))
    y, x = np.ogrid[:h, :w]
    radius = cutoff * min(h, w)
    low = (y-h//2)**2 + (x-w//2)**2 <= radius*radius
    mask = ~low if highpass else low
    filtered = spectrum * mask
    restored = np.fft.ifft2(np.fft.ifftshift(filtered)).real
    return restored, np.log1p(np.abs(spectrum)), np.log1p(np.abs(filtered)), mask


def signed_display(values):
    """Visualize a signed response with zero at midgray; preserve raw separately."""
    scale = float(np.max(np.abs(values)))
    if scale == 0:
        return np.full(values.shape, 128, dtype=np.uint8)
    return np.clip(np.rint(128 + 127 * values / scale), 0, 255).astype(np.uint8)
