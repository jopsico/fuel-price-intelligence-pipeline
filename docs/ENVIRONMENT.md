# Verificação do ambiente local

Inspeção em 03/12/2026, na sessão PowerShell disponível ao agente. As quantidades em GiB usam 2³⁰ bytes. Memória disponível e espaço livre são instantâneos.

| Item | Observação | Evidência |
|---|---|---|
| Workspace | Raiz local `fuel-price-intelligence-pipeline/` | Get-Location e enumeração recursiva com -Force. |
| Sistema | Windows 11 Home, x64, 26H2, build 26300.9974 | A consulta local os.version() do Node retornou Windows 11 Home. Environment.OSVersion indica NT 10.0.26300.0. Registro CurrentVersion confirma Client/Core, build e revisão. O campo legado ProductName informa Windows 10 Home. |
| Arquitetura | x64 / AMD64 | Environment.Is64BitOperatingSystem=True e PROCESSOR_ARCHITECTURE. |
| CPU | 13th Gen Intel(R) Core(TM) i7-13620H | ProcessorNameString na chave CentralProcessor/0. |
| RAM física visível | 42.639.155.200 bytes (39.71 GiB) | Microsoft.VisualBasic.Devices.ComputerInfo.TotalPhysicalMemory. Compatível com a referência nominal de 40 GB. |
| RAM disponível | 23.449.903.104 bytes (21.84 GiB) | ComputerInfo.AvailablePhysicalMemory. |
| Armazenamento C: | 211.177.197.568 bytes livres (196.67 GiB) de 511.044.481.024 bytes | IO.DriveInfo sobre a unidade do workspace. |
| Shell | Windows PowerShell 5.1.26100.9818 | PSVersionTable e Get-Command powershell. pwsh não localizado na sessão. |
| Python instalado | Verificado em 04/12/2026 | O launcher e três executáveis foram consultados por caminho absoluto com acesso autorizado. Versões na tabela de reconciliação abaixo. |
| Interpretador ativo na sessão padrão | NOT VERIFIED | python, python3 e py não resolveram. VIRTUAL_ENV ausente. O launcher identificou 3.15 como padrão ao ser executado por caminho absoluto. |
| Ambiente virtual no workspace | Nenhum encontrado | Inventário recursivo inicial, inclusive ocultos, contém apenas o material acadêmico. |
| pip | Verificado nos três runtimes | Get-Command pip sem retorno na sessão padrão. Os três comandos por caminho absoluto com -I -B -m pip --version retornaram 0. |
| Git | 2.45.1.windows.1 disponível. Workspace fora de repositório | git --version e git rev-parse --show-toplevel. Executável C:\Program Files\Git\cmd\git.exe. |
| DVC | Indisponível no PATH; versão NOT VERIFIED | Get-Command dvc -All sem resultado. |
| Ruff | Indisponível no PATH; versão NOT VERIFIED | Get-Command ruff -All sem resultado. |
| pytest | Indisponível no PATH; versão NOT VERIFIED | Get-Command pytest -All sem resultado. |
| pre-commit | Indisponível no PATH; versão NOT VERIFIED | Get-Command pre-commit -All sem resultado. |

As consultas CIM para Win32_OperatingSystem e Win32_Processor retornaram acesso negado (0x80041003). Registro e APIs locais de leitura forneceram os valores acima. Metadados, caminhos e saídas gravados nos notebooks descrevem a máquina da aula. O parser utilizado nesta sessão foi ConvertFrom-Json, disponível no PowerShell.

## Reconciliação do Python em 04/12/2026

Na sessão PowerShell padrão do agente, `Get-Command python, python3, py, pip -All`, `where.exe python` e `where.exe py` não localizaram os comandos. A leitura de PATH retornou 27 entradas no processo, 1 no usuário e 14 na máquina. O processo incluía as pastas do launcher, de `%LOCALAPPDATA%\Python\bin` e de WindowsApps. O PATH do usuário retornou WindowsApps e o da máquina não continha entrada com nome de Python. A sondagem do registro não retornou chaves PythonCore. A inspeção de executáveis no perfil encontrou restrições de acesso na sessão padrão.

A consulta autorizada a `%LOCALAPPDATA%\Programs\Python\Launcher\py.exe -0p` retornou três runtimes e marcou 3.15 como padrão. Cada executável listado foi chamado por caminho absoluto com `-I -B -c` para ler a versão e `sys.executable`, e com `-I -B -m pip --version` para verificar o pip. Todos os comandos retornaram código 0. Os identificadores de caminho abaixo preservam a evidência sem expor o nome da conta.

| Python | pip | sys.executable com raiz anonimizada |
|---|---|---|
| 3.15.2 | 26.2.2 | `%LOCALAPPDATA%\Python\pythoncore-3.15-64\python.exe` |
| 3.14.0 | 26.2.2 | `%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe` |
| 3.13.2 | 24.3.1 | `%LOCALAPPDATA%\Programs\Python\Python313\python.exe` |

O workspace não tem `.vscode/settings.json`, `.vscode/launch.json` nem arquivo `.code-workspace` na raiz. O VS Code está no PATH e `VSCODE_PID` estava definido. O terminal integrado pode ter outro ambiente, configuração global ou ativação de interpretador. O interpretador selecionado nele e o ambiente de CareerLens permanecem NOT VERIFIED. A versão a adotar no projeto fica para a fase de configuração autorizada.

## Execução da F02.1 em 04/12/2026

DEC018 define Python 3.13.2 como preferência e deixa a verificação de compatibilidade com dependências para a F05. As sondagens usaram o executável absoluto identificado acima, com `-I -B`, bibliotecas padrão, TLS verificado e permissão de rede para os serviços públicos oficiais. A disponibilidade das APIs foi observada nesse contexto de execução. Na F05, verificar o interpretador selecionado no terminal integrado e as regras de exclusão com Git nativo.

## Ambiente local validado na F05 em 06/12/2026

Python 3.13.2 e pip 24.3.1 foram verificados em `.venv/Scripts/python.exe`. Instalação dos três grupos, importações, pip check, Ruff, pytest, hooks, Parquet e instalação limpa do wheel passaram. As exclusões foram verificadas pelo Git 2.45.1.windows.1. O DVC 3.67.1 recuperou uma fixture em diretório isolado a partir do remoto local privado `fpip-local`. A URL fica em `.dvc/config.local`. A seleção de interpretador na interface do VS Code e as execuções remotas da CI seguem NOT VERIFIED. [Comandos, versões e evidências](architecture/F05_REPOSITORY_BOOTSTRAP_REPORT.md)

Em 07/12/2026, o Windows reproduziu o build, a instalação do wheel em venv separada e os 198 testes a partir de clone privado limpo. O DVC 3.67.1 restaurou cinco snapshots em outro clone com cache independente e reproduziu os cinco produtos offline. A resolução de dependências no Linux e a execução do workflow no GitHub continuam NOT VERIFIED. [Verificação F06.7](implementation/F06_7_REPRODUCIBILITY_ENGINEERING_REPORT.md)
