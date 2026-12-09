# ADR-001: Container Orchestration

## Status

Accepted

## Context

A plataforma precisa executar aplicações de maneira isolada, reproduzível e automatizada.

## Decision

Utilizar Docker como base da infraestrutura.

Na primeira etapa, os serviços de infraestrutura serão executados via Docker Compose.

Na segunda etapa, será introduzido K3d para executar Kubernetes sobre Docker.

## Rationale

- Baixo consumo de recursos.
- Facilidade de reprodução.
- Integração com ambientes locais.
- Compatibilidade com ferramentas cloud-native.
- Facilidade de evolução para Kubernetes.

## Consequences

### Positive

- Ambiente local simplificado.
- Menor custo operacional.
- Possibilidade de simular uma plataforma corporativa.

### Negative

- Algumas diferenças em relação a um cluster gerenciado.
- Limitações de recursos e disponibilidade.
- Necessidade de configurar armazenamento e rede local.