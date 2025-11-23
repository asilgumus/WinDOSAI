import subprocess
import json
import re
import os
import winreg
from sentence_transformers import SentenceTransformer
import schedule
import time
import argparse
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# --- Komut Toplama Fonksiyonları ---

def get_help_commands():
    result = subprocess.run(["cmd", "/c", "help"], capture_output=True, text=True, encoding="cp850")
    lines = result.stdout.split("\n")
    commands = []
    for line in lines:
        match = re.match(r"(\S+)\s{2,}(.*)", line)
        if match:
            command_name, description = match.groups()
            commands.append({"command": command_name, "description": description.strip(), "parameters": get_command_parameters(command_name), "source": "cmd_help"})
    return commands


def get_command_parameters(command, is_external=False):
    try:
        if is_external:
            # Dışsal komutlar için parametre toplamayı atla (ve boş liste döndür)
            return []

        result = subprocess.run(["cmd", "/c", f"{command} /?"], capture_output=True, text=True, encoding="cp850", timeout=3)
        lines = result.stdout.split("\n")
        parameters = []
        for line in lines:
            match = re.match(r"\s+(/\S+)\s+(.*)", line)
            if match:
                param, desc = match.groups()
                parameters.append({"parameter": param.strip(), "description": desc.strip()})
        return parameters

    except Exception:
        return []


def get_powershell_commands():
    commands = []
    # Tüm cmdlet'leri al
    result = subprocess.run(["powershell", "-Command", "Get-Command | Select-Object Name, CommandType, Definition, Source | ConvertTo-Json"], capture_output=True, text=True)
    try:
        command_data = json.loads(result.stdout)
        for item in command_data:
            if item["CommandType"] in ["Cmdlet", "Alias", "Function"]:  # İlgili türleri filtrele
                command_name = item["Name"]
                description = item.get("Definition", "")  # Definition bazen boş olabiliyor.
                source = item.get("Source","PowerShell")

                # Parametreleri ve örnekleri al (temel düzeyde)
                param_result = subprocess.run(["powershell", "-Command", f"Get-Help {command_name} -Parameter * | Select-Object Name, ParameterType, Description | ConvertTo-Json"], capture_output=True, text=True)
                parameters = []
                try:
                    param_data = json.loads(param_result.stdout)
                    for p_item in param_data:
                        parameters.append({
                            "parameter": p_item.get("Name", ""),
                            "type": str(p_item.get("ParameterType", "")).replace("System.",""),  # System. önekini kaldır
                            "description": p_item.get("Description", "")
                        })
                except:
                    pass


                # Temel syntax (örnek kullanım)
                syntax_result = subprocess.run(["powershell", "-Command", f"(Get-Command {command_name}).Syntax"], capture_output=True, text=True)
                syntax = syntax_result.stdout.strip()


                commands.append({
                    "command": command_name,
                    "description": description,
                    "parameters": parameters,
                    "syntax": syntax,
                    "source": source
                })
    except Exception as e:
        print(f"PowerShell komutları alınırken hata: {e}")

    return commands



def get_external_commands():
    result = subprocess.run(["cmd", "/c", "where *.exe *.bat *.cmd"], capture_output=True, text=True, encoding="cp850")
    commands = []
    for line in result.stdout.split("\n"):
        if line.strip():
            command_name = line.strip().split("\\")[-1].split(".")[0]
            description = f"External command: {command_name}"
            # Parametre toplamayı atla (is_external=True)
            commands.append({"command": command_name, "description": description, "parameters": [], "source": "external"})
    return commands


def get_path_commands():
    commands = []
    for path in os.getenv("PATH").split(";"):
        if os.path.exists(path):
            for file in os.listdir(path):
                if file.endswith((".exe", ".bat", ".cmd")):
                    command_name = file.split(".")[0]
                    description = f"Found in PATH: {command_name}"
                    # Parametre toplamayı atla (is_external=True)
                    commands.append({"command": command_name, "description": description, "parameters": [], "source": "path"})
    return commands


def get_registry_commands():
    key_path = r"Software\\Microsoft\\Windows\\CurrentVersion\\App Paths"
    commands = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
            for i in range(winreg.QueryInfoKey(key)[0]):
                alias = winreg.EnumKey(key, i)
                command_name = alias.split(".")[0]
                description = f"Registered application shortcut: {command_name}"
                # Parametre toplamayı atla (is_external=True)
                commands.append({"command": command_name, "description": description, "parameters": [], "source": "registry"})
    except Exception as e:
        print(f"Kayıt defteri komutları alınırken hata: {e}")  # Hata mesajı ekle
    return commands



# --- Veri Seti Oluşturma ve Güncelleme ---

def create_dataset():
    all_commands = get_help_commands() + get_powershell_commands() + get_external_commands() + get_path_commands() + get_registry_commands()

    # Anlamsal arama için embedding'leri oluştur
    model = SentenceTransformer('all-MiniLM-L6-v2')
    for command in all_commands:
        # Açıklama ve komut adını birleştirerek daha iyi embedding elde et
        combined_text = f"{command['command']}: {command['description']}"
        command["embedding"] = model.encode(combined_text).tolist()

    with open("cmd_commands.json", "w", encoding="utf-8") as file:
        json.dump(all_commands, file, indent=4, ensure_ascii=False)
    print("Veri seti oluşturuldu/güncellendi.")

# --- Arama Fonksiyonu ---

def search_commands(query, top_n=5):
    with open("cmd_commands.json", "r", encoding="utf-8") as file:
        all_commands = json.load(file)

    model = SentenceTransformer('all-MiniLM-L6-v2')
    query_embedding = model.encode(query)

    command_embeddings = np.array([c["embedding"] for c in all_commands])
    similarities = cosine_similarity([query_embedding], command_embeddings)[0]

    top_indices = similarities.argsort()[-top_n:][::-1]
    results = [all_commands[i] for i in top_indices]

    formatted_results = []
    for command in results:
        formatted_command = {
            "command": command["command"],
            "description": command["description"],
            "source": command["source"],
            "parameters": command.get("parameters", []),
            "syntax": command.get("syntax", "")
        }
        formatted_results.append(formatted_command)

    return formatted_results


# --- CLI Arayüzü ---

def main():
    parser = argparse.ArgumentParser(description="Windows komutları arama aracı.")
    parser.add_argument("query", type=str, nargs="?", help="Aranacak komut veya açıklama.")
    parser.add_argument("-u", "--update", action="store_true", help="Veri setini güncelle.")
    parser.add_argument("-n", "--number", type=int, default=5, help="Gösterilecek maksimum sonuç sayısı (varsayılan: 5).")
    parser.add_argument("-s", "--source", type=str, help="Sonuçları kaynağa göre filtrele (örneğin, cmd_help, PowerShell, external, path, registry).")

    args = parser.parse_args()

    if args.update:
        create_dataset()
    elif args.query:
        results = search_commands(args.query, top_n=args.number)

        if args.source:
            results = [r for r in results if r["source"] == args.source]

        if results:
            print(f"\n{len(results)} sonuç bulundu:\n")
            for i, command in enumerate(results):
                print(f"{i+1}. Komut: {command['command']}")
                print(f"   Açıklama: {command['description']}")
                print(f"   Kaynak: {command['source']}")
                if command["parameters"]:
                    print(f"   Parametreler:")
                    for param in command['parameters']:
                        print(f"     - {param.get('parameter', param.get('Name',''))}: {param.get('description', '')} (Tip: {param.get('type', 'Bilinmiyor')})")
                if command.get("syntax"):
                    print(f"    Syntax: {command['syntax']}")
                print("-" * 40)
        else:
            print("Eşleşen komut bulunamadı.")
    else:
        parser.print_help()


# --- Otomatik Güncelleme (Basit) ---

schedule.every(7).days.do(create_dataset)

def run_scheduled_tasks():
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    import threading
    scheduler_thread = threading.Thread(target=run_scheduled_tasks)
    scheduler_thread.daemon = True
    scheduler_thread.start()

    main()