# LifeCore-AI — SaaS Gerenciado por Agentes Autônomos

> Um SaaS construído de forma incremental por uma equipe de agentes de IA organizados em hierarquia, sob comando humano.

---

## 🧠 Visão Geral

O **LifeCore-AI** adota um modelo de desenvolvimento orientado a agentes autônomos, onde cada área do projeto é gerenciada por uma cadeia de responsabilidade bem definida:

```
VOCÊ (Gerente)
│
├── Subgerente de Planejamento  [fan-out paralelo]
│     ├── Agente PMBOK
│     ├── Agente Planner
│     ├── Agente Automação Jira
│     └── Agente Git Projects
│
├── Subgerente Backend
│     ├── Agente API
│     ├── Agente Banco de Dados
│     ├── Agente Arquitetura
│     └── Agente Microsserviços
│
├── Subgerente Frontend
│     ├── Agente Arquitetura
│     ├── Agente Design
│     └── Agente UX
│
├── Subgerente de Testes
│     ├── Agente Tester
│     ├── Agente Arq. de Testes
│     └── Agente Automação
│
├── Subgerente DevOps           [fan-out paralelo]
│     ├── Agente Docker
│     ├── Agente Kubernetes
│     ├── Agente CI/CD
│     └── Agente Produção
│
└── Subgerente Git              [pipeline sequencial — portão final]
      Branch → Commit PT-BR → Push → PR → Merge → main
```

---

## 🔄 Dois Padrões de Fluxo

### Padrão 1 — Fan-out / Fan-in (Subgerentes de Decisão)
> Usado por: Planejamento, Backend, Frontend, Testes, DevOps

```
Gerente
  │ (emite ordem/tarefa)
  ▼
Subgerente (recebe a tarefa)
  │
  │ Dispara SIMULTANEAMENTE — não espera A para perguntar B
  ├══▶ Agente Especialista A ══╗
  ├══▶ Agente Especialista B ══╣ (paralelo)
  └══▶ Agente Especialista C ══╝
              │
              │ Fan-in: todos retornam juntos
              ▼
        Consolidação & Aprovação
        (único ponto de decisão sequencial)
        Conflitos resolvidos aqui — ex: API sugere síncrono,
        Microsserviços sugere fila → decisão documentada
              │
              ▼
        Gerente aprova
              │
              ▼
        Subgerente Git processa
```

### Padrão 2 — Pipeline Sequencial (Subgerente Git)
> Portão final único antes do `main` — processa um PR de cada vez (FIFO)

```
Subgerente de Área (com aprovação do Gerente)
  │
  ▼
Subgerente Git:
  1. Cria branch  →  2. Commit PT-BR  →  3. Push
       →  4. Abre PR  →  5. Gerente aprova  →  6. Merge → main
       →  7. Deleta branch  →  8. Notifica

Mesmo que Backend, Frontend e Testes terminem em paralelo,
cada um passa pelo funil Git UM DE CADA VEZ — sem conflitos.
```

---

## 📊 Tabela de Subgerentes

| Subgerente | Padrão | Especialistas |
|------------|--------|---------------|
| Planejamento | Fan-out paralelo | PMBOK, Planner, Automação Jira, Git Projects |
| Backend | Fan-out paralelo | API, Banco de dados, Arquitetura, Microsserviços |
| Frontend | Fan-out paralelo | Arquitetura, Design, UX |
| Testes | Fan-out paralelo | Tester, Arq. de testes, Automação |
| DevOps | Fan-out paralelo | Docker, Kubernetes, CI/CD, Produção |
| **Git** | **Pipeline sequencial** | Branch → Commit PT-BR → Push → Merge → main |

> Os primeiros 5 são subgerentes de **decisão técnica** (fan-out = múltiplas opiniões sem ordem).
> O Git é subgerente de **conformidade de processo** (sequencial = a ordem das etapas importa).

---

## 📁 Estrutura do Repositório

```
LifeCore-AI/
├── README.md                        # Este arquivo
├── .agents/                         # Configurações YAML dos agentes
│   ├── manager/                     # Agente gerente
│   ├── submanagers/                 # 6 subgerentes (5 fan-out + 1 sequencial)
│   └── specialists/                 # 15 agentes especialistas
│       ├── backend/
│       ├── frontend/
│       ├── testes/
│       ├── devops/
│       └── planejamento/
├── docs/                            # Documentação do projeto
│   ├── architecture/                # Diagramas e decisões arquiteturais
│   ├── flows/                       # Fluxos detalhados por subgerente (6 arquivos)
│   └── planning/                    # Planos de iteração por fase
├── workflows/                       # Workflows de orquestração
├── backend/                         # Código do backend
└── frontend/                        # Código do frontend
```

---

## 🚀 Princípios de Desenvolvimento

1. **Planejamento antes da execução** — O Subgerente de Planejamento define o escopo antes de qualquer código ser escrito
2. **Consulta paralela (fan-out/fan-in)** — Subgerentes disparam consultas simultâneas aos especialistas
3. **Consolidação obrigatória** — Nenhuma execução ocorre sem consolidação e aprovação
4. **Commits incrementais** — Cada entrega resulta em um commit atômico e rastreável
5. **Você aprova** — O gerente humano valida antes de merges relevantes

---

## 📋 Status do Projeto

| Fase | Descrição | Status |
|------|-----------|--------|
| 0 | Estrutura de agentes e fluxos | ✅ Concluído |
| 1 | Planejamento do SaaS (escopo, MVP) | 🔄 Em andamento |
| 2 | Arquitetura Backend | ⏳ Aguardando |
| 3 | Arquitetura Frontend | ⏳ Aguardando |
| 4 | Implementação Backend | ⏳ Aguardando |
| 5 | Implementação Frontend | ⏳ Aguardando |
| 6 | Testes & QA | ⏳ Aguardando |
| 7 | DevOps & Deploy | ⏳ Aguardando |

---

## ⚙️ Configuração dos Agentes

Os agentes são configurados via arquivos `.yml` em `.agents/`. Cada arquivo define:
- **Papel** (role) e responsabilidades
- **Contexto** que o agente recebe
- **Ferramentas** disponíveis
- **Protocolo de comunicação** com outros agentes
- **Critérios de aprovação** para consolidação

Ver pasta [`.agents/`](.agents/) para os arquivos de configuração.

---

*Gerenciado por: você | Desenvolvido por: agentes autônomos*
# LiveCore-AI
# LiveCore-AI
