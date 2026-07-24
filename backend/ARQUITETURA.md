# Arquitetura Backend - LifeCore-AI

## Visão Geral

O backend do LifeCore-AI é um **microserviço** construído com **FastAPI**, seguindo os princípios de:
- **Clean Architecture** (Arquitetura Limpa)
- **Domain-Driven Design (DDD)**
- **Hexagonal Architecture** (Ports & Adapters)
- **SOLID Principles**

## Estrutura de Pastas

```
backend/
├── app/                          # Código da aplicação
│   ├── __init__.py               # Inicialização do app
│   ├── main.py                   # Entry point (FastAPI app)
│   ├── config.py                 # Configurações centralizadas
│   ├── dependencies.py           # Injeção de dependências
│   │
│   ├── api/                      # Camada de API (Hexagonal - Adapters)
│   │   └── v1/                   # Versão 1 da API
│   │       ├── __init__.py
│   │       ├── endpoints/        # Endpoints (opcional, pode ser tudo em routers)
│   │       │   └── __init__.py
│   │       └── routers/          # Routers FastAPI
│   │           ├── __init__.py
│   │           ├── users.py      # Rotas de usuários
│   │           └── auth.py       # Rotas de autenticação
│   │
│   ├── core/                     # Core da aplicação
│   │   ├── __init__.py
│   │   ├── security.py           # Autenticação e JWT
│   │   ├── middleware.py         # Middlewares
│   │   └── exceptions.py         # Tratamento de erros
│   │
│   ├── domains/                  # Camada de Domínio (DDD)
│   │   ├── __init__.py
│   │   └── users/                # Domínio de usuários
│   │       ├── __init__.py
│   │       ├── models.py         # Modelos SQLAlchemy
│   │       ├── schemas.py        # Schemas Pydantic
│   │       ├── services.py       # Serviços de domínio
│   │       └── repositories.py   # Repositórios
│   │
│   └── infrastructure/           # Infraestrutura (Hexagonal - Adapters)
│       ├── __init__.py
│       ├── database/             # Banco de dados
│       │   ├── __init__.py
│       │   ├── base.py           # Base de modelos e repositórios
│       │   └── session.py        # Sessão SQLAlchemy async
│       ├── message_queue/        # Fila de mensagens (RabbitMQ/Kafka)
│       ├── cache/                # Cache (Redis)
│       └── vector_db/            # Vector Database (pgvector/Qdrant)
│
├── workers/                     # Workers assíncronos
│   └── celery_tasks.py          # Tarefas Celery
│
├── tests/                       # Testes
│   ├── __init__.py
│   ├── unit/                    # Testes unitários
│   ├── integration/             # Testes de integração
│   └── e2e/                     # Testes E2E
│
├── scripts/                     # Scripts utilitários
│   └── seed_db.py               # Seed do banco de dados
│
├── docs/                        # Documentação
│   └── openapi.md               # Documentação OpenAPI
│
├── .env.example                 # Variáveis de ambiente (exemplo)
├── .dockerignore                # Ignore para Docker
├── Dockerfile                  # Dockerfile
├── requirements.txt             # Dependências Python
├── pyproject.toml              # Configuração Poetry
├── poetry.lock                 # Lock file Poetry
└── README.md                    # README do backend
```

## Camadas da Arquitetura

### 1. API Layer (Adapters - Hexagonal)
**Responsabilidade:** Receber requisições HTTP e delegar para os serviços de domínio

- **Routers**: Definem as rotas e controladores FastAPI
- **Endpoints**: Funções que tratam as requisições
- **Request/Response Models**: Schemas de entrada e saída (Pydantic)

**Exemplo:**
```python
# api/v1/routers/users.py
@router.post("/", response_model=UserRead)
async def create_user(user_data: UserCreate, user_service: UserServiceDep):
    return await user_service.create(user_data)
```

### 2. Application Layer (Core)
**Responsabilidade:** Lógica de aplicação e coordenação

- **Security**: Autenticação, autorização, JWT
- **Middleware**: Processamento de requisições/respostas
- **Exceptions**: Tratamento global de erros
- **Dependencies**: Injeção de dependências

### 3. Domain Layer (DDD)
**Responsabilidade:** Lógica de negócio e regras de domínio

- **Models**: Entidades do domínio (SQLAlchemy)
- **Schemas**: Modelos de dados (Pydantic)
- **Services**: Lógica de negócio
- **Repositories**: Acesso a dados (interface)

**Exemplo:**
```python
# domains/users/services.py
class UserService:
    async def create(self, user_data: UserCreate) -> UserRead:
        existing_user = await self.repository.get_by_email(user_data.email)
        if existing_user:
            raise ConflictException("Email already exists")
        user = User.from_create_schema(user_data)
        return await self.repository.create(user)
```

### 4. Infrastructure Layer (Adapters - Hexagonal)
**Responsabilidade:** Implementação de preocupações externas

- **Database**: PostgreSQL + SQLAlchemy async
- **Message Queue**: RabbitMQ/Kafka
- **Cache**: Redis
- **Vector DB**: pgvector/Qdrant

**Exemplo:**
```python
# infrastructure/database/session.py
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
```

## Padrões de Arquitetura

### Clean Architecture
```
┌─────────────────────────────────────────┐
│              Entities                   │  ← Domain Layer
├─────────────────────────────────────────┤
│           Use Cases / Services           │  ← Domain Layer
├─────────────────────────────────────────┤
│         Interface Adapters               │  ← Application Layer
├─────────────────────────────────────────┤
│           Frameworks & Drivers           │  ← Infrastructure Layer
└─────────────────────────────────────────┘
```

### Domain-Driven Design (DDD)
- **Bounded Contexts**: `domains/users/`, `domains/agents/`, etc.
- **Entities**: Objetos com identidade (User, Agent, etc.)
- **Value Objects**: Objetos sem identidade (Email, Address, etc.)
- **Aggregates**: Coleção de entidades com raiz
- **Repositories**: Interface para persistência
- **Domain Services**: Lógica que não pertence a uma entidade

### Hexagonal Architecture (Ports & Adapters)
```
┌─────────────────────────────────────────────────────┐
│                    Application Core                    │
│  ┌─────────────┐    ┌─────────────┐    ┌───────────┐ │
│  │   Domain     │    │  Services    │    │   Ports   │ │
│  │   Models    │    │   Logic      │    │ Interfaces│ │
│  └─────────────┘    └─────────────┘    └───────────┘ │
└─────────────────────────────────────────────────────┘
         ▲                  ▲                  ▲
         │                  │                  │
┌────────┴────────┐ ┌─────┴─────┐ ┌────────┴────────┐
│   REST API      │ │   gRPC     │ │  Message Queue   │
│   (FastAPI)      │ │   (gRPC)    │ │  (RabbitMQ)      │
└─────────────────┘ └─────────────┘ └─────────────────┘
         ▲                  ▲                  ▲
         │                  │                  │
┌────────┴──────────────────┴──────────────────┴────────┐
│                Infrastructure Layer                     │
│  PostgreSQL │ Redis │ RabbitMQ │ OpenTelemetry │ ...    │
└───────────────────────────────────────────────────────┘
```

## Tecnologias

### Linguagem & Framework
- **Python 3.12+**
- **FastAPI** - Framework web assíncrono
- **Pydantic v2** - Validação de dados e schemas
- **SQLAlchemy 2.0** - ORM assíncrono
- **Alembic** - Migrações de banco de dados

### Banco de Dados
- **PostgreSQL** - Banco de dados relacional
- **pgvector** - Extensão para busca vetorial
- **SQLAlchemy** - ORM
- **AsyncPG** - Driver assíncrono para PostgreSQL

### Autenticação & Segurança
- **JWT** - Tokens de autenticação
- **OAuth2** - Fluxo de autenticação
- **Passlib** - Hashing de senhas (bcrypt)
- **PyJWT** - Manipulação de tokens JWT

### Mensageria
- **RabbitMQ** - Fila de mensagens (padrão)
- **Kafka** - Alternativa para alta escalabilidade

### Cache
- **Redis** - Cache e armazenamento de sessões

### Vector Database
- **pgvector** - Extensão PostgreSQL para busca vetorial
- **Qdrant** - Alternativa dedicated para busca vetorial

### Observabilidade
- **OpenTelemetry** - Instrumentação padrão
- **Prometheus** - Métricas
- **Jaeger** - Tracing
- **Grafana** - Visualização

### RAG & IA
- **LangChain** - Frameworks para pipelines RAG
- **LiteLLM** - Abstração para múltiplos provedores LLM
- **Guardrails AI** - Validação e segurança de prompts
- **RedisVL** - Cache semântico

## Padrões de Código

### Nomenclatura
- **Arquivos**: `snake_case.py`
- **Classes**: `PascalCase`
- **Funções/Métodos**: `snake_case`
- **Variáveis**: `snake_case`
- **Constantes**: `UPPER_SNAKE_CASE`
- **Módulos**: `snake_case/`

### Organização
- **Um arquivo por classe** (evitar arquivos grandes)
- **Agrupar por domínio** (DDD bounded contexts)
- **Separar interfaces de implementações** (Hexagonal)

### Type Hints
- **Obrigatório** para todas as funções e métodos
- **Usar `typing`** para tipos complexos
- **Pydantic** para validação de dados

### Async/Await
- **Usar async/await** para todas as operações I/O
- **Evitar bloqueio** do event loop
- **Usar `async with`** para context managers

## Convenções de Commit

### Conventional Commits
```
feat(backend): adiciona endpoint de usuários
fix(backend): corrige bug de autenticação
chore(backend): atualiza dependências
refactor(backend): reorganiza estrutura de pastas
docs(backend): adiciona documentação da API
```

### Mensagens em PT-BR
- **Claras e objetivas**
- **Descrever o que foi feito**
- **Incluir contexto quando necessário**

## Ambiente

### Variáveis de Ambiente
```env
# Server
PORT=8000
ENVIRONMENT=development
LOG_LEVEL=info

# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=lifecore_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your_secure_secret
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# LLM Providers
OPENAI_API_KEY=your_openai_key
GEMINI_API_KEY=your_gemini_key

# Message Queue
RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# Vector Database
QDRANT_URL=http://localhost:6333

# OpenTelemetry
OTEL_ENABLED=true
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
```

### Configuração
- **Poetry**: Gerenciamento de dependências
- **Pyproject.toml**: Configuração do projeto
- **requirements.txt**: Dependências para Docker

## Testes

### Estratégia de Testes
1. **Unit Tests**: Testes de unidades isoladas (funções, classes)
2. **Integration Tests**: Testes de integração entre componentes
3. **E2E Tests**: Testes de ponta a ponta (API endpoints)

### Ferramentas
- **pytest**: Framework de testes
- **pytest-asyncio**: Suporte a async/await
- **httpx**: Client HTTP para testes de API
- **factory-boy**: Fixtures para testes

### Cobertura
- **Mínimo 80%** de cobertura de código
- **100% para código crítico** (autenticação, pagamentos, etc.)

## Deploy

### Docker
```bash
# Build
docker build -t lifecore-backend -f backend/Dockerfile .

# Run
docker run -p 8000:8000 --env-file backend/.env lifecore-backend
```

### Docker Compose
```yaml
version: '3.8'
services:
  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    ports:
      - "8000:8000"
    env_file:
      - backend/.env
    depends_on:
      - postgres
      - redis
      - rabbitmq

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: lifecore_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7
    ports:
      - "6379:6379"

  rabbitmq:
    image: rabbitmq:3-management
    ports:
      - "5672:5672"
      - "15672:15672"

volumes:
  postgres_data:
```

### Kubernetes
- **Deployment**: Para o backend
- **Service**: ClusterIP ou LoadBalancer
- **Ingress**: Para roteamento externo
- **ConfigMap**: Para configurações
- **Secret**: Para segredos

## Monitoramento

### Métricas
- **Prometheus**: Coleta de métricas
- **Grafana**: Visualização de dashboards

### Tracing
- **OpenTelemetry**: Instrumentação
- **Jaeger**: Visualização de traces

### Logging
- **Structured Logging**: JSON format
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Correlation ID**: Para rastreamento de requisições

## Segurança

### Práticas de Segurança
1. **Nunca commite segredos** (usar .env e .gitignore)
2. **Validação de entrada** (Pydantic schemas)
3. **Sanitização de dados** (evitar SQL injection, XSS)
4. **Rate Limiting** (limitar requisições por IP)
5. **CORS** (configurar origens permitidas)
6. **HTTPS** (obrigatório em produção)
7. **JWT com expiração** (tokens de curta duração)
8. **Refresh Tokens** (para renovação segura)

### Vulnerabilidades Conhecidas
- **SQL Injection**: Prevenido pelo SQLAlchemy ORM
- **XSS**: Prevenido pela sanitização do FastAPI
- **CSRF**: Prevenido pelo uso de JWT em headers
- **DDoS**: Mitigado por rate limiting

## Performance

### Otimizações
1. **Connection Pooling**: PostgreSQL e Redis
2. **Async I/O**: FastAPI + SQLAlchemy async
3. **Caching**: Redis para dados freqüentemente acessados
4. **Indexing**: Índices adequados no banco de dados
5. **Pagination**: Para endpoints que retornam listas

### Benchmarks
- **Requisições/segundo**: > 1000 (em hardware adequado)
- **Latência média**: < 100ms (para endpoints simples)
- **Uptime**: > 99.9%

## Escalabilidade

### Horizontal Scaling
- **Stateless**: O backend é stateless (exceto por sessões)
- **Load Balancer**: Pode ser usado para distribuir carga
- **Multiple Instances**: Várias instâncias podem ser executadas

### Vertical Scaling
- **Mais recursos**: CPU, memória, etc.
- **Database Scaling**: Read replicas para consultas

## Manutenção

### Versionamento
- **Semantic Versioning**: MAJOR.MINOR.PATCH
- **API Versioning**: /api/v1/, /api/v2/, etc.
- **Database Migrations**: Alembic para migrações

### Deprecation Policy
- **Aviso prévio**: 3 meses antes da remoção
- **Documentação**: Atualizada com aviso de deprecation
- **Versionamento**: Nova versão antes da remoção

## Contribuição

### Como Contribuir
1. **Fork** o repositório
2. **Crie uma branch** para a feature/bugfix
3. **Faça commits** com mensagens claras
4. **Abra um Pull Request**
5. **Aguarde review** e aprovação

### Padrões de PR
- **Título claro**: Descrever a mudança
- **Descrição detalhada**: O que foi feito e por quê
- **Testes**: Incluir testes para nova funcionalidade
- **Documentação**: Atualizar documentação se necessário
