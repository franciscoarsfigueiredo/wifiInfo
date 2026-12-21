# Histórico de alterações

## 2.1.6

- Atualizado o manifesto para declarar compatibilidade com o NVDA 2027.1.
- Simplificada a documentação em português e inglês, com ligações permanentes para a versão mais recente e para o histórico de alterações.
- Sem alterações ao código do extra.

## 2.1.5

- Teste de velocidade por HTTPS na rede da Cloudflare, implementado em Python sem executáveis externos. Apresenta o operador (quando disponível), o centro de dados, a latência HTTP sem carga, jitter, download e upload. As velocidades são estimadas pelo percentil 90 de várias transferências, com um máximo de 83 MB em cada sentido; podem diferir do teste no navegador. Não mede perda de pacotes. A Cloudflare recebe o IP público e os dados de teste; se necessário, o IP público é consultado na RIPEstat para identificar o operador. Não são enviados a palavra-passe nem o nome da rede. Não é feita partilha opcional dos resultados. As condições de utilização do serviço por aplicações de terceiros foram objeto de um pedido de esclarecimento à Cloudflare.
- A latência é estimada pela mediana de 20 pedidos HTTPS sem corpo, descontando o tempo de processamento informado pelo servidor. O jitter é a média das diferenças absolutas entre amostras consecutivas. O resultado não equivale a um ping ICMP e pode diferir do navegador.

## 2.1.4

- Adicionada a tradução inglesa das mensagens e da documentação. Uniformizadas as pastas portuguesas da documentação e das traduções para «pt», mantendo o português como idioma original. Mantidas as restantes funcionalidades.

## 2.1.3

- Adicionada a opção «Obter dados da rede» ao menu Ferramentas e a categoria com o mesmo nome em Definir comandos.
- Corrigida a inicialização do menu e acrescentado o registo de erros relacionados com o menu.
- Mantidos o atalho NVDA+Alt+N e o sinal sonoro.

## 2.1.2 — 2026-12-05

- Adicionado um som durante a recolha dos dados da rede.

## 2.1.1

- Versão estável para NVDA 2026.

## 2.1

- Compatibilidade com NVDA 2026.1.

## 2.0

- Consulta de dados IPv4 e IPv6 e teste de velocidade; botões para copiar e fechar a janela.

## 1.0

- Lançamento inicial.

Consulte as [Releases](https://github.com/franciscoarsfigueiredo/wifiInfo/releases).
