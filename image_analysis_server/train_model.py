import os
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D
from tensorflow.keras.optimizers import Adam

# Veri seti yolu
dataset_dir = r"C:\Users\zehra\OneDrive\Masaüstü\SmlHc\datasets"

# ImageDataGenerator ile veri arttırma
train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,  # %20 doğrulama seti
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    horizontal_flip=True,
)

# Eğitim ve doğrulama setleri
train_generator = train_datagen.flow_from_directory(
    dataset_dir,
    target_size=(224, 224),
    batch_size=16,
    class_mode='categorical',
    subset='training'
)

validation_generator = train_datagen.flow_from_directory(
    dataset_dir,
    target_size=(224, 224),
    batch_size=16,
    class_mode='categorical',
    subset='validation'
)

# MobileNetV2 ön-eğitimli model
base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(128, activation='relu')(x)
predictions = Dense(train_generator.num_classes, activation='softmax')(x)

model = Model(inputs=base_model.input, outputs=predictions)

# Base model katmanlarını dondur (sadece son katmanı eğit)
for layer in base_model.layers:
    layer.trainable = False

# Modeli derle
model.compile(optimizer=Adam(learning_rate=0.001),
              loss='categorical_crossentropy',
              metrics=['accuracy'])

# Modeli eğit
model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=5
)

# Eğitilmiş modeli kaydet
model.save("hair_density_model.h5")
print("Model başariyla kaydedildi: hair_density_model.h5")

