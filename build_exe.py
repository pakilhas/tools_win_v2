import os
import subprocess
import sys

def main():
    print("=== Iniciando Processo de Compilacao do Executavel (Tools Win V2) ===")
    
    # 1. Verificar se todas as dependencias necessarias estao instaladas
    required_packages = [
        ("PyInstaller", "pyinstaller"),
        ("psutil", "psutil"),
        ("PIL", "pillow"),
        ("requests", "requests"),
        ("sv_ttk", "sv-ttk"),
    ]
    for import_name, pip_name in required_packages:
        try:
            __import__(import_name)
            print(f"[*] {pip_name} ja esta instalado.")
        except ImportError:
            print(f"[!] {pip_name} nao encontrado. Instalando via pip...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", pip_name], check=True)
                print(f"[+] {pip_name} instalado com sucesso!")
            except Exception as e:
                print(f"[-] Erro ao instalar {pip_name}: {e}")
                sys.exit(1)

    # 2. Converter favicon.png para favicon.ico usando Pillow
    logo_ico_exists = False
    if os.path.exists("favicon.png"):
        print("[*] Encontrado favicon.png. Convertendo para formato .ico...")
        try:
            from PIL import Image
            img = Image.open("favicon.png")
            # Salvar como arquivo .ico contendo multiplos tamanhos recomendados para Windows
            img.save("favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
            print("[+] favicon.ico gerado com sucesso!")
            logo_ico_exists = True
        except Exception as e:
            print(f"[!] Erro ao converter favicon.png para .ico: {e}")
            print("[*] A compilaçao continuara sem icone personalizado.")

    # 3. Configurar o comando do PyInstaller
    # --onefile: Empacota em um unico executavel
    # --noconsole: Oculta a janela de comando do console (já que temos interface grafica)
    # --uac-admin: Solicita privilegios de Administrador automaticamente ao executar
    # --add-data: Inclui as imagens dentro do executavel
    # --name: Nome do arquivo final gerado (Tools Win V2)
    # --icon: Icone do arquivo executavel (.ico)
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconsole",
        "--uac-admin",
        "--noupx",
        "--version-file=version_info.txt",
        "--add-data=logo.png;.",
        "--add-data=favicon.png;.",
        "--add-data=clear_site\\clear_skychart.py;clear_site",
        "--hidden-import=psutil",
        "--hidden-import=PIL",
        "--hidden-import=requests",
        "--hidden-import=sv_ttk",
        "--collect-all=sv_ttk",
        "--name=Tools Win V2",
        "app.py"
    ]

    rmm_dir = os.path.join("sistema_inventario", "Instalador_Agente_Monitor")
    for bin_name in ("agente_monitor.exe", "winsw.exe"):
        bin_path = os.path.join(rmm_dir, bin_name)
        if os.path.exists(bin_path):
            command.insert(-1, f"--add-data={bin_path};.")
    
    # Se o arquivo .ico foi gerado com sucesso, adiciona ao comando do PyInstaller
    if logo_ico_exists and os.path.exists("favicon.ico"):
        command.append("--icon=favicon.ico")

    print(f"[*] Executando comando: {' '.join(command)}")
    
    try:
        # Executar a compilacao
        subprocess.run(command, check=True)
        print("\n[+] Compilacao concluida com sucesso!")
        print("[+] O executavel 'Tools Win V2.exe' esta localizado na pasta 'dist/'.")
    except subprocess.CalledProcessError as e:
        print(f"\n[-] Erro durante a compilacao com PyInstaller: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[-] Erro inesperado: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
