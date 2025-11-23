import json
from deep_translator import GoogleTranslator

def load_language_settings():
    try:
        with open("language_settings.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"source": "auto", "target": "tr"}  # Default: auto -> Turkish

def save_language_settings(source, target):
    with open("language_settings.json", "w", encoding="utf-8") as file:
        json.dump({"source": source, "target": target}, file, ensure_ascii=False, indent=4)

def translate_text(text, settings):
    translator = GoogleTranslator(source=settings["source"], target=settings["target"])
    return translator.translate(text)

def change_language():
    source = input("Kaynak dil kodunu girin (örneğin, 'en', 'auto' bırakmak için boş bırakın): ")
    target = input("Hedef dil kodunu girin (örneğin, 'tr'): ")

    # Boş girişleri varsayılan değerlerle değiştir
    source = source if source else "auto"
    target = target if target else "tr"  # Or you could use the existing target from settings

    save_language_settings(source, target)
    print(f"Dil ayarları güncellendi: {source} -> {target}")

def main():
    settings = load_language_settings()
    print("Mevcut dil ayarları:", settings)

    while True:
        action = input("Çeviri yapmak için 'c', dil ayarlarını değiştirmek için 'd', çıkmak için 'q' girin: ").lower()

        if action == 'q':
            break
        elif action == 'd':
            change_language()
            settings = load_language_settings()  # Update settings after changing
        elif action == 'c':
            text = input("Çevrilecek metni girin: ")
            translated_text = translate_text(text, settings)
            print("Çeviri:", translated_text)
            print("-" * 20)  # Separator for clarity
        else:
            print("Geçersiz seçim. Lütfen 'c', 'd' veya 'q' girin.")

if __name__ == "__main__":
    main()