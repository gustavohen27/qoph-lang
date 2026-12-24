# Arquitetura da linguagem — direção 0.2

## Objetivo competitivo

O Qoph existe para ser uma linguagem de programação especialmente eficiente para LLMs e superar as demais linguagens feitas para LLMs. Essa superioridade será demonstrada por benchmarks reproduzíveis, não presumida. Métricas centrais: sucesso na primeira tentativa, tokens até sucesso, taxa e custo de autocorreção, custo/tempo total e confiabilidade.

## Decisão

Arquitetura híbrida: a IR é a representação canônica; uma sintaxe textual legível e a IR/JSON são duas interfaces equivalentes para a LLM. Ambas devem produzir exatamente o mesmo programa canônico antes da validação e execução.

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
- Medir custo total e taxa de sucesso, não apenas quantidade de tokens ou velocidade isolada.

## Tipos iniciais

A primeira versão mantém apenas `i64` (inteiro com sinal de 64 bits). `const`, `add`, `sub` e `mul` recebem/produzem `i64`. Overflow é erro de runtime (`R003`). Não introduzir booleanos, strings, listas ou coerções nesta etapa.

## Operações IR atuais

- `const`: literal `i64`.
- `add`, `sub`, `mul`: operação binária entre duas variáveis já definidas.
- `let`: associa o resultado a um nome.
- `if_gt`: salto condicional por comparação de `i64`.
- `ret`: termina e devolve uma variável.

## Frontend textual (implementação inicial)

O módulo `parser.py` converte código textual em IR 0.1 e chama o mesmo `validate_ir` usado pela entrada JSON. A AST textual não é executada diretamente.

Sintaxe inicial:

```qoph
let a = 6
let b = 7
let c = a * b
return c
```

Aceita declarações com literais i64, operações binárias `+`, `-` e `*`, retorno, linhas vazias e comentários iniciados por `#`. Erros sintáticos incluem linha e coluna. Erros semânticos preservam os códigos do validador.

**Limitação explícita:** a sintaxe textual inicial ainda não cobre `if_gt`; a IR/JSON continua sendo a interface completa para todos os recursos existentes. A gramática será ampliada sem criar semântica paralela.

## Próximas etapas

1. Completar o frontend textual com saltos/labels e equivalência de todos os recursos IR.
2. Executar testes integrados em CI para equivalência textual/JSON e VM/bytecode.
3. Adicionar entrada explícita de dados (`input`) sem acesso implícito ao ambiente.
4. Introduzir listas com limites de tamanho e semântica definida.
5. Adicionar funções após definir escopo, chamadas, retorno e limites de recursão.
6. Adicionar capacidades quando surgir a primeira operação externa.
7. Adicionar `expect` e shrinking determinístico.
8. Criar benchmark público comparando linguagens e formatos com tarefas idênticas.

## Critério de aceitação para cada recurso

- Contrato e schema atualizados quando aplicável.
- Validador rejeita formas inválidas antes da execução.
- Interpretador e bytecode concordam em sucesso e erro.
- Testes positivos, negativos e de limites.
- Benchmark mede custo total, sucesso na primeira tentativa e tokens até sucesso.
