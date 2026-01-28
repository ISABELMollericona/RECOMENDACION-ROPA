# Backend Flask para Recomendador de Outfits

Instrucciones rápidas:

- Copia `.env.example` a `.env` y actualiza las variables (`DATABASE_URL`, `OPENWEATHER_API_KEY`, `SECRET_KEY`).
- Crear virtualenv e instalar dependencias:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

- Ejecutar:

```bash
set FLASK_APP=run.py
set FLASK_ENV=development
venv\Scripts\python run.py
```

Notas:
- `DATABASE_URL` puede apuntar a MySQL; si no hay MySQL disponible, se usa SQLite por defecto en desarrollo.
- La clasificación por IA está como stub en `classifier.py` y puede sustituirse por un modelo PyTorch/TF real.