# Frontend textual (Qoph 0.2)

O módulo `parser.py` converte código textual em IR 0.1 e chama o mesmo `validate_ir` usado pela entrada JSON. A AST textual não é executada diretamente.

## Sintaxe

```qoph
let a = 6
let b = 7
if a > b goto choose_a
let result = b
return result
choose_a:
let result = a
return result
```

- `let nome = inteiro`: declara/atribui um literal i64.
- `let nome = a + b`, `a - b`, `a * b`: operação binária.
- `if a > b goto label`: salto condicional para uma label.
- `label:`: define o destino de um salto; labels não viram instruções IR.
- `return nome`: termina e devolve uma variável.
- Linhas vazias e comentários iniciados por `#` são ignorados.

## API

```python
from parser import parse_text

ir, error = parse_text(source)
```

Em sucesso, retorna `(ir, None)`. Em falha, retorna `(None, error)`. Erros sintáticos usam estágio `parse`, códigos `P001`–`P005` (P004: label duplicado; P005: label ausente) e posição de linha/coluna quando aplicável. Erros semânticos preservam os códigos e caminhos do validador IR.

## Equivalência e limites

O parser resolve labels para índices de instrução IR, sem alterar o contrato de execução. A IR/JSON e o texto passam pelo mesmo validador, interpretador e compilador de bytecode. A gramática é deliberadamente pequena: sem expressões aninhadas, parênteses, funções ou efeitos externos.
