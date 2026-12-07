# Arquitetura proposta do FPIP

Em 05/12/2026 o proprietário aprovou a F03. O desenho propõe um pacote Python local e uma execução sequencial. Um manifesto identifica os bytes de entrada e cada tarefa recebe o resultado tipado da anterior. O modo normal reproduz os cinco snapshots sem rede. [Componentes](COMPONENT_DESIGN.md) · [Contratos físicos](PHYSICAL_DATA_CONTRACTS.md)

~~~mermaid
flowchart LR
  CLI --> Config
  Config --> Pipeline
  Local --> ExtractTask
  Pipeline --> ExtractTask
  ExtractTask -->|ExtractedBatchSet| TransformTask
  TransformTask -->|TransformedProducts| LoadTask
  LoadTask -->|verificação dos cinco produtos| Manifesto
  Manifesto --> Atual[current.json]
  Acquire[acquire explícito] --> HTTP
  HTTP --> Nova[versão local verificada]
  Nova --> Local
~~~

## Fluxo e processamento

ExtractTask valida tamanho, SHA-256, CRC e schema. Lê os membros em fluxo e escreve registros de extração com snapshot, membro e ordinal. Para os dois JSONs conserva o objeto, sua posição e a revisão. TransformTask aceita somente esse conjunto fechado, com contagens e identificador da execução. Resolve referências em memória, normaliza fatos e calcula elegibilidades. Gera o histórico canônico temporário e relê esse histórico para produzir indicadores com as escalas que serão persistidas. LoadTask recebe o inventário de resultados transformados, confere vínculos e grava ou promove os cinco produtos. Nenhum indicador abre data/raw.

A referência contém 198,12 MiB de CSV descompactado, 1.236.143 registros e 1.227.029 com conteúdo. Carregar de uma vez os 16 campos como objetos Python em DataFrames criaria strings, índices, cópias de junção e buffers de conversão. Propõe-se ler por lotes (ponto inicial de ensaio: 50 mil linhas), persistir por semestre e soltar buffers após cada escrita. O lote controla memória de leitura; a partição governa a exatidão das regras.

1. Validar datas e separar linhas vazias, inválidas e fora da partição esperada. Reparticionar as válidas pelo semestre **da data de coleta**, mesmo quando outro arquivo as forneceu. Preservar a origem. Assim ocorrências da mesma chave completa sempre chegam à mesma partição, inclusive entre arquivos. Manter índice de igualdade literal das 16 células entre arquivos, inclusive para datas inválidas, por hash estável com confirmação da tupla em caso de coincidência.
2. Processar uma partição semestral por vez para unicidade, conflitos, IQR e pares posto–dia. Manter mapa de chaves e origens e histogramas das vendas válidas por produto e unidade. Calcular quartis tipo 7 sobre o multiconjunto integral do grupo. Em nova passagem pela partição aplicar limites e gravar sinais. Representante pelo menor (SHA-256, ordinal) somente entre equivalentes. Distinguir conflitos descritivos e de medida conforme RB-004.
3. Nos indicadores mensais usar apenas colunas necessárias do histórico canônico. Agrupar somas e contagens de observações e por município. Para a ponderação municipal dividir cada soma municipal pelo seu n antes de dar peso igual aos municípios. Para medianas, quartis e desvio usar todos os valores do grupo ou histogramas exatos com multiplicidades. Pares de combustíveis são reunidos por CNPJ e dia através de todos os lotes. Contagens de postos, municípios e dias usam união de identificadores, inclusive em relatórios de vários meses.
4. Processar e escrever um produto de cada vez. Evitar simultaneidade de DataFrame objeto, tabela Arrow e cópia completa de saída. Se o ensaio real ultrapassar o orçamento, reduzir o lote de I/O e, se o estado global for o gargalo, particionar as chaves por hash estável, reunir integralmente cada grupo e mesclar contagens/histogramas antes de calcular os quantis. Testar invariância ao lote e à ordem.

Medir em Windows x64, i7-13620H, aproximadamente 40 GB de RAM, registrando memória disponível, versão, cache e carga concorrente. Cronometrar da abertura dos snapshots locais à confirmação do manifesto. Medir pico residente do processo e eventuais filhos simultâneos, incluindo escrita. As metas são 900 s e 8 GiB. Os 13,80 s e 262,59 MiB da descoberta mediram outro programa.

## Stack e versões

Pin proposto para a F05: definir dependências diretas por grupo no pyproject e congelar versões exatas de diretas e transitivas por ambiente Windows/CI, registrando Python, plataforma, hashes das distribuições e resolução. Testar instalação limpa e ida e volta antes de adotar os pins. Bibliotecas externas, ações e ferramentas têm compatibilidade operacional **NOT VERIFIED**. As expectativas abaixo orientam os testes em CPython 3.13.2 convencional.

| Componente | Grupo e papel | Expectativa e risco a testar na F05 |
|---|---|---|
| Python 3.13.2, stdlib e decimal | Produção. CSV, ZIP, JSON, hashing, datas, CLI, dataclasses, logging, Decimal | Runtime já observado. Fixar patch, contexto 34 e arredondamento. Conferir diferença Windows/CI. |
| PyArrow | Produção. Schema explícito, lotes e Parquet | Selecionar wheel cp313 para cada SO. ABI, codecs, buffers e escalas são riscos de execução. |
| Requests | Produção. Somente aquisição explícita via HTTPS | Espera-se versão com metadados compatíveis. Fixar também urllib3, certifi e dependências de codificação. Testar TLS e timeout com stub local. |
| Pandas | Demonstração B de DataFrame e leitura JSON. Dispensável no núcleo inicial | Há suporte declarado a 3.13 desde 2.2.3. Testar par Pandas/NumPy, wheels e inferência de tipos. |
| python-dotenv | Demonstração B de carregamento .env. Produção lê ambiente e TOML | Espera-se implementação Python portátil. Testar precedência em arquivo fictício e impedir vazamento de chaves. |
| pytest e pytest-cov | Desenvolvimento. Suíte, parametrização e cobertura | Resolver pytest/pluggy, plugin e coverage em conjunto. Validar coleta, subprocessos e relatório. |
| Ruff e pre-commit | Desenvolvimento. Lint, formato e bloqueio de commit | Conferir binário Ruff, virtualenv e descoberta de Git no Windows. Fixar versões dos hooks. |
| Setuptools e build | Desenvolvimento/build. Backend e frontend PEP 517 | Conferir build isolado, dependências de build e instalação da wheel/sdist em ambiente limpo. |
| DVC | Desenvolvimento/reprodução local | Maior superfície transitiva, incluindo SCM, filesystem e cache. Testar em ambiente de ferramentas isolado se conflitar com produção. |
| GitHub Actions | Desenvolvimento/CI. Runner e actions externas ao runtime | Fixar ações por SHA e Python no runner. Conferir limites gratuitos e disponibilidade do interpretador. |
| Black, isort, Flake8, Pylint, Mypy e Bandit | Demonstrações B. Executar cada ferramenta em fixture apropriada | Fixar grupo didático separado. Validar parsing Python 3.13, astroid, plugins e extensões binárias quando aplicáveis. |
| Jupyter/ipykernel e Matplotlib | Demonstrações B de kernel, magias e plot | Isolar dependências IPython, NumPy e backend gráfico. Testar kernel 3.13 e renderização sem tela. |

As decisões de bibliotecas e particionamento são propostas de desenho. A F05 deve registrar a combinação efetivamente resolvida e a evidência de cada teste de compatibilidade. [Arrow decimal128](https://arrow.apache.org/docs/python/generated/pyarrow.decimal128.html) · [Pandas e Python 3.13](https://pandas.pydata.org/docs/whatsnew/v2.2.3.html)
