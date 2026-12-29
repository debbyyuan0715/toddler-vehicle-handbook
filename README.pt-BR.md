# Manual de Escolhas Lin Benwan — site estático v1

Idiomas: [English](README.md) · [繁體中文](README.zh-Hant.md) · [Bahasa Indonesia](README.id.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md)

Gerador estático que usa só a biblioteca padrão do Python 3. Sem dependências, sem chamadas de rede. Este README sozinho não publica o site.

```
toddler-vehicle-handbook/
├── site.json                 ajustes compartilhados: idiomas, base_path, livros ilustrados, URLs de afiliado
├── locales/<lang>.json       nome do site, categorias, textos da interface, notas da página do livro
├── build.py                  gerador (build / --prod / new / next / check)
├── assets/                   style.css, calc.js e imagens + PDF compartilhados em picture-books/<slug>/
├── content/
│   ├── PLAN.md               plano de 30 páginas; coluna de status todo/done
│   └── <lang>/<category>/<slug>.md
├── README*.md                este guia em cinco idiomas
├── deploy-templates/         fluxo do GitHub Pages (modelo ainda inativo)
└── public/                   saída da build (ignorada pelo git, pode ser gerada de novo)
```

Idiomas: `zh-Hant` (padrão, URLs originais), `en`, `id`, `ja`, `pt-BR`.

URL depois que o Pages estiver ligado: `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`
Outros idiomas: `/en/`, `/id/`, `/ja/`, `/pt-BR/`.

As figuras do livro e o PDF de amostra ficam uma vez só em `assets/picture-books/`. O gerador escreve uma página de notas para cada idioma e aponta todas para esses arquivos compartilhados.

## Acrescentar uma página nova (os cinco idiomas)

1. `python3 build.py next` -> imprime a próxima linha `todo` de `content/PLAN.md`.
2. `python3 build.py new --category <cat> --slug <slug> --title "<título>"` -> cria um rascunho em cada pasta de idioma.
3. Pesquise primeiro fontes oficiais (BSMI, TCC/ttrd.org.tw, Ministério da Saúde e Bem-Estar, Administração de Promoção da Saúde, CPSC) e depois fontes secundárias confiáveis.
   - Cada número precisa aparecer numa fonte listada. Se duas fontes discordarem, mostre as duas e diga isso.
   - Se algo não puder ser conferido, escreva “ainda não verificado” — não preencha a lacuna.
   - Não invente volume de busca, preço ou avaliação.
   - Escreva primeiro em chinês tradicional (conclusão primeiro, detalhes depois) e então traduza os mesmos fatos para os outros quatro idiomas. O tom é caloroso, simples e curto.
4. Preencha o front matter de cada arquivo de idioma: `description`, `updated`, `affiliate` e `sources` como `- título | url | data-de-leitura`. `slug` e `category` ficam iguais em todos os idiomas.
5. Edite `PLAN.md`: marque a linha como `done`.
6. `python3 build.py check` (falha se faltar fonte, tradução, campo certo, ou se ainda houver `TODO`), depois `python3 build.py` e abra `public/index.html`.
7. Publique só depois que a hospedagem for aprovada: commit + push para `main`; o fluxo do Pages faz a build com `--prod`. Esta mudança multilíngue não publica sozinha.

Subconjunto de Markdown: `##`/`###`, parágrafos, listas `- `, tabelas `|`, caixas `> `, `**negrito**`, `[texto](https://url)`, `[texto](/caminho/do/site/)`, e `{{calc:idr-twd}}` (não usado neste site).

## Caixas de afiliado

`site.json -> affiliates` tem `shopee` com `url` vazio. Os rótulos ficam em cada arquivo de locale.
- Build de desenvolvimento: os vazios aparecem como caixa vermelha tracejada **[AFFILIATE PLACEHOLDER]**.
- Build `--prod`: os vazios somem; os preenchidos usam `rel="sponsored"` e uma linha de aviso.
- Nada foi inscrito. Os links de rastreio só entram depois que o dono se inscrever.

## Hospedagem

Recomendado: GitHub Pages. Não coloque este site no plano gratuito da Netlify (ele divide um teto de crédito com outro projeto).
1. Crie ou mantenha o repositório público chamado `toddler-vehicle-handbook`.
2. Envie esta pasta (`public/` é ignorada pelo git; o CI faz a build).
3. `.github/workflows/pages.yml` roda `python3 build.py check && python3 build.py --prod`.
4. Repo Settings -> Pages -> Source = GitHub Actions.
5. Servido em `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`.
