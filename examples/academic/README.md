# Demonstrações acadêmicas

As demonstrações usam fixtures sintéticas e a `.venv` já preparada com os grupos de desenvolvimento e acadêmico. Os módulos ficam fora do pacote `fpip` e não entram no cálculo de cobertura de produção.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m pytest examples/academic -q -s
& $p -m pytest examples/academic/test_decoradores.py -k timeout -q
```

| Módulo | O que verificar |
| --- | --- |
| `test_dados.py` | Funções, argumentos, escopos, arquivos temporários, dotenv, JSON tabular, gráfico, regex e qualidade por registro. |
| `test_objetos.py` | Encapsulamento, composição, Strategy, Factory, Observer, pagamentos fictícios e os cinco cenários de Delivery Pro. |
| `test_decoradores.py` | Cache, limpeza, composição, metadados, retry, janela de chamadas e prazo de espera. A tarefa bloqueada continua viva até a liberação explícita. |
| `test_ambiente.py` | Resolução de imports, metadados, magia na shell IPython e ciclo de instalação de pacote sintético em ambiente temporário offline. |
| `test_jupyter.py` | Célula sintética em ipykernel separado da própria venv, em `127.0.0.1`, com prontidão e desligamento verificados. |
| `test_ferramentas.py` | Diagnósticos de ferramentas, Git e hooks em repositório temporário sem commits. |

Use `-k nome_do_teste` para um cenário ou o nome do módulo para um grupo. A matriz registra os comandos, a evidência e as pendências por ID. Os casos de falha verificam a exceção ou o código de retorno esperado. [Matriz curricular](../../docs/TRACEABILITY_MATRIX.md)

Para repetir especificamente as verificações de kernel, clone sintético e invocação do hook, execute localmente com a permissão já existente para ZeroMQ e Git for Windows. No sandbox, essas três provas são puladas somente se aparecer o erro de permissão conhecido.

```powershell
& $p -m pytest examples/academic/test_jupyter.py examples/academic/test_ferramentas.py -k 'kernel_separado or clone_local_sem_commits or hook_pre_commit_invocado' -q -s
```
