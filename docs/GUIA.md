# Guia do iDropWin, passo a passo

Este guia explica tudo do começo: o que é, como instalar, como mandar arquivos nos dois sentidos, onde as coisas ficam no seu PC e o que fazer quando algo não funciona.

- [1. O que é e como funciona](#1-o-que-é-e-como-funciona)
- [2. Instalar no PC](#2-instalar-no-pc)
- [3. O ícone perto do relógio](#3-o-ícone-perto-do-relógio)
- [4. Mandar do iPhone para o PC pelo QR code](#4-mandar-do-iphone-para-o-pc-pelo-qr-code)
- [5. Mandar pelo botão Compartilhar (o Atalho)](#5-mandar-pelo-botão-compartilhar-o-atalho)
- [6. Mandar do PC para o iPhone](#6-mandar-do-pc-para-o-iphone)
- [7. Onde fica tudo](#7-onde-fica-tudo)
- [8. Problemas comuns](#8-problemas-comuns)
- [9. Desinstalar](#9-desinstalar)

---

## 1. O que é e como funciona

O iDropWin transforma o seu PC num “receptor” dentro da sua rede de casa ou do escritório. O iPhone manda os arquivos direto para ele pelo Wi-Fi. Nada passa pela internet, nada vai para a nuvem e você não precisa de cabo nem de conta.

![Como o iDropWin funciona](como-funciona.png)

Você só precisa de duas coisas:

- **Um PC com Windows 10 ou 11.**
- **O iPhone e o PC na mesma rede.** O PC pode estar no Wi-Fi ou no cabo, desde que seja o mesmo roteador.

No iPhone não se instala nada: ele usa o Safari ou o app Atalhos, que já vêm nele.

## 2. Instalar no PC

1. Entre na página de [Releases](https://github.com/HelderLagos/iDropWin/releases/latest) e baixe o **iDropWin.exe**.
2. Coloque o arquivo onde preferir (por exemplo, em `Documentos`) e dê dois cliques nele.
3. **Aviso azul “O Windows protegeu o computador”:** aparece porque o app é novo e não tem assinatura digital paga. Clique em **Mais informações** e depois em **Executar assim mesmo**. Só aparece na primeira vez.
4. **Aviso do Firewall do Windows:** pergunta se o iDropWin pode usar a rede. Clique em **Permitir acesso**. Sem isso o iPhone não consegue falar com o PC.
   - Se a sua rede estiver marcada como **pública**, marque as duas caixas (Privadas e Públicas). Para ver qual é a sua: Configurações → Rede e Internet → clique na sua conexão.
5. A janela do iDropWin abre com o QR code e um ícone azul aparece perto do relógio. Está pronto.

> Prefere rodar pelo código? Com o Python 3.10 ou mais novo instalado, baixe o projeto e dê dois cliques em `iDropWin.pyw`. Não precisa instalar mais nada.

## 3. O ícone perto do relógio

O iDropWin fica rodando quietinho na bandeja do Windows, no canto da barra de tarefas. Se não estiver vendo o ícone, clique na setinha **^** ao lado do relógio. Dá pra arrastar o ícone de lá para a barra, para ele ficar sempre à vista.

![O ícone, o menu e o aviso](bandeja.png)

- **Dois cliques no ícone:** abre a janela com o QR code. Se ela já estiver aberta, só vem pra frente.
- **Botão direito no ícone:** abre o menu.
  - **Abrir iDropWin:** o mesmo que os dois cliques.
  - **Abrir pasta de recebidos:** abre a pasta onde os arquivos do iPhone chegam.
  - **Iniciar com o Windows:** marque para o iDropWin ligar sozinho quando o PC liga (sem abrir a janela, só o ícone).
  - **Sair:** desliga o iDropWin.
- **Quando chega arquivo**, o Windows mostra um aviso. Clicar no aviso abre a pasta.

Fechar a janela **não** desliga o iDropWin. Ele continua no ícone, pronto para receber. Para desligar de verdade, use **Sair** no menu.

## 4. Mandar do iPhone para o PC pelo QR code

É o jeito mais rápido de começar, sem configurar nada.

![A janela do iDropWin no PC](janela-pc.png)

1. No PC, dê dois cliques no ícone do iDropWin.
2. No iPhone, abra a **Câmera** e aponte para o QR code. Toque no link amarelo que aparece.
3. A página do iDropWin abre no Safari. Toque em **Escolher fotos ou arquivos**.
4. Escolha da **Fototeca** (fotos e vídeos) ou de **Escolher Arquivo** (app Arquivos, iCloud Drive, PDFs etc.). Pode escolher vários de uma vez.
5. A barra azul mostra o progresso. Quando aparecer **Enviado**, o arquivo já está no PC.

<p align="center"><img src="iphone.png" width="300" alt="A página do iDropWin no iPhone"></p>

**Dica:** na página do iDropWin no Safari, toque em Compartilhar → **Adicionar à Tela de Início**. Ela vira um ícone na tela do iPhone e abre como se fosse um app, sem precisar do QR code de novo.

## 5. Mandar pelo botão Compartilhar (o Atalho)

Esse é o jeito que mais parece o AirDrop: você está vendo uma foto, toca em **Compartilhar → Enviar pro PC** e pronto. Para isso, você cria um Atalho no iPhone uma vez só. Leva uns 3 minutos.

![O Atalho montado e os passos](atalho.png)

**Antes de começar:** pegue o endereço do seu PC. Abra a página do iDropWin no iPhone (pelo QR code), toque em **Atalho no Compartilhar → Ver** e em **Copiar**. Ele é parecido com `http://192.168.0.10:8765/upload?k=...`.

1. Abra o app **Atalhos** e toque em **+** (canto de cima).
2. Toque no nome em cima e mude para **Enviar pro PC**.
3. Toque em **ⓘ** (embaixo) e ligue **Mostrar na Folha de Compartilhamento**. Feche essa tela.
4. Vai aparecer um bloco “Receber **Qualquer** entrada da Folha de Compartilhamento”. Toque em **Qualquer** e deixe marcados só **Imagens**, **Mídia** e **Arquivos**. Toque em “Se não houver entrada: **Continuar**” e troque para **Solicitar Fotos**.
5. Toque em **Buscar Ações**, procure **Repetir com Cada** e adicione. Ele já usa a **Entrada do Atalho**.
6. Procure **Obter Conteúdo do URL** e arraste para **dentro** do Repetir (entre “Repetir” e “Terminar Repetição”).
7. Toque no campo **URL** e cole o endereço que você copiou.
8. Toque na setinha **>** (Mostrar Mais) dessa ação e configure:
   - **Método:** POST.
   - **Cabeçalhos:** toque em “Adicionar novo cabeçalho” duas vezes.
     - Primeiro: chave `X-Filename`. No valor, toque em **Item da Repetição**, toque nele de novo e escolha **Nome**.
     - Segundo: chave `X-Ext`. No valor, **Item da Repetição** → **Extensão do Arquivo**.
   - **Corpo da Solicitação:** escolha **Arquivo** e, no campo que aparece, **Item da Repetição**.
9. Por último, procure **Mostrar Notificação** e coloque **depois** do “Terminar Repetição”, com o texto `Enviado pro PC`.
10. Toque em **OK**.

**Testando:** abra uma foto no app Fotos, toque em Compartilhar, role a lista de ações e toque em **Enviar pro PC**. Na primeira vez, o iPhone pergunta se o Atalhos pode acessar a **rede local**: toque em **Permitir**.

> O nome do arquivo e a extensão servem para o arquivo chegar no PC com o nome certo (`IMG_4821.HEIC`, `Contrato.pdf`). Se faltar algum cabeçalho, o arquivo chega mesmo assim, com um nome tipo `iPhone 2026-12-06 17-42-10.jpg`.

## 6. Mandar do PC para o iPhone

1. Na janela do iDropWin, **arraste os arquivos** para a área “Arraste arquivos aqui” (ou clique nela para escolher).
2. No iPhone, abra a página do iDropWin. Os arquivos aparecem em **Do PC pra cá**.
3. Toque em **Baixar**. O arquivo vai para o app **Arquivos → Downloads**.
   - Foto ou vídeo: abra no app Arquivos, toque em Compartilhar → **Salvar Imagem** (ou Salvar Vídeo) para mandar para o app Fotos.
4. Quando não precisar mais, clique em **Tirar** na janela do PC para o arquivo sumir da lista.

## 7. Onde fica tudo

| O quê | Onde fica |
| --- | --- |
| Arquivos que chegam do iPhone | `Downloads\iDropWin` (ou pelo menu do ícone → Abrir pasta de recebidos) |
| Arquivos que você deixou para o iPhone baixar | `%APPDATA%\iDropWin\para-o-iphone` |
| Configurações | `%APPDATA%\iDropWin\config.json` |
| Registro de erros | `%APPDATA%\iDropWin\log.txt` |
| Arquivos que o iPhone baixou | No iPhone: app Arquivos → Downloads |
| Atalho “Enviar pro PC” | No iPhone: app Atalhos |

Para abrir uma pasta com `%APPDATA%`, aperte `Win + R`, cole o caminho e dê Enter.

**O que dá pra mudar no `config.json`** (feche o iDropWin pelo menu → Sair antes de editar, e abra de novo depois):

| Campo | O que faz |
| --- | --- |
| `pasta_recebidos` | Troca a pasta onde os arquivos chegam. Use barras duplas: `"D:\\Fotos do iPhone"` |
| `porta` | Porta do iDropWin na rede (padrão `8765`). Se trocar, refaça o QR e o Atalho |
| `chave` | A senha que vai no endereço. Apague a linha para gerar uma nova (e refaça o Atalho) |
| `notificar` | `false` desliga os avisos do Windows |

## 8. Problemas comuns

**O iPhone não abre a página (fica carregando ou dá erro).**
- Confira se o iPhone está no **mesmo Wi-Fi** que o PC (e não no 4G/5G, nem numa rede de convidados).
- O Firewall pode estar bloqueando. Aperte `Win`, digite **Permitir um aplicativo pelo Firewall do Windows**, clique em **Alterar configurações** e marque **Privada** e **Pública** no iDropWin (ou no Python, se roda pelo código).
- Se o PC tem mais de uma rede (VPN, máquina virtual), escolha outro endereço na lista **Endereço** da janela e escaneie o QR de novo.

**O Atalho parou de funcionar de um dia para o outro.**
O endereço do PC (o IP) provavelmente mudou depois que o roteador reiniciou. Abra a janela do iDropWin, veja o endereço novo e troque no Atalho. Para não acontecer mais, entre nas configurações do seu roteador e reserve um IP fixo para o PC (“reserva de DHCP”).

**Apareceu “Chave inválida”.**
O endereço no Atalho está diferente do que a janela do iDropWin mostra. Copie de novo pela página do iPhone (Atalho no Compartilhar → Copiar).

**Não aparece o aviso quando chega arquivo.**
Veja se o modo **Não incomodar** do Windows está ligado (clique no relógio). Também confira em Configurações → Sistema → Notificações se os avisos do iDropWin (ou do Python) estão permitidos.

**Não acho o ícone perto do relógio.**
Clique na setinha **^** ao lado do relógio. Se não estiver lá, o iDropWin está desligado: abra de novo pelo `iDropWin.exe`.

**As fotos chegam em .HEIC e o meu programa não abre.**
O iPhone tira fotos em HEIC por padrão. Dá para instalar as **Extensões de Imagem HEIF** grátis na Microsoft Store, ou mudar no iPhone em Ajustes → Câmera → Formatos → **Mais Compatível** (fotos passam a ser JPG).

**É seguro?**
Só quem tem a chave (que está no QR code e no Atalho) consegue mandar ou baixar arquivos, e a janela de controle só abre no próprio PC. A conexão não é criptografada, então use em redes de confiança, como a de casa ou do trabalho, e não em Wi-Fi público de café ou aeroporto.

## 9. Desinstalar

1. Clique com o botão direito no ícone → desmarque **Iniciar com o Windows** → **Sair**.
2. Apague o `iDropWin.exe`.
3. Se quiser apagar as configurações, apague a pasta `%APPDATA%\iDropWin`.
4. A pasta `Downloads\iDropWin` tem os seus arquivos recebidos: apague só se não precisar mais deles.
5. No iPhone, apague o Atalho “Enviar pro PC” no app Atalhos.
