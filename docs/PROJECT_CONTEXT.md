# Contexto do FPIP

O trabalho individual da disciplina de Linguagens de Programação em Engenharia de Dados da UNIFOR avalia a construção de um pipeline Python. O proprietário quer que a mesma entrega componha seu portfólio no GitHub e demonstre os conteúdos das aulas. O desenho deve permitir reproduzir resultados, estender fontes, testar regras e rastrear cada saída até os dados de origem.

## Problema de negócio

Uma diferença nominal de preço entre meses ou municípios pode refletir inflação ou composição amostral. O FPIP compara observações de revenda por produto e unidade. O proprietário aprovou a correspondência município–UF ao IBGE, o alias documental de Santana do Livramento/RS e o ajuste pela série nacional SGS 433 até junho/2026. As duas ponderações aprovadas explicitam se cada observação ou cada município recebe peso igual.

## Escopo aprovado

O recorte abrange janeiro de 2025 a junho de 2026, com foco em Ceará e Nordeste dentro do Brasil. Cinco famílias lógicas cobrem histórico integrado, indicadores territoriais e por bandeira, relação etanol–gasolina e qualidade/cobertura. A descoberta, encerrada pelo proprietário em 05/12/2026, mediu a viabilidade das três fontes. As licenças específicas e a redistribuição de originais e derivados reais continuam NOT VERIFIED. [Catálogo de produtos](requirements/DATA_PRODUCTS_CATALOG.md) · [Baseline para revisão](requirements/F03_REQUIREMENTS_REPORT.md)

## Tecnologia e limites

O projeto é Python-first com custo de R$ 0. Python 3.13.2 é a preferência, condicionada à compatibilidade das dependências na F05. DVC, pre-commit e testes automatizados são obrigatórios. DuckDB, dbt, Airflow e Docker ficam fora do escopo inicial. O README é bilíngue e a documentação interna, em português. A entrega final demonstrará todos os conteúdos acadêmicos nas modalidades A, B ou C, com evidências de execução para requisitos funcionais e comportamentos verificáveis. A publicação depende de revisão de privacidade e autorização.

[Decisões](DECISIONS.md) · [Catálogo](discovery/SOURCE_CATALOG.md) · [Requisitos acadêmicos](ACADEMIC_REQUIREMENTS.md)
