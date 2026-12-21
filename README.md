# wifiInfo — informações da rede para NVDA

Extra para NVDA, em Windows, desenvolvido por Francisco Figueiredo (farfpt@gmail.com) e Nuno Costa (nrfcosta21@gmail.com). Criado em 21/01/2026.

## Funcionalidades

- Consulta do nome da rede Wi-Fi e da palavra-passe guardada, quando disponível.
- Consulta dos endereços IPv4 local, do gateway e público.
- Teste de velocidade da ligação através da Cloudflare, sem executável externo.

## Instalação e utilização

Instale através da Loja de Extras do NVDA ou descarregue o ficheiro `.nvda-addon` através do [descarregamento direto da versão mais recente](https://github.com/franciscoarsfigueiredo/wifiInfo/releases/latest/download/wifiInfo.nvda-addon). Abra o ficheiro com o NVDA e siga as instruções de instalação.

Prima NVDA+Alt+N ou escolha «Obter dados da rede» no menu Ferramentas do NVDA. O gesto pode ser alterado em Definir comandos, na categoria Obter dados da rede.

Versão experimental 2.1.5 (a validar): NVDA 2019.3 ou posterior; última versão testada: 2026.3, conforme o manifesto publicado.

## Privacidade

A consulta do IP público utiliza um serviço externo (ipv4.icanhazip.com). O teste comunica com a Cloudflare e, se necessário, consulta o IP público na RIPEstat para identificar o operador. Pode consumir até 83 MB em cada sentido. Não partilhe palavras-passe nem informações de rede sensíveis em relatórios de erros.

## Código e licenças

O código Python disponível encontra-se em [wifiInfo.py](globalPlugins/wifiInfo.py). Consulte [LICENSE](LICENSE) para a licença do projeto e [THIRD_PARTY.md](THIRD_PARTY.md) para informações sobre dependências externas.

## Histórico e suporte

Consulte as [versões publicadas](https://github.com/franciscoarsfigueiredo/wifiInfo/releases) e o [histórico](CHANGELOG.md). Para comunicar problemas ou sugerir melhorias, utilize [Issues](https://github.com/franciscoarsfigueiredo/wifiInfo/issues).
