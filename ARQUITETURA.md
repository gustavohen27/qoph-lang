# Arquitetura da linguagem — direção 0.1

## Decisão

Arquitetura híbrida: a IR é a representação canônica; uma sintaxe textual legível e a IR/JSON são duas interfaces equivalentes para a LLM. Ambas devem produzir exatamente o mesmo programa canônico antes da validação e execução.

Prioridade competitiva: eficiência para LLMs, medida por taxa de sucesso na primeira tentativa, tokens até sucesso e custo/tempo total.

## Camadas

1. **Interfaces**: JSON/IR para geração estruturada; sintaxe textual para edição e leitura humana.
2. **Normalização**: ambas convergem para a mesma IR. Não haverá semânticas diferentes por frontend.
3. **Validação estática**: versão, forma, tipos, nomes, fluxo de controle, limites e capacidades.
4. **Bytecode**: compilação da IR validada para instruções compactas e slots.
5. **Runtime**: VM de referência e VM bytecode devem produzir resultados e diagnósticos equivalentes.
6. **Diagnóstico**: erros estruturados estáveis, com código, caminho, mensagem e dica acionável.

## Princípios para LLMs

- Uma única forma canônica por operação.
- Nomes curtos e regras sintáticas sem ambiguidades.
- Sem coerções implícitas.
- Erros determinísticos e localizados.
- Limites explícitos de tamanho, passos e tempo.
- Compatibilidade semântica entre interpretador e bytecode.
- Efeitos externos inexistentes até serem introduzidos por capacidades explícitas.

## Tipos iniciais

A primeira versão mantém apenas `i64` (inteiro com sinal de 64 bits). `const`, `add`, `sub` e `mul` recebem/produzem `i64`. Overflow é erro de runtime (`R003`). Não introduzir booleanos, strings, listas ou coerções nesta etapa.

## Operações IR atuais

- `const`: literal `i64`.
- `add`, `sub`, `mul`: operação binária entre duas variáveis já definidas.
- `let`: associa o resultado a um nome.
- `if_gt`: salto condicional por comparação de `i64`.
- `ret`: termina e devolve uma variável.

## Sintaxe textual candidata (não implementada ainda)

```text
let a = 6
let b = 7
let c = a * b
return c
```

A sintaxe acima é apenas uma proposta de frontend. Ela deve ser reduzida à IR equivalente abaixo, sem executar diretamente a AST textual:

```json
{
  "ir_version": "0.1",
  "ops": [
    {"op":"let","name":"a","value":{"op":"const","value":6}},
    {"op":"let","name":"b","value":{"op":"const","value":7}},
    {"op":"let","name":"c","value":{"op":"mul","args":["a","b"]}},
    {"op":"ret","name":"c"}
  ]
}
```

## Próximas etapas

1. Fechar semântica de tipos e operações escalares.
2. Criar parser textual pequeno que gere IR canônica; adicionar testes de equivalência textual/JSON.
3. Adicionar entrada explícita de dados (`input`) sem acesso implícito ao ambiente.
4. Introduzir listas com limites de tamanho e semântica definida.
5. Adicionar funções após definir escopo, chamadas, retorno e limites de recursão.
6. Adicionar capacidades quando surgir a primeira operação externa.
7. Adicionar `expect` e shrinking determinístico.

## Critério de aceitação para cada recurso

- Contrato e schema atualizados.
- Validador rejeita formas inválidas antes da execução.
- Interpretador e bytecode concordam em sucesso e erro.
- Testes positivos, negativos e de limites.
- Benchmark mede custo total e não apenas velocidade isolada.
