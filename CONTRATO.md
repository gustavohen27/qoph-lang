# IR 0.1

A IR 0.1 contém seis operações: três instruções de valor, uma declaração, um salto e um retorno: `const`, `add`, `sub`, `mul`, `let`, `if_gt`, `ret`.

| Instrução | Formato | Efeito |
|---|---|---|
| `const` | `{"op":"const","value":2}` | produz um inteiro |
| `add` | `{"op":"add","args":["a","b"]}` | a + b |
| `sub` | `{"op":"sub","args":["a","b"]}` | a - b |
| `mul` | `{"op":"mul","args":["a","b"]}` | a * b |
| `let` | `{"op":"let","name":"x","value":...}` | cria ou atualiza `x` com o resultado de `const`, `add`, `sub` ou `mul` |
| `if_gt` | `{"op":"if_gt","args":["a","b"],"target":4}` | se a > b, salta para `ops[4]`; senão, segue |
| `ret` | `{"op":"ret","name":"x"}` | devolve o valor de `x` |

## Regras que o esquema não cobre
- O último item de `ops` é `ret`. Pode haver outros antes.
- `target` é um índice de `ops`, começando em 0.
- Toda instrução precisa ser alcançável.
- Uma variável precisa ter sido criada em todos os caminhos até o uso.
- Só existem inteiros de 64 bits. Overflow é erro.
- `1.0`, `1e3` e chaves JSON repetidas são rejeitados.
- Arquivo de no máximo 1 MiB.

## Resposta do validador
Para no primeiro erro.
```json
{"ok": true}
{"ok": false, "stage": "validate", "code": "E002", "path": "ops[1].value.args[0]", "msg": "variável não definida", "hint": "declare 'x' com 'let' antes de usar"}
```

| Código | Erro |
|---|---|
| E001 | chave ausente ou desconhecida |
| E002 | variável não definida |
| E003 | op desconhecida ou fora de lugar |
| E004 | tipo, nome ou quantidade errada |
| E005 | versão não suportada |
| E007 | último item não é `ret` |
| E008 | JSON inválido, chave repetida ou arquivo grande demais |
| E009 | destino de salto não existe |
| E010 | instrução inalcançável |

Overflow só aparece na execução.

## Execução (`vm.py`)
```json
{"ok": true, "result": 5, "steps": 4}
{"ok": false, "stage": "runtime", "code": "R001", "path": "ops[10]", "msg": "limite de passos excedido", "hint": "envie um programa menor"}
```
`steps` é o número de instruções de `ops` executadas.

| Código | Erro | Limite padrão |
|---|---|---|
| R001 | limite de passos | 1.000 |
| R002 | limite de tempo de execução | 100 ms |
| R003 | overflow | 64 bits |

Os limites são definidos por quem executa. Não há operação de disco, rede ou importação.
