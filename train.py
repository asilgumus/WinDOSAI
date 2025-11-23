from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Modeli yükleme
model = SentenceTransformer("all-MiniLM-L6-v2")

# Komutlar ve açıklamalar
komutlar = ["kopyala", "sil", "taşı"]
aciklamalar = [
    "bir dosyayı kopyala",
    "bir dosyayı sil",
    "bir dosyayı taşı",
]

# Açıklamaların vektörlerini hesaplama
aciklama_vektorleri = model.encode(aciklamalar)

def komut_bul(kullanici_girisi):
    # Kullanıcı girdisinin vektörünü hesaplama
    kullanici_vektoru = model.encode([kullanici_girisi])

    # Benzerlikleri hesaplama
    benzerlikler = cosine_similarity(kullanici_vektoru, aciklama_vektorleri)

    # En iyi eşleşmeyi bulma
    en_iyi_eslesme = np.argmax(benzerlikler)

    # En iyi eşleşen komutu döndürme
    return komutlar[en_iyi_eslesme]

# Örnek kullanım
print(komut_bul("belgemi çoğaltmam gerekiyor"))  # Çıktı: kopyala
print(komut_bul("dosyayı kaldırmak istiyorum"))  # Çıktı: sil
print(komut_bul("dökümanı başka yere götür")) # Çıktı : taşı