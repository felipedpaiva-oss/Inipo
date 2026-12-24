# Rotina diária (executada pela tarefa agendada às 6:45, horário de Brasília, depois dos alertas dos portais das ~6:30)

Siga os passos em ordem. Se um passo falhar, continue os seguintes e relate a falha na notificação.

## 1. Preparar
```bash
cd /home/user/Inipo   # ou o diretório do repositório
git fetch origin claude/property-search-agent-como-q40kg2 && git checkout claude/property-search-agent-como-q40kg2 && git pull --no-edit origin claude/property-search-agent-como-q40kg2
pip install -q -r requirements.txt
```

## 2. Coletar e avaliar
```bash
python -m inipo.run     # ~10 min; gera data/listings.json e reports/AAAA-MM-DD.md
```
Se o Caasa responder 403/429 ou o número de anúncios ativos cair mais de 50% em relação ao dia
anterior, NÃO marque anúncios como removidos na planilha (passo 4) e avise na notificação.

Desde 11/12/2026 o Caasa deixou de trazer os anúncios do Idealista. O run.py não marca como
removidos os anúncios de uma fonte que sumiu inteira (campo `fonte_ausente_desde`); avise o usuário
se isso acontecer com outra fonte.

## 3. Alertas dos portais no Gmail
Buscar `from:(immobiliare.it OR idealista.com OR idealista.it OR casa.it OR subito.it OR wikicasa.it) newer_than:1d -subject:("Messaggio inviato" OR "Richiesta")`.
Ler cada alerta, extrair os anúncios e aplicar os critérios de `inipo/criteria.py` (zona, preço,
quartos, andar). Anúncios que passarem e não estiverem no relatório entram na seção
"Alertas por e-mail" do relatório do dia e na planilha (passo 4), com Link = URL do portal.

## 4. Planilha "Casa em Como – acompanhamento"
ID: `1zscM4iaUmf8oN0a_QjYkl5TELJBu1LjlQThAqJt9ro4`, aba `Imóveis`, colunas A:Y:
A ID · B Status · C Prioridade · D Zona · E Endereço · F Aluguel · G Condomínio · H Aquecimento · I Garagem · J Garagem (€) · K Total (fórmula) · L m² · M Quartos · N Banheiros · O Mobiliado · P Andar · Q Agência · R Telefone · S Link · T A verificar · U Visto pela 1ª vez · V Ainda anunciado · W Contactado em · X Visita · Y Notas · Z Foto.
O Total soma F+G+H+J. Quando um anúncio ou e-mail informar condomínio, aquecimento ou preço da garagem, preencha G, H, J.
1. `get_values` em `'Imóveis'!A2:A` → gravar um ID por linha em `ids.txt` (linhas vazias como linha vazia).
2. `python -m inipo.sheet_rows ids.txt > changes.json`
3. NÃO use `append_values` (ele insere linhas e desloca fórmulas). Use `update_values` em
   `'Imóveis'!A{n}`, onde n = (número de linhas lidas em A2:A) + 2, com `changes.append`
   (a coluna K vai null: é a ARRAYFORMULA do cabeçalho).
4. Para cada linha em `set_inactive`, escrever `Não` na coluna V; em `set_active`, `Sim`.
5. Nunca altere as colunas B (Status), D (Zona), W, X, Y de linhas existentes, exceto no passo 5. O usuário edita a planilha à mão; respeite.

## 5. Detectar contatos enviados
Buscar no Gmail `in:sent newer_than:2d` e `from:noreply@immobiliare.it subject:("Messaggio inviato" OR "Richiesta") newer_than:2d`
(e equivalentes dos outros portais). Se um e-mail enviado ou confirmação corresponder a um imóvel
da planilha (link, endereço ou agência), mudar Status para `Contactado` e preencher W com a data. Respostas de agências (visita oferecida, imóvel alugado, valores de despesas) vão em X/Y; imóvel alugado vira `Descartado` com V = `Não`. Imóvel com proposta de outra pessoa ("opzionato", "under offer", "in trattativa") NÃO muda de status: só anotar em Y. Ele só sai (Descartado) quando o anúncio sair do ar ou a agência confirmar que a proposta foi aceita.

## 6. Rascunhos de e-mail
Modelo aprovado pelo usuário: Google Doc `1etMSDqsN6ou4Wz9Fh1WmgQ0POqgkzLhBVXoE3AP8M24`
("Casa em Como – modelo de mensagem para agências"), lido com Drive `read_file_content`.
Os dados pessoais ficam só nesse Doc: nunca copiar para o repositório.

Para cada linha da planilha com Status `Interessa` (o usuário marca à mão; decidido em 01/12).
Imóveis novos entram como `Novo` e NÃO recebem rascunho automático:
1. Procurar o e-mail da agência (site da agência via busca na web; o anúncio raramente traz).
2. Criar rascunho no Gmail (`create_draft`) seguindo o modelo: preencher {indirizzo} e {link},
   incluir as perguntas "(SE FALTAR)" só quando o anúncio não trouxer a informação. Destinatário
   em branco se o e-mail não for encontrado (e dizer isso na notificação).
3. Nunca enviar. Mudar Status para `Rascunho criado` e anotar em Y o link do rascunho.

## 7. Salvar
```bash
git add data reports && git commit -m "Busca diária AAAA-MM-DD" && git push origin claude/property-search-agent-como-q40kg2
```

## 8. Página e fotos
Para cada linha com Status de acompanhamento (Interessa, Rascunho criado, Contactado, Visita marcada,
Visitado, Proposta) e coluna Z vazia: pegar o campo `photo` do anúncio em data/listings.json (pelo ID,
ver inipo/sheet_rows.short_id), baixar a imagem (cdn.caasa.it) para o scratchpad, enviar com
Artifact publish `asset: true` para https://claude.ai/artifact/LaW2Kpc5BTKLn4rmhACHPj e escrever o
`/_blob/<id>` retornado na coluna Z. ATENÇÃO: o usuário reordena as linhas; sempre localizar a linha
pelo ID (coluna A) lido imediatamente antes de escrever, nunca reaproveitar números de linha antigos.
A página https://claude.ai/artifact/LaW2Kpc5BTKLn4rmhACHPj lê a planilha ao vivo; não precisa republicar.

## 9. Notificar
- Enviar PushNotification (até 200 caracteres): "Casa Como: N novos (melhor: zona €preço m²). M rascunhos." ou "Casa Como: nada novo hoje."
- Responder na conversa com a lista dos NOVOS dentro dos critérios (zona, total/aluguel, m², quartos,
  banheiros, mobiliado, andar, link) e as falhas, se houver. Link da planilha no fim.

## Encerrada em 24/12/2026

A família alugou o imóvel da Via Carlo Porta 5. A rotina agendada foi desativada e não roda mais.
