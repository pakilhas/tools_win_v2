import os
import sys
import time
import uuid
import platform
import socket
import psutil
import requests
import subprocess
import threading
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
import logging

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

if getattr(sys, 'frozen', False):
    base_dir = os.path.dirname(sys.executable)
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

os.makedirs(r"C:\ProgramData\AgenteMonitor", exist_ok=True)
logging.basicConfig(filename=r"C:\ProgramData\AgenteMonitor\agente_monitor_debug.log", level=logging.DEBUG, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

LATEST_CHROME_TABS = []
UUID_FILE = r"C:\ProgramData\AgenteMonitor\.machine_uuid"

class LocalAgentHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        global LATEST_CHROME_TABS
        if self.path == '/update-tabs':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                tabs = json.loads(post_data.decode('utf-8'))
                if isinstance(tabs, list):
                    LATEST_CHROME_TABS = tabs
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"status":"ok"}')
            except Exception as e:
                self.send_response(500)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

def run_local_server():
    server_address = ('127.0.0.1', 9090)
    try:
        httpd = HTTPServer(server_address, LocalAgentHandler)
        logging.info("Servidor local HTTP rodando na porta 9090 (Aguardando Chrome)...")
        httpd.serve_forever()
    except Exception as e:
        logging.error(f"Não foi possível iniciar o servidor local na porta 9090: {e}")

def get_or_create_uuid():
    if os.path.exists(UUID_FILE):
        with open(UUID_FILE, 'r') as f:
            return f.read().strip()
    else:
        new_uuid = str(uuid.uuid4())
        with open(UUID_FILE, 'w') as f:
            f.write(new_uuid)
        return new_uuid

def get_system_info():
    os_info = f"{platform.system()} {platform.release()}"
    mem = psutil.virtual_memory()
    mem_total_gb = round(mem.total / (1024**3), 2)
    try:
        disk_path = '/' if platform.system() != 'Windows' else 'C:\\\\'
        disk = psutil.disk_usage(disk_path)
        disk_total_gb = round(disk.total / (1024**3), 2)
    except:
        disk_total_gb = 0

    cpu_info = f"{platform.processor()} - {psutil.cpu_count(logical=False)} Cores"
    if platform.system() == "Windows":
        cpu_out = ""
        try:
            cpu_out = subprocess.check_output(
                'powershell -Command "Get-CimInstance Win32_Processor | Select-Object -ExpandProperty Name"',
                shell=True, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            ).decode().strip()
            if "Get-CimInstance" in cpu_out:
                cpu_out = ""
        except Exception:
            pass
        if not cpu_out:
            try:
                wmic_out = subprocess.check_output('wmic cpu get name', shell=True, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).decode().strip()
                if "Name" in wmic_out:
                    cpu_out = wmic_out.split(chr(10))[1].strip()
            except Exception:
                pass
        if cpu_out:
            cpu_out = " ".join(cpu_out.split())
            cpu_info = f"{cpu_out} - {psutil.cpu_count(logical=False)} Cores"

    ip_address = socket.gethostbyname(socket.gethostname())
    mac_address = "Desconhecido"
    for interface, snics in psutil.net_if_addrs().items():
        for snic in snics:
            if snic.family == psutil.AF_LINK and snic.address and snic.address != '00:00:00:00:00:00':
                mac_address = snic.address
                break

    fabricante, serial = "Desconhecido", "Desconhecido"
    if platform.system() == "Windows":
        try:
            serial_out = subprocess.check_output('powershell -Command "Get-CimInstance Win32_BIOS | Select-Object -ExpandProperty SerialNumber"', shell=True, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).decode().strip()
            if serial_out: serial = serial_out
            vendor_out = subprocess.check_output('powershell -Command "Get-CimInstance Win32_ComputerSystem | Select-Object -ExpandProperty Manufacturer"', shell=True, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).decode().strip()
            if vendor_out: fabricante = vendor_out
        except:
            pass

    anydesk_id = ""
    if platform.system() == "Windows":
        for ad_path in (
            r"C:\ProgramData\AnyDesk\system.conf",
            os.path.join(os.environ.get("APPDATA", ""), "AnyDesk", "system.conf"),
        ):
            if os.path.exists(ad_path):
                try:
                    with open(ad_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line in f:
                            if line.startswith("ad.anynet.id="):
                                anydesk_id = line.split("=", 1)[1].strip()
                                break
                    if anydesk_id:
                        break
                except Exception:
                    pass

    return {
        "tipo": "Desktop/Notebook",
        "fabricante": fabricante, 
        "modelo": socket.gethostname(),
        "serial": serial,
        "sistema_operacional": os_info,
        "cpu": cpu_info,
        "memoria_total": f"{mem_total_gb} GB",
        "disco_total": f"{disk_total_gb} GB",
        "placa_rede": "Padrão",
        "mac_address": mac_address,
        "ip_address": ip_address,
        "anydesk": anydesk_id
    }

def get_open_processes():
    processos = []
    for proc in psutil.process_iter(['pid', 'name', 'username', 'memory_info']):
        try:
            info = proc.info
            if info['name']:
                mem_mb = round(info['memory_info'].rss / (1024 * 1024), 2) if info['memory_info'] else 0
                processos.append({
                    "pid": info['pid'],
                    "name": info['name'],
                    "username": info['username'] or "N/A",
                    "mem_mb": mem_mb
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return processos

def send_heartbeat(api_url, api_key, empresa_id, is_monitor=True):
    agente_uuid = get_or_create_uuid()
    info = get_system_info()
    processos = get_open_processes()
    
    global LATEST_CHROME_TABS
    if LATEST_CHROME_TABS:
        processos.extend(LATEST_CHROME_TABS)
        
    payload = {
        "agente_uuid": agente_uuid,
        "empresa_id": int(empresa_id),
        "dados_adicionais": {
            "is_monitor": is_monitor,
            "processos": processos
        },
        **info
    }

    headers = {
        "Content-Type": "application/json",
        "x-agent-token": api_key
    }

    url = f"{api_url}/api/agente/heartbeat"
    response = requests.post(url, json=payload, headers=headers, timeout=15)
    response.raise_for_status()
    return response.json()

def start_monitor(api_url, api_key, empresa_id, run_once=False):
    logging.info(f"Iniciando módulo de inventário (run_once={run_once})...")
    if not run_once:
        server_thread = threading.Thread(target=run_local_server, daemon=True)
        server_thread.start()
        time.sleep(2)
    
    if run_once:
        try:
            send_heartbeat(api_url, api_key, empresa_id, is_monitor=False)
            logging.info("Heartbeat único (inventário) enviado.")
        except Exception as e:
            logging.error(f"Erro no envio único: {e}")
        return

    while True:
        try:
            send_heartbeat(api_url, api_key, empresa_id, is_monitor=True)
            logging.info("Heartbeat enviado.")
        except Exception as e:
            logging.error(f"Erro: {e}")
        time.sleep(300) # 5 minutos
