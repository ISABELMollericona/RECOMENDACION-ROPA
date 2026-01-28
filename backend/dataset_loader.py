import os
import csv
import random
from pathlib import Path


def load_outfit_dataset():
    """Carga el dataset de `DATASETS/data.csv` y devuelve una lista de filas (dicts).

    Se usa un lector CSV puro para evitar depender estrictamente de pandas en el
    entorno de ejecución. Cada fila contiene las claves: 'image', 'description',
    'display name', 'category'.
    """
    # Cache dataset in module-level variables to avoid slow disk reads on every call
    global _DATASET_ROWS, _CATEGORY_INDEX
    if '_DATASET_ROWS' in globals() and _DATASET_ROWS is not None:
        return _DATASET_ROWS

    dataset_path = Path(__file__).parent.parent / 'DATASETS' / 'data.csv'
    if not os.path.exists(dataset_path):
        _DATASET_ROWS = []
        _CATEGORY_INDEX = {}
        return _DATASET_ROWS

    rows = []
    try:
        with open(dataset_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for r in reader:
                row = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in r.items()}
                rows.append(row)
    except Exception as e:
        print(f"Error loading dataset with csv reader: {e}")
        _DATASET_ROWS = []
        _CATEGORY_INDEX = {}
        return _DATASET_ROWS

    # Build category index for fast lookup
    cat_index = {}
    for r in rows:
        cat = (r.get('category') or '').strip()
        if not cat:
            continue
        cat_index.setdefault(cat.lower(), []).append(r)

    _DATASET_ROWS = rows
    _CATEGORY_INDEX = cat_index
    return _DATASET_ROWS

def get_outfit_combinations(body_type=None, weather=None):
    """Genera combinaciones de outfits usando el dataset.
    
    Args:
        body_type: tipo de cuerpo (alto_delgado, rectangular, reloj_arena, bajo_ancho)
        weather: condición del clima (hot, cold, rainy, mild)
    
    Returns:
        Lista de categorías de prendas recomendadas
    """
    rows = load_outfit_dataset()
    if not rows:
        return get_default_combinations(body_type, weather)

    # Mapeo de tipos de cuerpo a categorías preferidas usando dataset
    body_type_mapping = {
        'alto_delgado': {
            'preferred_categories': ['Shirts', 'Jeans', 'Formal Shoes', 'Casual Shoes', 'Jackets'],
            'avoid_categories': ['Sarees', 'Dresses']  # prendas anchas
        },
        'rectangular': {
            'preferred_categories': ['Shirts', 'Chinos', 'Jeans', 'Casual Shoes', 'Blazers'],
            'avoid_categories': ['Tunics']
        },
        'reloj_arena': {
            'preferred_categories': ['Dresses', 'Skirts', 'Fitted Shirts', 'Heels'],
            'avoid_categories': ['Oversized clothing']
        },
        'bajo_ancho': {
            'preferred_categories': ['Formal Shoes', 'Dark Jeans', 'Shirts', 'Jackets'],
            'avoid_categories': []
        }
    }
    
    # Mapeo de clima a categorías
    weather_mapping = {
        'hot': {
            'preferred_categories': ['Tshirts', 'Shorts', 'Sandals', 'Flip Flops', 'Light Jackets'],
            'avoid_categories': ['Jackets', 'Overcoats']
        },
        'cold': {
            'preferred_categories': ['Jackets', 'Coats', 'Formal Shoes', 'Winter wear'],
            'avoid_categories': ['Shorts', 'Light clothing']
        },
        'rainy': {
            'preferred_categories': ['Formal Shoes', 'Boots', 'Jackets', 'Dark clothing'],
            'avoid_categories': []
        },
        'mild': {
            'preferred_categories': ['Shirts', 'Jeans', 'Casual Shoes', 'Light Jackets'],
            'avoid_categories': []
        }
    }
    
    preferred = []
    if body_type and body_type in body_type_mapping:
        preferred.extend(body_type_mapping[body_type]['preferred_categories'])
    if weather and weather in weather_mapping:
        preferred.extend(weather_mapping[weather]['preferred_categories'])
    
    # Si no hay preferencias, usar combinaciones por defecto
    if not preferred:
        return get_default_combinations(body_type, weather)
    
    # Use category index if available for fast lookup
    global _CATEGORY_INDEX
    combo = []
    if '_CATEGORY_INDEX' in globals() and _CATEGORY_INDEX:
        for p in preferred:
            items = _CATEGORY_INDEX.get(p.lower(), [])
            if items:
                sel = random.choice(items)
                cat = sel.get('category') or p
                combo.append({
                    'category': cat,
                    'display_name': sel.get('display name') or sel.get('display_name') or cat,
                    'description': sel.get('description', ''),
                    'image': sel.get('image', '')
                })
    else:
        # Filtrar rows por categorías preferidas (comparación case-insensitive)
        preferred_lower = {p.lower() for p in preferred}
        filtered = [r for r in rows if r.get('category') and r.get('category').lower() in preferred_lower]
        if not filtered:
            return get_default_combinations(body_type, weather)
        groups = {}
        for r in filtered:
            cat = (r.get('category') or '').strip()
            groups.setdefault(cat, []).append(r)
        for cat, items in groups.items():
            sel = random.choice(items)
            combo.append({
                'category': cat,
                'display_name': sel.get('display name') or sel.get('display_name') or cat,
                'description': sel.get('description', ''),
                'image': sel.get('image', '')
            })

    return combo[:5]

def get_default_combinations(body_type=None, weather=None):
    """Devuelve combinaciones por defecto si no hay dataset disponible."""
    defaults = {
        'alto_delgado': ['Shirts', 'Jeans', 'Formal Shoes', 'Jackets'],
        'rectangular': ['Shirts', 'Chinos', 'Casual Shoes'],
        'reloj_arena': ['Dresses', 'Fitted Shirts', 'Heels'],
        'bajo_ancho': ['Dark Jeans', 'Shirts', 'Formal Shoes'],
    }
    weather_defaults = {
        'hot': ['Tshirts', 'Shorts', 'Sandals'],
        'cold': ['Jackets', 'Formal Shoes', 'Jeans'],
        'rainy': ['Formal Shoes', 'Jackets', 'Dark Jeans'],
        'mild': ['Shirts', 'Jeans', 'Casual Shoes']
    }
    
    combo = defaults.get(body_type or '', ['Shirts', 'Jeans', 'Casual Shoes'])
    if weather:
        weather_items = weather_defaults.get(weather or '', [])
        combo = list(set(combo + weather_items))
    
    return [{'category': cat, 'display_name': cat} for cat in combo]


def select_user_garments(user_garments, body_type=None, weather=None, max_items=5):
    """Selecciona y puntúa las prendas del usuario para construir un outfit.

    Args:
        user_garments: lista de dicts con claves al menos `id`, `filename`, `type`, `color`.
        body_type: tipo de cuerpo.
        weather: categoría de clima.
        max_items: máximo de prendas a devolver.

    Lógica:
        - Pide al dataset combinaciones sugeridas (categorías).
        - Para cada categoría sugerida, busca la mejor prenda del usuario comparando
          el campo `type` y `filename` (coincidencia de palabras clave, case-insensitive).
        - Asigna score por coincidencia de categoría (+10), coincidencia parcial (+5),
          y por color/simple heurística (+2 si color aparente coincide con clima frío/caluroso).
    """
    if not user_garments:
        return []

    suggestions = get_outfit_combinations(body_type=body_type, weather=weather)
    suggested_categories = [s.get('category', '') for s in suggestions]

    # Normalize user garment fields
    normalized = []
    for g in user_garments:
        t = (g.get('type') or '')
        fn = (g.get('filename') or '')
        color = (g.get('color') or '')
        normalized.append({
            'orig': g,
            'type': t.lower(),
            'filename': fn.lower(),
            'color': color.lower(),
        })

    selected = []
    used_ids = set()

    # Helper: simple color heuristic
    def color_score(color, weather_cat):
        if not color:
            return 0
        if weather_cat == 'cold' and any(c in color for c in ['black', 'navy', 'brown', 'dark', 'maroon']):
            return 2
        if weather_cat == 'hot' and any(c in color for c in ['white', 'beige', 'light', 'yellow', 'pastel']):
            return 2
        return 0

    for cat in suggested_categories:
        cat_l = cat.lower()
        best = None
        best_score = -1
        for g in normalized:
            if g['orig'].get('id') in used_ids:
                continue
            score = 0
            # exact token match in type or filename
            if cat_l and (cat_l in g['type'] or cat_l in g['filename']):
                score += 10
            else:
                # partial word overlap
                for token in cat_l.split():
                    if token and (token in g['type'] or token in g['filename']):
                        score += 5
                        break
            # color heuristic
            score += color_score(g['color'], weather)

            if score > best_score:
                best_score = score
                best = g

        if best and best_score > 0:
            selected.append(best['orig'])
            used_ids.add(best['orig'].get('id'))

        if len(selected) >= max_items:
            break

    # Fallback: si no se seleccionó nada, devolver hasta max_items
    if not selected:
        for g in user_garments[:max_items]:
            selected.append(g)

    return selected
