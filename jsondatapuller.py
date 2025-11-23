import json
with open("cmd_commands.json", "r", encoding="utf-8") as f:
    data = json.load(f)
description = input("Description: ")
sonuc = [kisi["command"] for kisi in data if kisi["description"] == description]
if sonuc:
    print("Bulunan komutlar:", ", ".join(sonuc))
else:
    print("Bu descriptiona sahip komut bulunulamadı.")
