from PIL import Image
import os
import random
import math


def classify_image(image_path):
    """
    Stub de clasificación. Sustituir por modelo PyTorch/TF entrenado.
    Devuelve: {type, color, style, season}
    """
    try:
        img = Image.open(image_path).convert('RGB')
        # Tamaño pequeño para análisis rápido
        img = img.resize((64, 64))
        pixels = list(img.getdata())
        avg = tuple(sum(c[i] for c in pixels) // len(pixels) for i in range(3))
        r, g, b = avg
        # heurística simple de color
        if r > g and r > b:
            color = 'rojo' if r > 100 else 'marron'
        elif g > r and g > b:
            color = 'verde'
        elif b > r and b > g:
            color = 'azul'
        else:
            color = 'gris'

    except Exception:
        color = 'desconocido'

    types = ['camisa', 'pantalon', 'abrigo', 'zapatos', 'falda', 'short']
    styles = ['casual', 'formal', 'deportivo']
    seasons = ['verano', 'invierno', 'primavera', 'otono']

    return {
        'type': random.choice(types),
        'color': color,
        'style': random.choice(styles),
        'season': random.choice(seasons)
    }
def detect_body_type(image_path):
    """
    Heurística simple para detectar tipo de cuerpo a partir de la relación altura/anchura de la foto.
    NOTA: Es un stub/heurística — para producción usar un modelo de pose/segmentación.
    Devuelve una cadena: 'alto_delgado', 'rectangular', 'reloj_arena', 'bajo_ancho'
    """
    # Intentar usar MediaPipe (pose) si está disponible para una detección más robusta
    try:
        import cv2
        try:
            import mediapipe as mp
        except Exception:
            mp = None

        # Si MediaPipe está disponible, usar landmarks para estimar proporciones
        if mp is not None:
            image = cv2.imread(image_path)
            if image is None:
                return 'desconocido'
            h, w = image.shape[:2]
            mp_pose = mp.solutions.pose
            with mp_pose.Pose(static_image_mode=True, min_detection_confidence=0.5) as pose:
                img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                result = pose.process(img_rgb)
                if not result.pose_landmarks:
                    # Fallback a heurística por tamaño
                    ratio = h / max(1, w)
                else:
                    lms = result.pose_landmarks.landmark
                    xs = [lm.x for lm in lms if lm.visibility > 0.3]
                    ys = [lm.y for lm in lms if lm.visibility > 0.3]
                    if not xs or not ys:
                        # intentar detectar persona con HOG como fallback
                        try:
                            hog = cv2.HOGDescriptor()
                            hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
                            rects, weights = hog.detectMultiScale(image, winStride=(8,8), padding=(8,8), scale=1.05)
                            if len(rects) > 0:
                                x,y,ww,hh = rects[0]
                                person_w = ww
                                person_h = hh
                                ratio = float(person_h) / max(1.0, person_w)
                            else:
                                ratio = h / max(1, w)
                        except Exception:
                            ratio = h / max(1, w)
                    else:
                        # Convert normalized to pixel coords
                        min_x = min(xs) * w
                        max_x = max(xs) * w
                        min_y = min(ys) * h
                        max_y = max(ys) * h
                        person_w = max_x - min_x
                        person_h = max_y - min_y
                        if person_w <= 0:
                            ratio = h / max(1, w)
                        else:
                            ratio = person_h / person_w
        else:
            # Fall back simple using PIL size
            img = Image.open(image_path)
            w, h = img.size
            if w == 0:
                return 'desconocido'
            ratio = h / w

        # Mapear ratio a tipos de cuerpo
        if ratio > 2.0:
            return 'alto_delgado'
        if ratio > 1.6:
            return 'rectangular'
        if ratio > 1.3:
            return 'reloj_arena'
        return 'bajo_ancho'
    except Exception:
        # Si ocurre cualquier error, devolver desconocido
        return 'desconocido'

