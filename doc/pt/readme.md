# mostrar numa janela informações da rede

## Informações
* Autores: Francisco Figueiredo farfpt@gmail.com e Nuno Costa nrfcosta21@gmail.com

Francisco Figueiredo na preparação do extra.

 Nuno Costa na melhoria feita no código tendo como base o extra wifiInfo.
* Criado em 26/01/2026
* Compatibilidade: NVDA versão 2019.3 e posteriores
* [Download da versão estável](https://github.com/franciscoarsfigueiredo/wifiInfo/releases/latest/download/wifiInfo.nvda-addon)

## Apresentação
Este complemento mostra uma janela com o nome da rede sem fios atual, a palavra passe dessa rede, o IP v4 da máquina, IP v4 do gateway, o IP v4 externo, o IP v6 e realiza um teste de velocidade da rede.
tem ainda dois botões, um para copiar o texto para a área de transferência e outro para fechar a janela.
* O comando é NVDA+Alt+N, que pode ser alterado na categoria «Obter dados da rede» em Definir comandos. A função também está disponível no menu Ferramentas do NVDA.

## Alterações

Versão 1.0
* Lançamento inicial

versão 2.0 
* adicionado IP v6

adicionado o teste de velocidade.

### Versão 2.1

Adicionada compatibilidade com o NVDA 2026.1.

### Versão 2.1.1

Versão estável para o NVDA 2026.

### Versão 2.1.2

Adicionado um sinal sonoro intermitente durante a recolha dos dados da rede, que termina quando o processamento acaba ou é interrompido por erro.

### Versão 2.1.3

Adicionada a opção «Obter dados da rede» ao menu Ferramentas do NVDA e uma categoria com o mesmo nome em Definir comandos. Corrigida a inicialização do menu para evitar falhas no carregamento do extra e acrescentado o registo de erros relacionados com o menu. Mantidos o atalho NVDA+Alt+N e o sinal sonoro.

### Versão 2.1.4

Adicionada a tradução inglesa das mensagens e da documentação. Uniformizadas as pastas portuguesas da documentação e das traduções para «pt», mantendo o português como idioma original. Mantidas as restantes funcionalidades.

### Versão 2.1.5

Versão experimental: teste de velocidade por HTTPS na rede da Cloudflare, implementado em Python sem executáveis externos. Apresenta o operador (quando disponível), o centro de dados, a latência HTTP sem carga, jitter, download e upload. As velocidades são estimadas pelo percentil 90 de várias transferências, com um máximo de 83 MB em cada sentido; podem diferir do teste no navegador. Não mede perda de pacotes. A Cloudflare recebe o IP público e os dados de teste; se necessário, o IP público é consultado na RIPEstat para identificar o operador. Não são enviados a palavra-passe nem o nome da rede. Não é feita partilha opcional dos resultados. A versão é apenas para testes privados, até à validação das condições de utilização e do funcionamento.

A latência é estimada pela mediana de 20 pedidos HTTPS sem corpo, descontando o tempo de processamento informado pelo servidor. O jitter é a média das diferenças absolutas entre amostras consecutivas. O resultado não equivale a um ping ICMP e pode diferir do navegador.
