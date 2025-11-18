import zipfile
import os

# Klasörün tam yolu — dikkat: ters slash (\) yerine çift ters slash (\\) kullanılmalı
dataset_folder = r"C:\Users\zehra\OneDrive\Masaüstü\SmlHc\datasets"

if not os.path.exists(dataset_folder):
    print("❌ Dataset klasörü bulunamadı. Lütfen yolu kontrol et:", dataset_folder)
else:
    print("✅ Dataset klasörü bulundu:", dataset_folder)

    for zip_file in os.listdir(dataset_folder):
        if zip_file.endswith(".zip"):
            zip_path = os.path.join(dataset_folder, zip_file)
            extract_folder = os.path.join(dataset_folder, zip_file.replace(".zip", ""))
            if not os.path.exists(extract_folder):
                os.makedirs(extract_folder)
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_folder)
            print(f"✅ {zip_file} açıldı → {extract_folder}")