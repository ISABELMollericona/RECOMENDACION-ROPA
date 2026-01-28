import os
import cv2
import numpy as np
from pathlib import Path


def segment_clothes(input_path, output_path=None, debug=False):
    """Segmenta la ropa de una imagen intentando remover fondo y piel.

    Usa GrabCut para separar el sujeto del fondo y una heurística de piel
    en YCrCb para intentar eliminar el cuerpo dejando la ropa.

    Devuelve la ruta del archivo PNG con fondo transparente.
    """
    if output_path is None:
        p = Path(input_path)
        out_dir = p.parent / 'segmented'
        out_dir.mkdir(parents=True, exist_ok=True)
        output_path = out_dir / (p.stem + '_segmented.png')
    else:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

    img = cv2.imread(str(input_path))
    if img is None:
        raise FileNotFoundError(f'Input image not found: {input_path}')

    # Resize reasonable max to speed up
    h0, w0 = img.shape[:2]
    max_dim = 1024
    scale = 1.0
    if max(h0, w0) > max_dim:
        scale = max_dim / max(h0, w0)
        img = cv2.resize(img, (int(w0 * scale), int(h0 * scale)), interpolation=cv2.INTER_AREA)

    mask = np.zeros(img.shape[:2], np.uint8)
    # rectangle for grabcut (leave small margin)
    h, w = img.shape[:2]
    rect = (int(w*0.05), int(h*0.05), int(w*0.9), int(h*0.9))
    bgdModel = np.zeros((1, 65), np.float64)
    fgdModel = np.zeros((1, 65), np.float64)

    try:
        cv2.grabCut(img, mask, rect, bgdModel, fgdModel, 5, cv2.GC_INIT_WITH_RECT)
    except Exception:
        # fallback: mark entire image as foreground
        mask[:, :] = cv2.GC_FGD

    # foreground mask where sure/probable foreground
    fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 1, 0).astype('uint8')

    # Detect skin regions (YCrCb) to try to remove body/skin
    img_ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    y, cr, cb = cv2.split(img_ycrcb)
    # Typical skin color ranges in Cr,Cb
    skin_mask = cv2.inRange(img_ycrcb, np.array([0, 133, 77]), np.array([255, 173, 127]))
    skin_mask = (skin_mask > 0).astype('uint8')

    # clothing mask = foreground minus skin
    clothing_mask = fg_mask.copy()
    clothing_mask[skin_mask == 1] = 0

    # Optional: small morphological operations to clean mask
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    clothing_mask = cv2.morphologyEx(clothing_mask, cv2.MORPH_OPEN, kernel)
    clothing_mask = cv2.morphologyEx(clothing_mask, cv2.MORPH_CLOSE, kernel)

    # If mask is empty (over-removed skin), fallback to fg_mask
    if clothing_mask.sum() < 50:
        clothing_mask = fg_mask

    # Create output RGBA image
    b, g, r = cv2.split(img)
    alpha = (clothing_mask * 255).astype('uint8')
    rgba = cv2.merge((b, g, r, alpha))

    # If we resized, scale back to original size
    if scale != 1.0:
        orig_w, orig_h = w0, h0
        rgba = cv2.resize(rgba, (orig_w, orig_h), interpolation=cv2.INTER_LINEAR)

    out_path_str = str(output_path)
    cv2.imwrite(out_path_str, rgba)
    if debug:
        print(f"Segmented saved to {out_path_str}")
    return out_path_str
