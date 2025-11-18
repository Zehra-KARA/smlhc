import os

# Ana veri klasörünün yolu
dataset_folder = "../datasets"

# Geçerli resim uzantıları
valid_extensions = [".jpg", ".jpeg", ".png"]

# Her alt klasörü dolaş
for root, dirs, files in os.walk(dataset_folder):
    image_count = 0
    for file in files:
        if any(file.lower().endswith(ext) for ext in valid_extensions):
            image_count += 1

    if image_count > 0:
        relative_path = os.path.relpath(root, dataset_folder)
        print(f"📁 Klasör: {relative_path}")
        print(f"✅ Geçerli resim sayısı: {image_count}\n")
