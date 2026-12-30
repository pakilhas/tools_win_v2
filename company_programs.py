import json
import os

CONFIG_PATH = r"C:\ProgramData\ToolsWin\empresas_programas.json"

# Mapeamento padrão de programas conhecidos:
# tipo: "online" (choco/winget), "feature" (DISM Windows Feature), "offline" (pasta programas), "manual" (procedimento/config)
PROGRAM_CATALOG = {
    "Google Chrome": {"type": "online", "choco": "googlechrome", "winget": "Google.Chrome"},
    "Mozilla Firefox": {"type": "online", "choco": "firefox", "winget": "Mozilla.Firefox"},
    "Firefox": {"type": "online", "choco": "firefox", "winget": "Mozilla.Firefox"},
    "Brave Browser": {"type": "online", "choco": "brave", "winget": "Brave.Brave"},
    "AnyDesk": {"type": "online", "choco": "anydesk", "winget": "AnyDeskSoftwareGmbH.AnyDesk", "offline_prefix": "anydesk"},
    "AnyDesk próprio": {"type": "offline", "offline_prefix": "anydesk", "choco": "anydesk", "winget": "AnyDeskSoftwareGmbH.AnyDesk"},
    "Google Drive": {"type": "online", "choco": "googledrive", "winget": "Google.GoogleDrive"},
    "Drive sob demanda": {"type": "online", "choco": "googledrive", "winget": "Google.GoogleDrive"},
    "OneDrive": {"type": "online", "choco": "onedrive", "winget": "Microsoft.OneDrive"},
    "WinRAR": {"type": "online", "choco": "winrar", "winget": "RARLab.WinRAR", "offline_prefix": "winrar"},
    "7-Zip": {"type": "online", "choco": "7zip", "winget": "7zip.7zip"},
    "Adobe": {"type": "online", "choco": "adobereader", "winget": "Adobe.Acrobat.Reader.64-bit"},
    "Adobe Acrobat Reader": {"type": "online", "choco": "adobereader", "winget": "Adobe.Acrobat.Reader.64-bit"},
    "Java": {"type": "online", "choco": "javaruntime", "winget": "Oracle.JavaRuntimeEnvironment"},
    "Java 451": {"type": "offline", "offline_prefix": "jre", "choco": "javaruntime", "winget": "Oracle.JavaRuntimeEnvironment"},
    "MicroSIP": {"type": "online", "choco": "microsip", "winget": "MicroSIP.MicroSIP"},
    "Microsoft Teams": {"type": "online", "choco": "microsoft-teams", "winget": "Microsoft.Teams"},
    "Teams Empresarial": {"type": "online", "choco": "microsoft-teams", "winget": "Microsoft.Teams"},
    "Microsoft Office": {"type": "online", "choco": None, "winget": "Microsoft.Office", "offline_prefix": "officesetup"},
    "Office Ativa": {"type": "online", "choco": None, "winget": "Microsoft.Office", "offline_prefix": "officesetup"},
    "Office próprio": {"type": "offline", "offline_prefix": "officesetup", "winget": "Microsoft.Office"},
    "OpenVPN": {"type": "online", "choco": "openvpn-connect", "winget": "OpenVPNTechnologies.OpenVPNConnect"},
    "DWAgent": {"type": "online", "choco": None, "winget": "DWService.DWAgent", "offline_prefix": "dwagent"},
    "GChat": {"type": "offline", "offline_prefix": "gchat"},
    "Bitdefender": {"type": "offline", "offline_prefix": "bitdefender"},
    "Kaspersky": {"type": "offline", "offline_prefix": "kaspersky"},
    "Trend Micro": {"type": "offline", "offline_prefix": "trend"},
    "Work Monitor": {"type": "offline", "offline_prefix": "work"},
    "VPN Diretores": {"type": "offline", "offline_prefix": "vpn"},
    "HiPhone": {"type": "offline", "offline_prefix": "hiphone"},
    "Syngoo": {"type": "offline", "offline_prefix": "syngoo"},
    "PFSense": {"type": "offline", "offline_prefix": "pfsense"},
    "Instalador Agente": {"type": "offline", "offline_prefix": "instalador"},
    "Tools Win V2": {"type": "offline", "offline_prefix": "tools win"},
    "Tools Win V2 3": {"type": "offline", "offline_prefix": "tools win"},
    ".NET Framework 3.5": {"type": "feature", "feature": "NetFx3"},
    "SMB 1.0": {"type": "feature", "feature": "SMB1Protocol"},
    "SharePoint": {"type": "manual"},
    "Conta Microsoft": {"type": "manual"},
    "Licença Conta Microsoft": {"type": "manual"},
    "Domínio": {"type": "manual"},
    "Google Online": {"type": "manual"},
    "ATIVAÇÃO": {"type": "manual"},
    "Wallpaper": {"type": "manual"},
}

DEFAULT_COMPANIES = {
    "1. ACONSULT": [
        "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Office Ativa", "WinRAR", "Adobe", "Java", "MicroSIP", "Work Monitor"
    ],
    "2. ATL": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Office Ativa", "GChat", "WinRAR", "Adobe", "Java",
        "VPN Diretores", "HiPhone", "DWAgent"
    ],
    "3. BARREIROS": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Office Ativa", "WinRAR", "Adobe", "Java", ".NET Framework 3.5"
    ],
    "4. CBS": [
        "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Office Ativa", "WinRAR", "Adobe", "Java", ".NET Framework 3.5"
    ],
    "5. CONNECTA": [
        "Kaspersky", "AnyDesk próprio", "Google Chrome", "Mozilla Firefox",
        "SharePoint", "OneDrive", "Conta Microsoft", "Microsoft Teams",
        "7-Zip", "Adobe", "Java", "Syngoo", ".NET Framework 3.5", "SMB 1.0"
    ],
    "6. COTA": [
        "Kaspersky", "AnyDesk", "Firefox", "SharePoint", "OneDrive",
        "Conta Microsoft", "Teams Empresarial", "WinRAR", "Adobe", "Java",
        "OpenVPN", "MicroSIP", ".NET Framework 3.5", "Domínio", "Work Monitor"
    ],
    "7. G4": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Office Ativa", "Microsoft Teams", "WinRAR", "Adobe", "Java",
        "PFSense", "MicroSIP", ".NET Framework 3.5"
    ],
    "8. GSS": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Google Online",
        "Microsoft Teams", "WinRAR", "Adobe", "Java", ".NET Framework 3.5"
    ],
    "9. GRUPO RC": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Office Ativa", "Microsoft Teams", "WinRAR", "Adobe", "Java",
        "MicroSIP", ".NET Framework 3.5"
    ],
    "10. INFOLAUTO": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Mozilla Firefox",
        "Office Ativa", "Microsoft Teams", "WinRAR", "Adobe", "Java",
        ".NET Framework 3.5", "SMB 1.0"
    ],
    "11. KEVENOLL": [
        "Trend Micro", "AnyDesk", "Google Chrome", "Mozilla Firefox", "Google Drive",
        "Conta Microsoft", "WinRAR", "Adobe", "Java", ".NET Framework 3.5"
    ],
    "12. POWER TRADE": [
        "Bitdefender", "AnyDesk", "Google Chrome", "Mozilla Firefox",
        "Drive sob demanda", "Licença Conta Microsoft", "Microsoft Teams",
        "WinRAR", "Adobe", "Java", ".NET Framework 3.5"
    ],
    "13. PROALOG": [
        "AnyDesk", "Google Chrome", "Mozilla Firefox", "SharePoint", "OneDrive",
        "Office próprio", "Microsoft Teams", "WinRAR", "Adobe", "Java",
        "MicroSIP", ".NET Framework 3.5"
    ],
    "14. YAHO": [
        "Kaspersky", "AnyDesk", "Google Chrome", "Mozilla Firefox",
        "SharePoint", "OneDrive", "Office Ativa", "Microsoft Teams",
        "WinRAR", "Adobe", "Java", ".NET Framework 3.5"
    ],
    "INSTALAÇÃO PADRÃO": [
        "Adobe", "AnyDesk", "Google Chrome", "Mozilla Firefox", "Java 451",
        "Microsoft Office", "WinRAR", "Tools Win V2", "Tools Win V2 3",
        "Instalador Agente", "ATIVAÇÃO", "Wallpaper"
    ],
}


def _build_default_data():
    companies = {}
    for comp_name, prog_names in DEFAULT_COMPANIES.items():
        items = []
        for pname in prog_names:
            meta = dict(PROGRAM_CATALOG.get(pname, {"type": "manual"}))
            items.append({"name": pname, **meta})
        companies[comp_name] = items
    return {"companies": companies}


def load_companies_data():
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    if not os.path.exists(CONFIG_PATH):
        data = _build_default_data()
        save_companies_data(data)
        return data
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or "companies" not in data:
            raise ValueError("Formato inválido")
        return data
    except Exception:
        data = _build_default_data()
        save_companies_data(data)
        return data


def save_companies_data(data):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def reset_companies_data():
    data = _build_default_data()
    save_companies_data(data)
    return data
