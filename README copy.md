# Gerenciador de Instalação de Programas 

Este é um script Python que automatiza a instalação de programas em computadores Windows. Ele possui uma interface visual aprimorada no terminal e pode instalar aplicativos via Chocolatey, Winget e a partir de executáveis locais.

## Como Funciona

### Fluxo Principal:
1. Verifica se está sendo executado como administrador (caso contrário, solicita os privilégios).
2. Cria a pasta `programas` para guardar instaladores locais caso não exista.
3. Instala o Chocolatey e/ou Winget (se necessário e se houver conectividade).
4. Exibe um menu interativo e estruturado com cores para escolher o método de instalação ou programas individualmente.
5. Instala cada programa da lista:
   - Via Chocolatey / Winget para programas online.
   - Via executáveis locais para instalações offline (ex: OfficeSetup.exe, winrar.exe).
6. Gera log detalhado de falhas no arquivo `instalador.log`.

### Características:
- **Novo Layout Premium:** Interface baseada em texto (CLI) moderna com caixas delimitadoras e cores para facilitar a leitura.
- Download de dependências com barra de progresso.
- Tratamento robusto de erros e verificação de conectividade.
- Suporte a instalações silenciosas.
- Relatório detalhado no final da execução.

### Programas Inclusos por Padrão:
* **Online:** MicroSIP, Google Drive, Google Chrome, Mozilla Firefox, Adobe Acrobat Reader, Java Runtime, 7-Zip, VLC Media Player, Notepad++, Zoom, WhatsApp, Visual Studio Code e Spotify.
* **Winget/ODT:** Office 365 Business.
* **Offline (pasta `programas`):** WinRAR, AnyDesk e Office 365.

### Bibliotecas Utilizadas:
| Biblioteca       | Função principal                          |
|------------------|-------------------------------------------|
| `os`             | Operações de sistema de arquivos e ANSI   |
| `sys`            | Controle do ambiente Python               |
| `subprocess`     | Execução de comandos externos             |
| `ctypes`         | Elevação de privilégios de administrador  |
| `urllib.request` | Download de arquivos                      |
| `ssl`            | Conexões HTTPS seguras                    |
| `shutil`         | Operações avançadas de arquivos           |

### Gerar arquivo .exe 

Execute o comando:
```bash
pyinstaller --onefile --icon=seu_icone.ico --name "NomeDoExecutavel" instalador.py
```

- Substitua `seu_icone.ico` pelo nome do seu arquivo de ícone.
- O ícone deve estar no formato `.ico`.
- Mantenha o arquivo de ícone na mesma pasta do script ou especifique o caminho completo.
