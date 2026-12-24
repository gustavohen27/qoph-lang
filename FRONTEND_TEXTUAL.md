# Frontend textual (Qoph 0.2 — etapa inicial)

O módulo `parser.py` implementa um frontend textual mínimo. Ele não executa a AST: converte cada instrução para IR 0.1 e chama o mesmo `validate_ir` usado pela entrada JSON.

## Sintaxe suportada

```qoph
let a = 6
let b = 7
let c = a * b
return c
```

Aritmética binária aceita `+`, `-` e `*`. Literais são inteiros decimais i64. Linhas vazias e comentários de linha iniciados por `#` são ignorados.

## API

```python
from parser import parse_text

ir, error = parse_text(source)
```

Em sucesso, retorna `(ir, None)`. Em falha, retorna `(None, error)`. Erros sintáticos usam estágio `parse`, códigos `P001`–`P003` e posição de linha/coluna. Erros semânticos preservam os códigos e caminhos do validador IR.

## Limites desta etapa

O frontend inicial cobre declarações, operações escalares e retorno. Saltos condicionais `if_gt` ainda não têm sintaxe textual. A IR/JSON continua sendo a interface completa para todos os recursos existentes. A expansão da gramática deve manter a convergência para a mesma IR canônica.
