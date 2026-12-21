# Dependências externas

- psutil (opcional): https://github.com/giampaolo/psutil — BSD de três cláusulas.
- Requests (opcional): https://github.com/psf/requests — Apache 2.0.
- Cloudflare Speed Test: https://speed.cloudflare.com/about e https://github.com/cloudflare/speedtest. O motor JavaScript publicado tem licença MIT (https://github.com/cloudflare/speedtest/blob/main/LICENSE); a licença do código não concede por si só direitos sobre a infraestrutura alojada. Implementação independente em Python, baseada na metodologia pública; não inclui código ou executáveis da Cloudflare. Utiliza os endpoints HTTPS de teste documentados pelo projeto. A consulta de metadados é opcional. A autorização e os termos do serviço para distribuição pública devem ser confirmados. O IP público é recebido pelo servidor externo; não são enviados SSID, palavra-passe ou resultados para partilha.
- RIPEstat: https://stat.ripe.net/docs/data-api/ripestat-data-api — API pública disponibilizada para aplicações de fins não comerciais (https://stat.ripe.net/docs/getting-started/what-is-ripestat); consulta opcional do ASN e titular do IP público, se não houver informação do operador na Cloudflare.
- Consulta do IP externo: https://ipv4.icanhazip.com.
- API Native Wi-Fi do Windows.

Não são incluídos executáveis Speedtest CLI da Ookla ou LibreSpeed. Apenas teste privado, sem publicação.
