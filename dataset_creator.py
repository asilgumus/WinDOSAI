import subprocess
import json
import re
import os
import winreg

def get_help_commands():
    result = subprocess.run(["cmd", "/c", "help"], capture_output=True, text=True, encoding="cp850")
    lines = result.stdout.split("\n")
    commands = []
    for line in lines:
        match = re.match(r"(\S+)\s{2,}(.*)", line)
        if match:
            command_name, description = match.groups()
            commands.append({"command": command_name, "description": description.strip(), "parameters": get_command_parameters(command_name)})
    return commands

def get_external_commands():
    result = subprocess.run(["cmd", "/c", "where *.exe *.bat *.cmd"], capture_output=True, text=True, encoding="cp850")
    commands = []
    for line in result.stdout.split("\n"):
        if line.strip():
            command_name = line.strip().split("\\")[-1].split(".")[0]
            description = f"External command: {command_name}"
            commands.append({"command": command_name, "description": description, "parameters": get_command_parameters(command_name, is_external=True)})
    return commands

def get_path_commands():
    commands = []
    for path in os.getenv("PATH").split(";"):
        if os.path.exists(path):
            for file in os.listdir(path):
                if file.endswith((".exe", ".bat", ".cmd")):
                    command_name = file.split(".")[0]
                    description = f"Found in PATH: {command_name}"
                    commands.append({"command": command_name, "description": description, "parameters": get_command_parameters(command_name, is_external=True)})
    return commands

def get_registry_commands():
    key_path = r"Software\\Microsoft\\Windows\\CurrentVersion\\App Paths"
    commands = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
            for i in range(winreg.QueryInfoKey(key)[0]):
                alias = winreg.EnumKey(key, i)
                command_name = alias.split(".")[0]
                commands.append({"command": command_name, "description": "Registered application shortcut", "parameters": get_command_parameters(command_name, is_external=True)})
    except Exception:
        pass
    return commands

def get_command_parameters(command, is_external=False):
    try:
        if is_external:
            return []  # Harici programlar genellikle /? desteklemez, GUI açabilir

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

# Tüm komutları al
all_commands = get_help_commands() + get_external_commands() + get_path_commands() + get_registry_commands()

# JSON dosyasına kaydet
with open("cmd_commands.json", "w", encoding="utf-8") as file:
    json.dump(all_commands, file, indent=4, ensure_ascii=False)

print("Tüm DOS komutları, açıklamaları ve parametreleri JSON dosyasına kaydedildi.")
