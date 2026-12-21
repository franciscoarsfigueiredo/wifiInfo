# mostrar numa janela informações da rede

## Informações
* Autores: Francisco Figueiredo farfpt@gmail.com e Nuno Costa nrfcosta21@gmail.com

Francisco Figueiredo na preparação do extra.

 Nuno Costa na melhoria feita no código tendo como base o extra wifiInfo.
* Criado em 26/01/2026
* Compatibilidade: consulte o manifesto do extra para conhecer as versões do NVDA suportadas.
* [Download da versão mais recente](https://github.com/franciscoarsfigueiredo/wifiInfo/releases/latest/download/wifiInfo.nvda-addon)

## Apresentação
Este complemento mostra uma janela com o nome da rede sem fios atual, a palavra passe dessa rede, o IP v4 da máquina, IP v4 do gateway, o IP v4 externo, o IP v6 e realiza um teste de velocidade da rede.
tem ainda dois botões, um para copiar o texto para a área de transferência e outro para fechar a janela.
* O comando é NVDA+Alt+N, que pode ser alterado na categoria «Obter dados da rede» em Definir comandos. A função também está disponível no menu Ferramentas do NVDA.

## Teste de velocidade

Teste de velocidade por HTTPS na rede da Cloudflare, implementado em Python sem executáveis externos. Apresenta o operador (quando disponível), o centro de dados, a latência HTTP sem carga, jitter, download e upload. As velocidades são estimadas pelo percentil 90 de várias transferências, com um máximo de 83 MB em cada sentido; podem diferir do teste no navegador. Não mede perda de pacotes. A Cloudflare recebe o IP público e os dados de teste; se necessário, o IP público é consultado na RIPEstat para identificar o operador. Não são enviados a palavra-passe nem o nome da rede. Não é feita partilha opcional dos resultados. Foi pedido à Cloudflare um esclarecimento sobre as condições de utilização do serviço por aplicações de terceiros.

A latência é estimada pela mediana de 20 pedidos HTTPS sem corpo, descontando o tempo de processamento informado pelo servidor. O jitter é a média das diferenças absolutas entre amostras consecutivas. O resultado não equivale a um ping ICMP e pode diferir do navegador.

## Alterações

Consulte o [histórico de alterações](https://github.com/franciscoarsfigueiredo/wifiInfo/blob/main/CHANGELOG.md) no GitHub.
