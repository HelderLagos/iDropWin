<p align="center"><img src="assets/idropwin.png" width="96" alt=""></p>

<h1 align="center">iDropWin</h1>

<p align="center"><b>Um “AirDrop” para Windows.</b> Passe fotos, vídeos e arquivos entre o iPhone e o PC pelo Wi-Fi.<br>
Sem cabo, sem conta, sem nuvem e sem instalar nada no iPhone.</p>

<p align="center">
  <a href="https://github.com/HelderLagos/iDropWin/releases/latest"><b>⬇ Baixar o iDropWin.exe</b></a> ·
  <a href="docs/GUIA.md"><b>📖 Guia passo a passo</b></a> ·
  <a href="#english">English</a>
</p>

![Como o iDropWin funciona](docs/como-funciona.png)

## Em 1 minuto

1. **Baixe e abra** o [iDropWin.exe](https://github.com/HelderLagos/iDropWin/releases/latest). Permita no Firewall quando o Windows perguntar.
2. Um **ícone azul aparece perto do relógio**. Dois cliques nele abrem a janela com o QR code.
3. **Aponte a câmera do iPhone** para o QR code e escolha as fotos ou arquivos.
4. Eles chegam em **`Downloads\iDropWin`** e o Windows avisa.

O PC e o iPhone precisam estar na mesma rede (o PC pode estar no cabo do mesmo roteador).

## Como fica

<table>
<tr>
<td width="62%"><img src="docs/janela-pc.png" alt="Janela do iDropWin no PC"></td>
<td><img src="docs/iphone.png" alt="Página do iDropWin no iPhone"></td>
</tr>
<tr>
<td><b>No PC:</b> o QR code, o que chegou do iPhone e a área para arrastar arquivos que você quer mandar pro iPhone.</td>
<td><b>No iPhone:</b> uma página no Safari para mandar e baixar. Dá para pôr na tela de início como um app.</td>
</tr>
</table>

### Sempre à mão, perto do relógio

![Ícone na bandeja, menu e aviso](docs/bandeja.png)

Dois cliques abrem a janela. Botão direito tem **Abrir pasta de recebidos**, **Iniciar com o Windows** e **Sair**. Fechar a janela não desliga: o iDropWin continua no ícone, pronto para receber.

### Direto do botão Compartilhar do iPhone

Com o Atalho **“Enviar pro PC”**, você toca em Compartilhar em qualquer foto, vídeo ou arquivo e ele vai pro PC, igual ao AirDrop. Monta uma vez só no app Atalhos, em uns 3 minutos.

![O Atalho Enviar pro PC](docs/atalho.png)

O passo a passo detalhado está no [guia](docs/GUIA.md#5-mandar-pelo-botão-compartilhar-o-atalho). A janela do iDropWin também mostra os passos com o seu endereço já preenchido.

## Onde fica tudo

| O quê | Onde fica |
| --- | --- |
| Arquivos que chegam do iPhone | `Downloads\iDropWin` |
| Arquivos que você deixou para o iPhone baixar | `%APPDATA%\iDropWin\para-o-iphone` |
| Configurações (porta, chave, pasta) | `%APPDATA%\iDropWin\config.json` |
| Registro de erros | `%APPDATA%\iDropWin\log.txt` |
| O que o iPhone baixou | App Arquivos → Downloads |

Para mudar a pasta, a porta ou a chave, e para resolver problemas, veja o [guia completo](docs/GUIA.md).

## Primeira vez: dois avisos do Windows

- **“O Windows protegeu o computador”:** o app é novo e não tem assinatura digital paga. Clique em **Mais informações → Executar assim mesmo**.
- **Firewall:** clique em **Permitir acesso**. Se a sua rede estiver marcada como pública, marque também **Redes públicas**.

## Segurança

- O endereço leva uma **chave aleatória** criada no seu PC. Sem ela, ninguém na rede manda nem baixa nada.
- A janela de controle **só abre no próprio PC**.
- O iPhone só baixa o que você colocou em “Mandar pro iPhone”.
- A conexão é local e **não é criptografada**: use em redes de confiança (casa, trabalho), não em Wi-Fi público.

## Para quem quer mexer no código

Precisa do Windows 10/11 e do Python 3.10+. **Não tem nenhuma dependência.**

```powershell
git clone https://github.com/HelderLagos/iDropWin.git
cd iDropWin
pythonw iDropWin.pyw
```

| Arquivo | O que faz |
| --- | --- |
| `iDropWin.pyw` | Abre o app |
| `idropwin/app.py` | Liga tudo: servidor, ícone, janela, iniciar com o Windows |
| `idropwin/tray.py` | Ícone na bandeja, feito direto com a API do Windows |
| `idropwin/server.py` | Servidor local que recebe e entrega os arquivos |
| `idropwin/web/` | Janela do PC (`pc.html`), página do iPhone (`iphone.html`) e o gerador de QR code (`qr.js`) |

A janela usa o Microsoft Edge em modo app, que já vem no Windows. Cada tag `v*` enviada ao GitHub gera o `iDropWin.exe` sozinha pelo GitHub Actions e anexa na Release.

---

<h2 id="english">English</h2>

iDropWin is an AirDrop-style tool for Windows: it moves photos, videos and files between an iPhone and a PC over your local Wi-Fi, with no cable, account or cloud, and nothing to install on the iPhone.

- It lives in the **system tray**. Double-click the icon to open a window with a QR code.
- **iPhone → PC:** scan the QR code with the iPhone camera and pick files. They land in `Downloads\iDropWin`.
- **From the Share sheet:** build the “Enviar pro PC” Shortcut once (Repeat with Each → Get Contents of URL, POST, headers `X-Filename` and `X-Ext`, body File).
- **PC → iPhone:** drag files onto the iDropWin window, then download them on the iPhone.

Download **iDropWin.exe** from [Releases](https://github.com/HelderLagos/iDropWin/releases/latest), or run `pythonw iDropWin.pyw` with Python 3.10+ (no dependencies). The interface is in Portuguese.

---

iDropWin é um projeto independente, sem ligação com a Apple. iPhone e AirDrop são marcas da Apple Inc.

Licença [MIT](LICENSE): use, copie e modifique à vontade.
