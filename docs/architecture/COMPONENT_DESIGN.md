# Componentes, execução e falhas

Árvore proposta. Os arquivos e diretórios são alvos da implementação futura.

~~~text
src/fpip/
  __init__.py   __main__.py   cli.py   config.py
  core.py       pipeline.py   events.py   errors.py
  extract/      transport.py  readers.py  task.py
  transform/    normalize.py  geography.py  inflation.py  indicators.py  task.py
  quality/      eligibility.py  reconcile.py
  load/         schemas.py  publish.py  task.py
tests/          unit/ integration/ e2e/ quality/ regression/ reproduction/
examples/academic/     demonstrações agrupadas por tema
scripts/discovery/     experimentos históricos
data/raw/              versões originais autorizadas
data/interim/          extração e resultados privados por tentativa
data/processed/        versões completas e ponteiro local
reports/               eventos de execução e evidência revisada
docs/                  especificações e desenhos
references/academic/   materiais locais do professor
.github/workflows/     CI sintética futura
~~~

Cada subpacote regular terá __init__.py leve. A API importável expõe run(config) e tipos de configuração/resultado por nomes explícitos em __all__. Internos importam do módulo proprietário, evitando ciclos e inicialização de logger, rede ou I/O durante importação. __main__.py delega sob guarda __main__ para cli.main. O entry point instalado fpip usa a mesma função. Mantêm-se config.py e funções locais de conversão sem um pacote genérico de utilitários.

~~~mermaid
classDiagram
  Task <|-- ExtractTask
  Task <|-- TransformTask
  Task <|-- LoadTask
  Pipeline o-- Task
  ExtractTask --> LocalSnapshot
  AcquireCommand --> HttpTransport
  Pipeline --> RunContext
  TransformTask --> TransformedProducts
  LoadTask --> RunManifest
~~~

| Fronteira | Interface e responsabilidade |
|---|---|
| cli / config | main(argv) devolve código de saída. Config imutável valida caminho, manifesto, período e nível. Factory make_transport(mode) escolhe LocalSnapshot ou HttpTransport, injetados pelo construtor. |
| core / pipeline | Task[In,Out] é ABC mínima com execute(context,input) → Out. Pipeline chama explicitamente as três tarefas tipadas. RunContext guarda UUID da tentativa, relógio, configuração, versões e logger. Os resultados guardam caminhos relativos, hashes, schema, contagens e ID, evitando transportar todos os dados. |
| extract.transport / readers | Estratégia de transporte local verifica o arquivo selecionado. HTTP baixa para temporário, verifica resposta, origem, tamanho/hash e cria nova revisão imutável. Parsers independentes iteram ZIP/CSV ou JSON. Seleção do parser pelo contrato da fonte. Validação estrutural precede emissão de CD-004. Testar dois transportes com mesmo contrato e dois parsers com entradas fixas, modo desconhecido falha antes do I/O. |
| normalize / eligibility | Funções puras preservam originais e calculam CNPJ/CEP textual com zeros, sintaxe, DV, data, produto/unidade e venda. Domínio novo recebe diagnóstico. Rótulos de GNV convergem para BRL/m³. Registrar disposição primária e todos os motivos, distinguir vazia, cópia exata, repetição normalizada, conflito de preço e divergência descritiva. As oito elegibilidades seguem RB-002. |
| geography | Ler dimensão pelo ramo principal e pelo alternativo, verificar concordância e registrar origem do vínculo. Falta do principal em 5101837 permite ramo imediato. Indexar município+UF, auditar colisões a cada normalização. Alias DEC028 somente para SANTANA DO LIVRAMENTO/RS → Sant'Ana do Livramento/4317103. Registrar fonte, consulta, data cadastral e vigência não verificada. |
| inflation | Índice único por competência. Para t até junho/2026 avaliar cadeia de meses (t,T], admitir taxa negativa, calcular produto decimal, fator da base 1. Taxa ausente ou ambígua bloqueia usos afetados e gera diagnóstico. |
| transform.task / indicators | Junções à esquerda N:1. Confrontar contagem e identidade das origens antes/depois. Referências ambíguas geram uma saída com estado e possíveis candidatos. Calcular produtos pelos campos canônicos persistidos. |
| reconcile / events | Reconciliar entradas, destinos exclusivos, elegibilidades, suporte e falhas. Gerar métricas por recorte e eventos por tarefa. Sucesso com diagnósticos exige cinco produtos íntegros. |
| load.schemas / publish | Validar schemas Arrow e representações CSV/JSON, contagens, ordenação e hashes. Publicar localmente pelo protocolo de versão abaixo. |

## Entrada e aquisição

Na raiz ou em instalação normal, **python -m fpip** e **fpip run** executam o ETL com manifesto local. Exemplos propostos: `fpip run --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-level INFO` e `fpip run --input tests/fixtures --manifest tests/fixtures/manifest.json --output tmp/results`. Fixtures têm perfil de teste explícito para o limiar acadêmico. A execução de entrega comprova 10.000 registros extraídos reais. Validação faz parte de run.

**fpip acquire** é a operação explícita de nova aquisição. Aceita --source, --mode local/http e destino versionado. O modo local importa ZIP manual da ANP ou corpo original IBGE/BCB. HTTP usa URL oficial com TLS, limites de conexão/leitura e escrita em temporário. HTTP 403 encerra a tentativa e documenta a alternativa ANP. Hash idêntico permite reuso verificado. Bytes diferentes geram nova revisão e novo manifesto. A reprodução seleciona a revisão por manifesto e nunca aciona acquire. Precedência: argumentos presentes, variáveis FPIP_*, arquivo TOML indicado, padrões relativos à raiz configurada. Validar chaves desconhecidas, modo, destinos fora dos originais e entradas ausentes. Segredos vêm do ambiente e são omitidos dos eventos.

## Decoradores e exceções

Todos os wrappers encaminham *args/**kwargs, preservam assinatura observável, nome e __wrapped__ com functools.wraps e devolvem o resultado original. A transformação em maiúsculas possui retorno textual transformado por definição. A ordem proposta nas tarefas coloca o evento de duração por fora da tradução de erro. Registrar um único encerramento por tentativa.

| Comportamento das aulas | Destino e parâmetros | Resultado, limite e teste |
|---|---|---|
| Logging (@registrar, @log) | Produção, nome da tarefa e logger injetado | Campos permitidos, retorno intacto. Conferir sucesso e falha sem valores sensíveis. |
| Tratamento (@tratamento_excecao, @tratar_excecoes) | Produção, tipos de exceção e etapa | Traduzir apenas falha conhecida com causa preservada. Testar exceção alheia propagada e nenhuma falsa conclusão. |
| Temporizador (@medir_tempo, @temporizador) | Produção, relógio monotônico injetado | Registrar duração no fechamento. Relógio controlado em sucesso e exceção. |
| Cache | B, função pura e chave de argumentos | Acerto, falta, limpeza, mudança de argumentos e independência de versão. Testar composição com temporizador e acesso à limpeza. |
| Retry | B, máximo de tentativas, intervalo e exceções transitórias | Sucesso posterior ou última falha propagada. Testar limite e zero repetição para 403, schema e integridade. Aquisição inicial pode terminar na primeira falha. |
| Timeout | B, tempo máximo de espera | Testar retorno rápido e prazo excedido com evento de sincronização. Thread subjacente pode continuar. No HTTP usar timeouts do cliente. |
| Rate limiter | B, limite por janela e relógio | Conferir fronteira, liberação e ausência de chamada excedente. |
| Maiúsculas | B, texto sintético | Testar vazio, acentos, metadados e exportação do símbolo. |

ConfigError, AcquisitionError, IntegrityError, SchemaError, ParseError, IntegrationError e PersistenceError derivam de FPIPError. ParseError fatal quando se perde a fronteira do registro. Linha individual delimitável inválida e ValidationIssue geram diagnóstico com origem. Pipeline encerra em erro com causa e ID de etapa. Interrupção assinala tentativa incompleta, libera recursos e preserva o último resultado. Eventos JSONL locais incluem timestamp com fuso, nível, run_id, tarefa, sequência, estado, duração e contagens. DEBUG registra parâmetros seguros, INFO transições, WARNING diagnósticos recuperáveis e ERROR falhas fatais.

## Confirmação da versão

Escrever em staging privado no mesmo volume da saída. Fechar arquivos, reabrir e validar cinco famílias e manifesto com hashes/contagens. Mover o diretório fechado para nome exclusivo versions/<run_id>. Para promover, adquirir trava de escritor, verificar se a versão-base da tentativa ainda é a corrente e substituir com os.replace um único current.json temporário fechado no mesmo diretório. Consumidores leem esse ponteiro uma vez por consulta. A troca indivisível pretendida é a do ponteiro local. Falha anterior deixa a versão anterior visível e possível versão órfã identificável. Concorrente que perdeu a comparação não sobrescreve o vencedor. Registrar erro e liberar trava no finally. Trava abandonada exige verificar ausência do processo proprietário antes de recuperação. Validar comportamento no filesystem Windows da F05/F06, incluindo arquivo aberto e falha de rename. Manifesto autenticará as métricas anteriores à promoção. O evento final de sucesso é registrado após a troca, evitando dependência circular entre hash do manifesto e seu próprio evento.
