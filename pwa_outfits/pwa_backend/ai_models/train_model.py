"""
Script para entrenar el modelo de clasificación de prendas
usando el dataset disponible en DATASETS/data.csv

Uso:
python train_model.py
"""
import os
import sys
import logging
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split

import tensorflow as tf  # type: ignore
from tensorflow import keras  # type: ignore
from tensorflow.keras import layers, models  # type: ignore
from tensorflow.keras.preprocessing.image import ImageDataGenerator  # type: ignore
from tensorflow.keras.applications import MobileNetV2  # type: ignore
from tensorflow.keras.optimizers import Adam  # type: ignore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuración
DATASETS_PATH = Path(__file__).parent.parent.parent.parent / "DATASETS"
CSV_PATH = DATASETS_PATH / "data.csv"
DATA_PATH = DATASETS_PATH / "data"
MODEL_OUTPUT_PATH = Path(__file__).parent / "garment_classifier_model.h5"
CLASSES_OUTPUT_PATH = Path(__file__).parent / "class_labels.npy"

IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 20
TRAIN_SPLIT = 0.8

# Categorías principales de prendas (unificadas)
CATEGORY_MAPPING = {
    # Pantalones
    'Jeans': 'pantalón',
    'Shorts': 'pantalón',
    'Track Pants': 'pantalón',
    'Leggings': 'pantalón',
    'Trousers': 'pantalón',
    'Pajamas': 'pantalón',
    'Skirts': 'falda',
    'Sarees': 'falda',
    
    # Camisas y tops
    'Shirts': 'camisa',
    'Tshirts': 'camisa',
    'Tunics': 'camisa',
    'Kurtis': 'camisa',
    'Polos': 'camisa',
    'Tops': 'camisa',
    'Jackets': 'abrigo',
    'Blazers': 'abrigo',
    'Sweaters': 'suéter',
    'Sweatshirts': 'suéter',
    'Cardigans': 'suéter',
    'Coats': 'abrigo',
    
    # Vestidos
    'Dresses': 'vestido',
    
    # Zapatos
    'Sports Shoes': 'zapatos',
    'Casual Shoes': 'zapatos',
    'Formal Shoes': 'zapatos',
    'Heels': 'zapatos',
    'Flats': 'zapatos',
    'Boots': 'zapatos',
    'Flip Flops': 'zapatos',
    'Sandals': 'zapatos',
    'Socks': 'zapatos',
    'Sneakers': 'zapatos',
    
    # Accesorios
    'Watches': 'accesorios',
    'Sunglasses': 'accesorios',
    'Handbags': 'accesorios',
    'Wallets': 'accesorios',
    'Belts': 'accesorios',
    'Scarves': 'accesorios',
    'Hats': 'accesorios',
    'Caps': 'accesorios',
    'Ties': 'accesorios',
    'Earrings': 'accesorios',
    'Bracelets': 'accesorios',
    'Rings': 'accesorios',
    'Necklaces': 'accesorios',
    'Brooches': 'accesorios',
    'Hair Accessories': 'accesorios',
    'Gloves': 'accesorios',
    'Jewellery Set': 'accesorios',
    'Body Lotion': 'accesorios',
    'Briefs': 'accesorios',
    'Compact': 'accesorios',
}

def load_and_prepare_data():
    """Carga CSV y prepara datos para entrenamiento"""
    logger.info(f"Cargando CSV desde {CSV_PATH}")
    
    if not CSV_PATH.exists():
        logger.error(f"CSV no encontrado: {CSV_PATH}")
        return None, None, None
    
    df = pd.read_csv(CSV_PATH)
    logger.info(f"Total de registros: {len(df)}")
    
    # Mapear categorías
    df['garment_type'] = df['category'].map(CATEGORY_MAPPING).fillna('desconocido')
    
    # Filtrar registros válidos
    valid_mask = df['image'].notna() & (df['garment_type'] != 'desconocido')
    df = df[valid_mask].copy()
    
    # Verificar que las imágenes existan
    df['image_path'] = df['image'].apply(lambda x: str(DATA_PATH / x))
    df['exists'] = df['image_path'].apply(lambda x: Path(x).exists())
    df = df[df['exists']].copy()
    
    logger.info(f"Registros válidos: {len(df)}")
    logger.info(f"Categorías únicas: {df['garment_type'].nunique()}")
    logger.info(f"Distribución:\n{df['garment_type'].value_counts()}")
    
    # Limitar a muestras balanceadas (max 800 por categoría para mejor entrenamiento de categorías minoritarias como vestido)
    balanced_dfs = []
    for garment_type in df['garment_type'].unique():
        subset = df[df['garment_type'] == garment_type]
        sample_size = min(len(subset), 800)
        balanced_dfs.append(subset.sample(n=sample_size, random_state=42))
    
    df = pd.concat(balanced_dfs, ignore_index=True)
    logger.info(f"Después de balanceo: {len(df)} registros")
    
    return df

def create_generators(df):
    """Crea generadores de imágenes para entrenamiento"""
    train_df, val_df = train_test_split(df, test_size=0.2, stratify=df['garment_type'], random_state=42)
    
    logger.info(f"Train: {len(train_df)}, Val: {len(val_df)}")
    
    # Generador de datos
    datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        fill_mode='nearest'
    )
    
    val_datagen = ImageDataGenerator(rescale=1./255)
    
    # Preparar clases
    unique_classes = sorted(df['garment_type'].unique())
    class_indices = {cls: idx for idx, cls in enumerate(unique_classes)}
    
    logger.info(f"Clases: {unique_classes}")
    
    return train_df, val_df, datagen, val_datagen, class_indices

def build_model(num_classes):
    """Construye modelo usando MobileNetV2 con transfer learning"""
    logger.info(f"Construcción de modelo para {num_classes} clases")
    
    # Base model preentrenado
    base_model = MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Congelar capas base
    base_model.trainable = False
    
    # Modelo completo
    model = models.Sequential([
        layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3)),
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    logger.info(f"Modelo compilado")
    return model

def train_model():
    """Entrena el modelo"""
    # Cargar datos
    df = load_and_prepare_data()
    if df is None or len(df) == 0:
        logger.error("No se pudo cargar los datos")
        return False
    
    # Crear generadores
    train_df, val_df, train_datagen, val_datagen, class_indices = create_generators(df)
    
    # Crear modelo
    num_classes = len(class_indices)
    model = build_model(num_classes)
    model.summary()
    
    # Funciones para flow_from_dataframe
    def get_flow(df, datagen, is_training=True):
        return datagen.flow_from_dataframe(
            df,
            x_col='image_path',
            y_col='garment_type',
            target_size=(IMG_SIZE, IMG_SIZE),
            batch_size=BATCH_SIZE,
            class_mode='categorical',
            classes=class_indices,
            shuffle=is_training
        )
    
    train_generator = get_flow(train_df, train_datagen, is_training=True)
    val_generator = get_flow(val_df, val_datagen, is_training=False)
    
    # Callbacks
    early_stop = keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=3,
        restore_best_weights=True
    )
    
    reduce_lr = keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=2,
        min_lr=0.00001
    )
    
    # Entrenar
    logger.info("Iniciando entrenamiento...")
    history = model.fit(
        train_generator,
        epochs=EPOCHS,
        validation_data=val_generator,
        callbacks=[early_stop, reduce_lr]
    )
    
    # Guardar modelo
    logger.info(f"Guardando modelo en {MODEL_OUTPUT_PATH}")
    model.save(MODEL_OUTPUT_PATH)
    
    # Guardar clases
    np.save(CLASSES_OUTPUT_PATH, list(class_indices.keys()))
    logger.info(f"Guardando clases en {CLASSES_OUTPUT_PATH}")
    
    logger.info("Entrenamiento completado!")
    return True

if __name__ == '__main__':
    train_model()
