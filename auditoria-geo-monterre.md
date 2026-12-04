# Auditoria GEO — monterre.com.br
**Checklist técnico de correções** · coleta em 04/12/2026 · escopo: visibilidade em respostas de IA generativa (ChatGPT, Perplexity, Gemini, Google AI Overviews/AI Mode) para 4 tipos de pergunta: marca, categoria em BH, imóvel/bairro e informativo.

Método: download do HTML bruto (o que os crawlers de IA leem, sem executar JS) de home, robots.txt, llms.txt, sitemaps, 12 páginas-chave e uma amostra de 25 dos 194 posts; teste de acesso com user-agents de GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, PerplexityBot, Googlebot e Bingbot; busca da marca na web.

---

## Diagnóstico em uma tabela

| Área | Status | Resumo |
|---|---|---|
| Acesso dos crawlers de IA | OK | robots.txt libera tudo; o servidor responde 200 com o mesmo texto para todos os bots testados. O HTML vem renderizado do servidor (WordPress + LiteSpeed), então o conteúdo é legível sem JS. |
| Consistência da entidade (marca) | **Crítico** | Quatro versões do ano de fundação em três páginas institucionais duplicadas. Uma IA já cita a página rascunho. |
| Metadados básicos | **Crítico** | O slogan do site é "construtora" e vaza como meta description e descrição da organização. A home não tem H1. |
| Páginas de empreendimento | Fraco | Bom ponto de partida (endereço e % de obra em texto), mas faltam fatos que respondem perguntas: entrega, unidades, preço/faixa, FAQ. |
| Portfólio (prova de experiência) | Fraco | 25 obras entregues, cada uma com cerca de 36 palavras e sem dados. |
| Blog (informativo) | Fraco | 195 posts, mas todos sem autor real, quase nenhuma fonte externa, metade anterior a 2020 e nunca atualizada. |
| Dados estruturados | Fraco | Blocos JSON-LD duplicados e conflitantes; Organization genérica; autor vazio nos artigos. |
| Higiene de indexação | Fraco | Cerca de 17 páginas "obrigado" indexáveis no sitemap; mistura de links com e sem www. |
| llms.txt | Quebrado (baixa prioridade) | Existe, mas páginas, posts e empreendimentos estão com link vazio. |
| Presença fora do site | Fraco | Só encontrei LinkedIn, agregadores de CNPJ e Reclame Aqui sem dados. Não achei cobertura de imprensa. |

---

## P0 — Corrigir primeiro (afeta perguntas de marca; esforço baixo)

### 1. Unificar o ano de fundação e a história da empresa
O que o site diz hoje:

| Página | Texto |
|---|---|
| `/` (home) | "Há 26 anos, construindo…" (implica 2000) |
| `/a-monterre-2/` (a que está no menu) | "Desde 1/9/2.000" e "26 anos de história" |
| `/quem-somos/` | "Nascemos em **1995**" |
| `/a-monterre_nova/` | "Nascemos em **2000**" (H1 literal: "A Monterre_nova") |
| Agregador de CNPJ (externo) | CNPJ 04.054.398/0001-08, abertura 19/09/2000 (**confirmar na Receita**) |

**Evidência de que isso já afeta IA:** na pesquisa que fiz, o resumo gerado por IA do buscador usou `/a-monterre_nova/` como fonte para dizer "fundada em 2000" e apontou que as fontes divergem.

**Ação:**
- [ ] Decidir uma única formulação factual. Se 1995 for a origem da Fernandes Pimentel, escrever isso explicitamente, por exemplo: *"Fundada em 1995 como Construtora Fernandes Pimentel; CNPJ atual desde 19/09/2000; passou a se chamar Monterre em 2017."*
- [ ] Trocar "Há 26 anos" por um ano fixo ("desde 2000"). Contagem relativa fica errada todo ano e gera mais divergência.
- [ ] Conferir "1/9/2000" contra a data do CNPJ (19/09/2000); pode ser erro de digitação.

**Por quê:** quando os documentos recuperados se contradizem, LLMs respondem de forma inconsistente (Xu et al., *Knowledge Conflicts for LLMs: A Survey*, EMNLP 2024). E tendem a adotar o que está no documento recuperado mesmo quando está errado: no ClashEval, os modelos aceitaram conteúdo recuperado incorreto em vez do próprio conhecimento correto em mais de 60% dos casos (Wu, Wu & Zou, NeurIPS 2024). Ou seja, o que estiver na página é o que a IA tende a repetir.

### 2. Consolidar as três páginas institucionais em uma
- [ ] Manter uma única página, idealmente com slug `/a-monterre/` (o `-2` sugere duplicata).
- [ ] Redirecionar com 301 `/quem-somos/`, `/a-monterre_nova/` e `/a-monterre-2/` para ela.
- [ ] Juntar o melhor de cada uma: números ("+600 apartamentos entregues", "+220 mil m²", "91% de satisfação"), PBQP-H, certificado "Empresa Prevencionista" do Sinduscon-MG/Seconci-MG (23/04/2018) e a mudança de nome de Fernandes Pimentel para Monterre (post de 08/05/2017).
- [ ] Incluir um H1 (`/a-monterre-2/` não tem nenhum).
- [ ] Mencionar a razão social, o CNPJ e o endereço na própria página.

### 3. Sustentar as afirmações com dados verificáveis
- [ ] **"Premiações":** a seção diz que a empresa foi "prestigiada com diversos prêmios", mas não lista nenhum. Listar cada prêmio com nome, entidade e ano, ou remover a seção.
- [ ] **"91% de satisfação":** informar a fonte (pesquisa própria? empresa terceirizada?), o ano e o tamanho da amostra.
- [ ] **"+600 apartamentos / +220 mil m²":** linkar para o portfólio (item 9), que deve listar as obras que somam esses números.

**Por quê:** no estudo GEO de Princeton (Aggarwal et al., KDD 2024), as táticas que mais aumentaram a visibilidade de uma fonte em respostas de IA foram adicionar estatísticas, citar fontes e incluir citações diretas, com ganho de até 40%. No teste real no Perplexity, os ganhos chegaram a 37%. "Keyword stuffing" teve desempenho pior que o original.

### 4. Corrigir o slogan "construtora" e as meta descriptions
O slogan do WordPress está como "construtora". Esse texto aparece como:
- meta description de `/`, `/fale-conosco/`, `/portfolio/`, `/empreendimentos/`, de todas as páginas de portfólio e da página 404;
- `description` do WebSite e da Organization no JSON-LD;
- linha de título do llms.txt ("Monterre: construtora").

**Ação:**
- [ ] Em *Configurações → Geral → Descrição* e *Yoast → Configurações → Básico do site*, escrever uma descrição real.
- [ ] Escrever meta descriptions próprias para cada página listada acima.

Sugestão para a home (ajuste depois de decidir o item 1):
> Construtora de apartamentos de alto luxo em Belo Horizonte desde 2000 (antiga Fernandes Pimentel). Mais de 600 apartamentos entregues na região Centro-Sul: Savassi, Luxemburgo, Gutierrez e outros bairros.

### 5. Adicionar um H1 à home
- [ ] A home não tem H1; o primeiro título é um H2 ("Há 26 anos…"). Criar um H1 único com entidade + categoria + cidade. Exemplo: **"Monterre Construtora: apartamentos de alto luxo em Belo Horizonte"**.

---

## P1 — Conteúdo que responde às perguntas-alvo (esforço médio)

### 6. Páginas de empreendimento (`/empreendimentos/lunna-savassi/`, `/oase/`, `/arbo/`)
Já estão bem encaminhadas: H1 claro, endereço em texto e status da obra em percentuais no HTML. Faltam os fatos que alguém pergunta a uma IA ("quando fica pronto o Oase?", "quantos apartamentos tem o Lunna Savassi?", "quanto custa?").

- [ ] Bloco **"Ficha técnica"** em texto (não em imagem), com:
  - endereço e bairro;
  - torres, pavimentos e total de unidades;
  - tipologias: m², quartos, suítes e vagas de cada planta;
  - **previsão de entrega (mês/ano)**;
  - arquitetura, paisagismo e interiores (nomes dos escritórios);
  - nº do registro de incorporação; se houver patrimônio de afetação, dizer isso.
- [ ] Faixa de preço ou "a partir de R$…", se a área comercial permitir. Sem isso, a IA não tem como responder perguntas de preço com a fonte oficial.
- [ ] **"Status da obra":** incluir a data da última atualização ("Atualizado em dd/mm/aaaa"). Hoje há percentuais sem data.
- [ ] **FAQ visível** com 5 a 8 perguntas reais do time de vendas (entrega, financiamento, personalização de planta, vagas, aceita permuta?).
- [ ] Oase: o link do mapa aponta para "Coração de Jesus", enquanto o texto diz "Luxemburgo". Alinhar com o local cadastrado no Google Maps.

### 7. Páginas de portfólio (25 obras entregues)
Exemplo: `/portfolio/edificio-funchal/` tem cerca de 36 palavras, só H1 + "Portfólio", e meta description "construtora".

- [ ] Para cada obra: bairro, rua, **ano de entrega**, nº de unidades, área construída, tipologia, um parágrafo de descrição e fotos com `alt` descritivo.
- [ ] Na página `/portfolio/`, adicionar uma tabela-resumo (obra × bairro × ano × unidades) cuja soma bata com "+600 apartamentos".

**Por quê:** é a prova verificável de experiência e escala, o que pesa para perguntas de categoria ("construtoras de alto padrão em BH"). Hoje o site afirma, mas não demonstra.

### 8. Blog (informativo + bairro)
Amostra de 25 dos 194 posts:
- **25 de 25** sem autor real: o schema traz `author.name` vazio ou "Administrador", e o link de autor `/author/` dá 404.
- **18 de 25** sem nenhum link externo.
- **0 de 25** com FAQ.
- **13 de 25** publicados antes de 2020 e nunca atualizados (`dateModified` igual a `datePublished`).
- Exemplo: "Bairros nobres de BH" tem 2.031 palavras, mas nenhum número de mercado e nenhuma fonte externa.

Ação, começando pelos posts com intenção local ou de compra (bairros de BH, patrimônio de afetação, financiamento, documentos, imóvel novo × usado, permuta):
- [ ] Abrir cada post com uma **resposta direta de 2 a 3 frases** à pergunta do título.
- [ ] Adicionar **dados com fonte e link**. Exemplos: FipeZap ou Secovi-MG para preço do m² por bairro; Lei 10.931/2004 para patrimônio de afetação; PBH/IBGE para dados de bairro.
- [ ] Criar **autores reais** (nome, cargo, formação, foto, bio) no WordPress e reatribuir os posts. Remover ou ocultar "Administrador".
- [ ] Exibir "Atualizado em" quando o post for revisado de fato.
- [ ] Posts fora do tema (vinho, feng shui, cor do ano): não priorizar. Não encontrei evidência de que atrapalhem, mas também não servem às perguntas-alvo.

**Por quê:**
- Citar fontes e incluir estatísticas são as táticas mais eficazes no estudo de Princeton. O efeito é maior para quem não está no topo: citar fontes aumentou em 115% a visibilidade de sites que estavam em 5º lugar no ranking (Aggarwal et al., 2024).
- Recência: em 17 milhões de citações, assistentes de IA citaram URLs em média 25,7% mais recentes que os resultados orgânicos do Google. Medido pela data de atualização, a diferença cai para 13%; o Google AI Overviews é exceção (Ahrefs, 2025; estudo de mercado, não revisado por pares). Em laboratório, LLMs usados para reordenar resultados mostram viés de recência (Fang et al., arXiv 2509.11353, 2025).

### 9. Página para a pergunta de categoria
- [ ] Atualizar o post `/construtora-de-alto-padrao/` (de 2020) ou criar uma página "Construtora de alto padrão em BH" com fatos da empresa: anos de atuação, obras por bairro, unidades entregues, certificações, diferenciais concretos (ex.: patrimônio de afetação, personalização de planta) e links para o portfólio.
- Expectativa realista: para "melhores construtoras de BH", motores de IA dão muito mais peso a fontes de terceiros do que ao site da própria marca (ver item 14). A página ajuda a IA a descrever a Monterre corretamente, mas sozinha não coloca a empresa na lista.

---

## P1 — Dados estruturados (consistência; efeito direto em IA não comprovado)

> **Ressalva honesta:** o melhor estudo disponível (Ahrefs, 2026: 1.885 páginas que adicionaram JSON-LD contra páginas de controle) **não encontrou aumento de citações** no ChatGPT nem no AI Mode. Também observou que, na leitura direta das páginas, os sistemas extraíram só o HTML visível. O Google diz que não há schema especial para AI Overviews e que o markup deve corresponder ao texto visível. Por isso: faça porque é barato, ajuda a busca clássica e elimina dados contraditórios, **não** como atalho para GEO. O que pesa é o texto visível (itens 1 a 8).

### 10. Remover JSON-LD duplicado
A home tem três blocos: o `@graph` do Yoast, mais um `Organization` (description "construtora") e um `WebSite` (SearchAction em formato antigo) com os mesmos `@id`. Nos posts, aparecem dois blocos `Article`. Os extras parecem vir do tema "construtora".
- [ ] Localizar e remover a saída `application/ld+json` do tema (provavelmente em `header.php`, `functions.php` ou num template part). Deixar só o Yoast.

### 11. Enriquecer a Organization (via filtro `wpseo_schema_organization` ou Yoast Local SEO)
Todos os dados abaixo precisam estar **visíveis** no site, por exemplo no rodapé e em `/fale-conosco/` (hoje o CNPJ não aparece em lugar nenhum).

```json
{
  "@type": ["Organization", "GeneralContractor"],
  "@id": "https://www.monterre.com.br/#organization",
  "name": "Monterre Construtora",
  "legalName": "Monterre Construtora Ltda",
  "alternateName": ["Monterre", "Construtora Fernandes Pimentel"],
  "url": "https://www.monterre.com.br/",
  "description": "Construtora de apartamentos de alto luxo em Belo Horizonte.",
  "foundingDate": "2000-09-19",
  "taxID": "04.054.398/0001-08",
  "telephone": "+55-31-4062-7074",
  "email": "atendimento@monterre.com.br",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Rua Santa Rita Durão, 20, 13º andar",
    "addressLocality": "Belo Horizonte",
    "addressRegion": "MG",
    "postalCode": "30140-110",
    "addressCountry": "BR"
  },
  "areaServed": { "@type": "City", "name": "Belo Horizonte" },
  "sameAs": ["(manter os 5 perfis sociais atuais)"]
}
```
`foundingDate` e `taxID` devem ser **confirmados** (item 1) antes de publicar.

### 12. Schema dos empreendimentos (exemplo: Oase)
Incluir apenas valores que aparecem na página.
```json
{
  "@context": "https://schema.org",
  "@type": "ApartmentComplex",
  "name": "Oase",
  "url": "https://www.monterre.com.br/empreendimentos/oase/",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Rua Guaicuí, 450",
    "addressLocality": "Belo Horizonte",
    "addressRegion": "MG",
    "addressCountry": "BR"
  },
  "containsPlace": {
    "@type": "Apartment",
    "numberOfBedrooms": 4,
    "floorSize": { "@type": "QuantitativeValue", "minValue": 160, "maxValue": 292, "unitCode": "MTK" }
  },
  "amenityFeature": [
    { "@type": "LocationFeatureSpecification", "name": "Quadra de tênis (saibro)", "value": true },
    { "@type": "LocationFeatureSpecification", "name": "Quadra de beach tennis", "value": true }
  ],
  "provider": { "@id": "https://www.monterre.com.br/#organization" }
}
```

### 13. Autor dos artigos
- [ ] Depois do item 8, conferir que `Article.author` traz nome e URL válidos. Hoje aparecem `"name": ""` e uma URL `/author/` que dá 404.

---

## P2 — Higiene técnica (esforço baixo)

- [ ] **Páginas "obrigado":** cerca de 17 páginas (`/obrigado-ligamos/`, `/montparnasse_entramos-contato_obrigado/`, `…-obrigado-2/` etc.) estão indexáveis e no sitemap, algumas com dois H1. Marcar como noindex no Yoast (*Avançado → Permitir que mecanismos de busca mostrem esta página? → Não*), o que também as tira do sitemap.
- [ ] **`/novo-lancamento-no-santa-efigenia/`:** confirmar se ainda vale. Se não, atualizar ou redirecionar com 301.
- [ ] **www × sem www:** o domínio sem www redireciona com 301 para www (correto), mas o menu (`https://monterre.com.br/empreendimentos/`) e o llms.txt usam a versão sem www. Uniformizar os links internos com um search-replace no banco.
- [ ] **`/fale-conosco/`** tem 56 palavras. Adicionar razão social, CNPJ, horário de atendimento, telefone administrativo ((31) 2515-7270, que já aparece nas páginas de empreendimento) e mapa.

### llms.txt — consertar ou desligar (no máximo 30 minutos)
- Situação: o arquivo existe (gerado pelo Yoast 28.8), mas **todas as páginas, posts, empreendimentos e o portfólio aparecem com link vazio `()`**. Só categorias e tags têm URL. Também usa o domínio sem www.
- Hipótese (não confirmei no painel): os indexables do Yoast estão incompletos. Rodar *Yoast → Ferramentas → Otimizar dados de SEO* e regenerar. Se continuar quebrado, desligar o recurso.
- **Não investir além disso:** um estudo da SE Ranking com cerca de 300 mil domínios não encontrou correlação entre ter llms.txt e ser citado por IA. Um estudo da Ahrefs com 137 mil sites mostra que o arquivo quase nunca é lido. O Google diz que ele não é necessário para AI Overviews e AI Mode.

---

## P1 estratégico — Fora do site (maior alavanca para "categoria em BH")

### 14. Mídia conquistada e consistência externa
**Evidência:** motores de busca com IA mostram um viés "sistemático e esmagador" a favor de mídia conquistada (fontes de terceiros com autoridade) em vez de conteúdo da própria marca ou de redes sociais. A distribuição do Google é mais equilibrada (Chen et al., Universidade de Toronto, arXiv 2509.08919, 2025). Um relatório da Muck Rack sobre mais de 1 milhão de links citados por IA aponta 82% vindos de mídia conquistada (relatório de mercado).

O que encontrei hoje: LinkedIn, agregadores de CNPJ (econodata, cnpj.biz, monitorcnpj) e um perfil no Reclame Aqui **não verificado e sem avaliações**. Não encontrei matérias de imprensa. Ressalva: o buscador que usei é baseado nos EUA e pode ter pouca cobertura de veículos mineiros. Vale confirmar no Google.

- [ ] Verificar o perfil no Reclame Aqui.
- [ ] Conferir o Perfil da Empresa no Google (não consegui verificar daqui): mesmo nome, endereço, telefone e ano de fundação do site.
- [ ] Pautas para imprensa local e setorial (Estado de Minas, O Tempo, Sinduscon-MG) sobre lançamentos, obras entregues e dados de mercado dos bairros onde a empresa atua.
- [ ] Anúncios nos portais (ZAP, VivaReal, Imovelweb) com ficha técnica idêntica à do site.
- [ ] Mesmo texto institucional (nome, ano, antiga Fernandes Pimentel, endereço) em LinkedIn, Instagram, YouTube e portais.

---

## Medição (fazer antes de mexer, para ter linha de base)

- [ ] Montar 20 a 30 prompts cobrindo os 4 tipos. Exemplos:
  - Marca: "Quem é a Monterre Construtora?", "A Monterre é confiável?", "Desde quando a Monterre existe?"
  - Categoria: "Melhores construtoras de alto padrão em BH"
  - Imóvel/bairro: "Apartamento de 4 quartos de luxo na Savassi", "Quando fica pronto o Oase?"
  - Informativo: "O que é patrimônio de afetação?", "Quais os bairros nobres de BH?"
- [ ] Rodar todo mês no ChatGPT (com busca), Perplexity, Gemini e Google AI Overviews/AI Mode. Registrar: a Monterre aparece? O site é citado? **A informação está correta?** (o ano de fundação é o teste mais rápido).
- [ ] No GA4, criar um segmento de referência para chatgpt.com, perplexity.ai, gemini.google.com e copilot.microsoft.com.
- [ ] Nos logs do servidor (LiteSpeed/hospedagem), acompanhar as visitas de GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot e ClaudeBot.

---

## Pendências que dependem de vocês
1. Qual é o ano de fundação "oficial": 1995 (Fernandes Pimentel) ou 2000 (CNPJ atual)?
2. A área comercial permite publicar faixa de preço?
3. Quem pode assinar os posts (arquiteta, engenheiro, gestor de produto)?
4. Existe algum prêmio real para listar? Se não, remover a seção "Premiações".
5. Acesso ao Search Console e ao GA4, para cruzar com dados reais de tráfego.

---

## Referências
- Aggarwal, P. et al. *GEO: Generative Engine Optimization*. KDD 2024. https://arxiv.org/abs/2311.09735
- Chen, M. et al. *Generative Engine Optimization: How to Dominate AI Search*. arXiv 2509.08919, 2025. https://arxiv.org/abs/2509.08919
- Xu, R. et al. *Knowledge Conflicts for LLMs: A Survey*. EMNLP 2024. https://aclanthology.org/2024.emnlp-main.486/
- Wu, K., Wu, E. & Zou, J. *ClashEval*. NeurIPS 2024 (Datasets & Benchmarks). https://arxiv.org/abs/2404.10198
- Fang et al. *Do Large Language Models Favor Recent Content?* arXiv 2509.11353, 2025. https://arxiv.org/abs/2509.11353
- Google Search Central. *AI features and your website*. https://developers.google.com/search/docs/appearance/ai-features
- Google Search Central Blog. *Top ways to ensure your content performs well in Google's AI experiences* (mai/2025). https://developers.google.com/search/blog/2025/05/succeeding-in-ai-search
- Ahrefs. *AI assistants prefer to cite fresher content* (17 mi de citações). https://ahrefs.com/blog/do-ai-assistants-prefer-to-cite-fresh-content/
- Ahrefs. *Schema and AI citations* (estudo com grupo de controle). https://ahrefs.com/blog/schema-ai-citations/
- SE Ranking. *Does llms.txt impact AI visibility?* (~300 mil domínios). https://seranking.com/blog/llms-txt/
- Ahrefs. *97% of llms.txt files never get read* (137 mil sites). https://www.ahrefs.com/blog/llmstxt-study/
- Muck Rack. *Generative Pulse 2025*. https://media.muckrack.com/static/reports/2025/MuckRack-GenerativePulse2025-1.pdf

Nível de evidência: Aggarwal, Chen, Xu, ClashEval e Fang são acadêmicos; Ahrefs, SE Ranking e Muck Rack são estudos de empresas do setor, sem revisão por pares; o Google é documentação oficial. Os números do artigo de Princeton foram conferidos em duas buscas independentes, mas não li o PDF diretamente (o arXiv estava bloqueado na rede deste ambiente).
