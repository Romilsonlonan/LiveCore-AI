# Arquitetura Frontend - LifeCore-AI

## Visão Geral

O frontend do LifeCore-AI é construído com **Next.js 14 (App Router)**, **TypeScript**, **Tailwind CSS** e **shadcn/ui**, seguindo os princípios de **Atomic Design** para organização de componentes.

## Estrutura de Pastas

```
frontend/
├── app/                          # Next.js App Router
│   ├── (auth)/                   # Rotas de autenticação (agrupadas)
│   ├── (dashboard)/              # Rotas do dashboard (agrupadas)
│   ├── layout.tsx                # Layout raiz
│   ├── page.tsx                  # Página inicial
│   └── globals.css               # Estilos globais
│
├── public/                       # Assets estáticos
│   ├── images/                   # Imagens
│   ├── icons/                    # Ícones
│   └── favicon.ico               # Favicon
│
└── src/                          # Código fonte
    ├── components/               # Componentes (Atomic Design)
    │   ├── atoms/                # Componentes atômicos (botões, inputs, badges)
    │   ├── molecules/            # Componentes moleculares (cards, forms, navbars)
    │   ├── organisms/            # Componentes organísmicos (seções, modais, tabelas)
    │   ├── templates/            # Templates de página (layouts complexos)
    │   └── pages/                # Páginas específicas (se necessário)
    │
    ├── hooks/                     # Hooks personalizados
    │   ├── useAuth.ts             # Hook de autenticação
    │   ├── useTheme.ts            # Hook de tema
    │   └── useApi.ts              # Hook para API
    │
    ├── store/                     # Gerenciamento de estado (Zustand)
    │   ├── index.ts               # Store principal
    │   ├── slices/                # Slices de estado (se necessário)
    │   └── types.ts               # Tipos do estado
    │
    ├── services/                  # Serviços e API
    │   ├── api.ts                 # Configuração do React Query
    │   ├── auth.ts                # Serviço de autenticação
    │   ├── users.ts               # Serviço de usuários
    │   └── ...                    # Outros serviços
    │
    ├── types/                     # Tipos TypeScript
    │   ├── index.ts               # Tipos globais
    │   ├── api.ts                 # Tipos de API
    │   └── components.ts          # Tipos de componentes
    │
    ├── utils/                     # Funções utilitárias
    │   ├── formatters.ts          # Formatadores (datas, moedas)
    │   ├── validators.ts          # Validadores
    │   └── helpers.ts             # Funções auxiliares
    │
    ├── lib/                       # Bibliotecas e configurações
    │   ├── constants.ts           # Constantes globais
    │   ├── utils.ts               # Utilitários reutilizáveis
    │   └── config.ts              # Configurações
    │
    └── styles/                    # Estilos
        ├── tokens.css            # Design tokens (cores, tipografia, espaçamentos)
        ├── index.css              # Estilos globais
        └── components/            # Estilos de componentes (se necessário)
```

## Atomic Design

### Atoms (Átomos)
Componentes básicos que não podem ser divididos em partes menores:
- Botões (`Button`)
- Inputs (`Input`, `Textarea`, `Select`)
- Badges (`Badge`)
- Avatares (`Avatar`)
- Ícones (`Icon`)
- Tooltips (`Tooltip`)

### Molecules (Moléculas)
Componentes compostos por átomos:
- Formulários (`Form`)
- Cards (`Card`)
- Navigation bars (`Navbar`)
- Dropdown menus (`Dropdown`)
- Modals (`Modal`)
- Tabs (`Tabs`)

### Organisms (Organismos)
Componentes complexos compostos por moléculas e átomos:
- Tabelas (`DataTable`)
- Dashboards (`Dashboard`)
- Sidebars (`Sidebar`)
- Headers (`Header`)
- Footers (`Footer`)

### Templates (Templates)
Layouts que definem a estrutura de páginas:
- `DashboardLayout`
- `AuthLayout`
- `PublicLayout`

## Gerenciamento de Estado

### Zustand
Usado para estado global da aplicação:
```typescript
// store/index.ts
import { create } from 'zustand';

interface AppState {
  theme: 'light' | 'dark';
  user: User | null;
  isAuthenticated: boolean;
}

const useAppStore = create<AppState & AppActions>((set) => ({
  theme: 'light',
  user: null,
  isAuthenticated: false,
  setTheme: (theme) => set({ theme }),
  // ...
}));
```

### React Query
Usado para estado de servidor (server state):
```typescript
// services/api.ts
import { useQuery, useMutation } from '@tanstack/react-query';

export const useGetUsers = () => {
  return useQuery({
    queryKey: ['users'],
    queryFn: () => apiFetch('/api/users'),
  });
};
```

## Roteamento

### Next.js App Router
- **File-system based routing**: Cada pasta em `app/` se torna uma rota
- **Layouts**: Compartilhados entre rotas no mesmo nível
- **Loading states**: `loading.tsx` para estados de carregamento
- **Error handling**: `error.tsx` para tratamento de erros
- **Route groups**: `(folder)` para agrupar rotas sem afetar a URL

### Exemplo de estrutura de rotas:
```
app/
├── (auth)/
│   ├── login/
│   │   └── page.tsx           # /login
│   └── register/
│       └── page.tsx           # /register
├── (dashboard)/
│   ├── layout.tsx             # Layout do dashboard
│   ├── page.tsx               # /dashboard
│   ├── settings/
│   │   └── page.tsx           # /dashboard/settings
│   └── analytics/
│       └── page.tsx           # /dashboard/analytics
└── page.tsx                   # /
```

## Fetching de Dados

### Padrões de Data Fetching
1. **Server Components**: Fetch direto em componentes de servidor
2. **Client Components**: Usar React Query para estado de servidor
3. **Static Data**: `generateStaticParams` para páginas estáticas
4. **Dynamic Data**: `fetch` com `cache: 'no-store'` para dados dinâmicos

### Exemplo com React Query:
```typescript
// components/UsersList.tsx
'use client';

import { useGetUsers } from '@/services/users';

export const UsersList = () => {
  const { data: users, isLoading, error } = useGetUsers();

  if (isLoading) return <div>Carregando...</div>;
  if (error) return <div>Erro: {error.message}</div>;

  return (
    <ul>
      {users?.map((user) => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
};
```

## Design System

### Tokens de Design
Definidos em `src/styles/tokens.css`:
- **Cores**: Paleta primária, secundária, neutra e semântica
- **Tipografia**: Famílias, tamanhos, pesos e alturas de linha
- **Espaçamentos**: Escala de espaçamento baseada em 4px
- **Bordas**: Raio de bordas
- **Sombras**: Níveis de sombra
- **Transições**: Durações e curvas de animação

### Componentes UI
Usamos **shadcn/ui** para componentes de interface:
- Botões, inputs, cards, modals, etc.
- Totalmente personalizáveis via Tailwind CSS
- Acessíveis por padrão

## Performance

### Otimizações Implementadas
1. **Code Splitting**: Next.js faz automaticamente
2. **Lazy Loading**: Componentes carregados sob demanda
3. **Image Optimization**: `next/image` para otimização de imagens
4. **Font Optimization**: `next/font` para otimização de fontes
5. **Bundle Analysis**: Ferramentas para analisar o bundle

### Core Web Vitals
- **LCP (Largest Contentful Paint)**: < 2.5s
- **FID (First Input Delay)**: < 100ms
- **CLS (Cumulative Layout Shift)**: < 0.1

## Acessibilidade

### Princípios WCAG 2.1 AA
- **Contraste**: Mínimo de 4.5:1 para texto
- **Navegação por teclado**: Todos os elementos interativos são acessíveis
- **ARIA**: Uso adequado de atributos ARIA
- **Focus**: Estilos de foco visíveis
- **Semântica**: HTML semântico

### Ferramentas
- **axe-core**: Para testes automatizados
- **Manual testing**: Verificação manual de fluxos

## Testes

### Vitest
- Testes unitários para componentes e utilitários
- Testes de integração para fluxos complexos

### Playwright
- Testes E2E para fluxos de usuário
- Testes de acessibilidade
- Testes de performance

## Convenções de Código

### Nomenclatura
- **Componentes**: PascalCase (`Button`, `UserCard`)
- **Hooks**: `use` prefix (`useAuth`, `useTheme`)
- **Utilitários**: camelCase (`formatDate`, `validateEmail`)
- **Tipos**: PascalCase (`User`, `ApiResponse`)
- **Variáveis**: camelCase (`userName`, `isLoading`)
- **Constantes**: UPPER_SNAKE_CASE (`API_BASE_URL`, `MAX_RETRIES`)

### Organização de Arquivos
- **Componentes**: Um arquivo por componente
- **Hooks**: Um arquivo por hook
- **Utilitários**: Agrupados por funcionalidade
- **Tipos**: Agrupados por domínio

### Commits
- **Conventional Commits**: `feat:`, `fix:`, `chore:`, `docs:`, etc.
- **Mensagens em PT-BR**: Descrições claras e objetivas
- **Scopes**: `feat(frontend):`, `fix(api):`, etc.

## Dependências

### Principais
- **Next.js 14**: Framework React
- **TypeScript**: Tipagem estática
- **Tailwind CSS**: Estilização
- **@tanstack/react-query**: Gerenciamento de estado de servidor
- **zustand**: Gerenciamento de estado global
- **shadcn/ui**: Componentes UI
- **framer-motion**: Animações

### Desenvolvimento
- **ESLint**: Linting
- **Prettier**: Formatação de código
- **Vitest**: Testes unitários
- **Playwright**: Testes E2E
- **Tailwind CSS IntelliSense**: Autocompletar para Tailwind

## Ambiente

### Variáveis de Ambiente
```env
# .env.local
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=LifeCore-AI
NEXT_PUBLIC_APP_VERSION=1.0.0
```

### Configurações
- **TypeScript**: `tsconfig.json`
- **Next.js**: `next.config.ts`
- **Tailwind**: `tailwind.config.js`
- **ESLint**: `eslint.config.mjs`
- **PostCSS**: `postcss.config.mjs`
