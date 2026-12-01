# Inipo — agente de busca de aluguel em Como / Lipomo

Busca diária de apartamentos para alugar em Lipomo, Como (quartieri selecionados),
Brunate e Blevio, filtra pelos critérios da família e gera um relatório.

## Como rodar

```bash
pip install -r requirements.txt
python -m inipo.run
```

Saídas:
- `data/listings.json` — base com todos os anúncios vistos (primeira/última vez visto, removidos).
- `reports/AAAA-MM-DD.md` — relatório do dia (dentro dos critérios + "só informação").
- `data/geocache.json` — cache da geocodificação (OpenStreetMap).

## Fontes

| Fonte | Status | Observação |
|---|---|---|
| Caasa.it (agregador) | ✅ usado | robots.txt permite robôs com intervalo de 2s; agrega Immobiliare, Idealista, Casa.it, Trovacasa, sites de agências etc. |
| Immobiliare.it, Idealista, Casa.it, Subito, Wikicasa, Bakeca | ❌ bloqueiam acesso automatizado (DataDome/Akamai/Cloudflare) | cobertos indiretamente via Caasa; alternativa: alertas por e-mail lidos no Gmail |
| Nestoria, Trovit, Mitula, Gohome, Trovacasa | ❌ bloqueiam (401/429/gate) | — |

## Critérios (`inipo/criteria.py`)

- **Zonas**: Lipomo (sonho) > Lora (boa) > Como Centro/Città Murata, Borghi, Sant'Agostino,
  Sagnino, Civiglio, Camnago Volta, Brunate, Blevio. Fora: Monte Olimpino, Camerlata,
  Ponte Chiasso, Rebbio, Albate, Breccia, Prestino, Garzola, Muggiò, Tavernola, Cernobbio,
  comuni vizinhos de Lipomo.
- **Preço**: aluguel + condomínio + aquecimento ≤ €1.400 (≤ €1.600 somando a garagem paga à parte); se despesas não informadas, aluguel ≤ €1.100.
- **Quartos**: mínimo 2 camere (trilocale ou maior). Banheiros: mín. 1.
- **Andar**: sem elevador, no máximo 2º andar.
- **Prioridade**: localização > mobiliado > preço > quartos > banheiros.
