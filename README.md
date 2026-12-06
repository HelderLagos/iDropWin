<p align="center"><img src="assets/idropwin.png" width="96" alt=""></p>

<h1 align="center">iDropWin</h1>

<p align="center">Passe fotos, vídeos e arquivos entre o iPhone e o Windows pelo Wi-Fi.<br>
Sem cabo, sem conta, sem nuvem e sem instalar nada no iPhone.</p>

<p align="center"><a href="#english">English below</a></p>

---

## Como funciona

O iDropWin fica no **ícone da bandeja**, perto do relógio. Dois cliques nele abrem uma janela com um QR code:

- **iPhone → PC:** aponte a câmera para o QR code e escolha as fotos ou arquivos. Eles chegam em `Downloads\iDropWin` e o Windows mostra um aviso.
- **iPhone → PC pelo Compartilhar:** crie o Atalho “Enviar pro PC” (passo a passo abaixo). Depois é só tocar em Compartilhar → **Enviar pro PC** em qualquer foto, vídeo ou arquivo.
- **PC → iPhone:** arraste arquivos na janela do iDropWin. Eles aparecem no iPhone para baixar.

Tudo passa direto pela sua rede local. Os arquivos não saem de casa.

## Instalar

1. Baixe o **iDropWin.exe** na página de [Releases](../../releases/latest).
2. Abra. Na primeira vez, o Windows pode mostrar “O Windows protegeu o computador” porque o app não é assinado: clique em **Mais informações → Executar assim mesmo**.
3. O Firewall do Windows pergunta se o iDropWin pode usar a rede: clique em **Permitir**. Se a sua rede estiver marcada como pública, marque também **Redes públicas** (ou mude a rede para Privada em Configurações → Rede e Internet).
4. Clique com o botão direito no ícone da bandeja e marque **Iniciar com o Windows** para ele estar sempre pronto.

O PC e o iPhone precisam estar na mesma rede Wi-Fi (o PC pode estar no cabo do mesmo roteador).

## Criar o Atalho “Enviar pro PC”

Faz uma vez só. A janela do iDropWin mostra estes passos com o seu endereço já preenchido.

1. No iPhone, abra o app **Atalhos**, toque em **+** e dê o nome **Enviar pro PC**.
2. Toque em **ⓘ** e ligue **Mostrar na Folha de Compartilhamento**. Deixe aceitando Imagens, Mídia e Arquivos. Em “Se não houver entrada”, escolha **Solicitar Fotos**.
3. Adicione **Repetir com Cada** com a **Entrada do Atalho**.
4. Dentro dele, adicione **Obter Conteúdo do URL** com o endereço que aparece na janela do iDropWin (`http://SEU-IP:8765/upload?k=SUA-CHAVE`). Para não digitar: abra a página do QR code no iPhone e use o botão Copiar em “Atalho no Compartilhar”.
5. Nas opções da ação: **Método** POST. **Cabeçalhos** `X-Filename` = Item da Repetição → Nome, e `X-Ext` = Item da Repetição → Extensão do Arquivo. **Corpo da Solicitação**: Arquivo → Item da Repetição.
6. No fim, fora do Repetir, adicione **Mostrar Notificação** com “Enviado pro PC”.

Na primeira vez, o iPhone pede acesso à rede local: toque em **Permitir**.

## Segurança

- O endereço leva uma chave aleatória criada no seu PC. Sem ela, ninguém na rede consegue mandar nem baixar arquivos.
- A janela de controle só abre no próprio PC.
- O iPhone só consegue baixar o que você arrastou para “Mandar pro iPhone”.
- A conexão é HTTP dentro da rede local, sem criptografia. Use em redes de confiança (casa, escritório), não em Wi-Fi público.

## Configuração

Fica em `%APPDATA%\iDropWin\config.json`:

| Campo | Para quê |
| --- | --- |
| `porta` | Porta do servidor (padrão 8765) |
| `chave` | Chave de acesso. Se trocar, refaça o QR e o Atalho |
| `pasta_recebidos` | Onde os arquivos chegam |
| `notificar` | Aviso do Windows ao receber |

Se o IP do PC mudar (depois de reiniciar o roteador), atualize o endereço no Atalho. Para evitar isso, reserve o IP do PC no roteador.

## Rodar pelo código

Precisa do Python 3.10+ e do Windows 10 ou 11. Não tem dependências.

```powershell
git clone https://github.com/HelderLagos/iDropWin.git
cd iDropWin
pythonw iDropWin.pyw
```

A janela usa o Microsoft Edge em modo app (já vem no Windows). O ícone da bandeja é feito direto com a API do Windows.

## Gerar o .exe

Cada tag `v*` enviada ao GitHub gera o `iDropWin.exe` sozinha pelo GitHub Actions e anexa na Release:

```powershell
git tag v1.0.0
git push --tags
```

---

<h2 id="english">English</h2>

iDropWin sends photos, videos and files between an iPhone and a Windows PC over your local Wi-Fi, with no cable, account or cloud, and nothing to install on the iPhone.

- It lives in the **system tray**. Double-click the icon to open a window with a QR code.
- **iPhone → PC:** scan the QR code with the iPhone camera and pick files. They land in `Downloads\iDropWin`.
- **iPhone → PC from the Share sheet:** build the “Enviar pro PC” Shortcut (steps above: Repeat with Each → Get Contents of URL, POST, headers `X-Filename` and `X-Ext`, body File).
- **PC → iPhone:** drag files onto the iDropWin window and download them on the iPhone.

Download **iDropWin.exe** from [Releases](../../releases/latest), or run `pythonw iDropWin.pyw` with Python 3.10+ (no dependencies). The interface is in Portuguese.

---

iDropWin is an independent project, not affiliated with Apple. iPhone and AirDrop are trademarks of Apple Inc.

Licença [MIT](LICENSE).
