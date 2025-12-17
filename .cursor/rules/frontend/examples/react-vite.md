# Frontend - React + Vite

Stack: React 18+, Vite 5+, TypeScript 5+, Tailwind CSS 4, Zustand 4.5+

## Stack Base
Antes de afirmar versões específicas, sempre conferir `package.json`.

**Stack esperada:**
- React 18
- Vite 5
- TypeScript 5.2+
- Tailwind 4
- Zustand 4.5.x
- React Router 6 (se usando roteamento)

## Convenções de Componentes

### Nomeação
- **Arquivos**: PascalCase (`UserProfile.tsx`, `NavigationBar.tsx`)
- **Componentes**: PascalCase, exports nomeados
- **Props**: Interface com sufixo `Props`

```tsx
// ✅ Correto
interface UserProfileProps {
  userId: string;
  onUpdate?: (user: User) => void;
}

export function UserProfile({ userId, onUpdate }: UserProfileProps) {
  // ...
}

// ❌ Evitar default exports
export default function UserProfile() { }
```

### Estrutura de arquivo
```tsx
// Ordem recomendada:
// 1. Imports
import { useState, useEffect } from 'react';
import type { User } from '@/types';
import { useUserStore } from '@/stores/userStore';

// 2. Types/Interfaces
interface UserProfileProps {
  userId: string;
}

// 3. Componente
export function UserProfile({ userId }: UserProfileProps) {
  // 3.1. Hooks de estado
  const [loading, setLoading] = useState(false);
  
  // 3.2. Store selectors
  const user = useUserStore(s => s.getUserById(userId));
  const updateUser = useUserStore(s => s.updateUser);
  
  // 3.3. Effects
  useEffect(() => {
    // ...
  }, [userId]);
  
  // 3.4. Handlers
  function handleSubmit() {
    // ...
  }
  
  // 3.5. Render
  return (
    <div className="user-profile">
      {/* ... */}
    </div>
  );
}
```

## Hooks

### Convenções
- Prefixo `use` obrigatório
- Retornar objeto nomeado (evitar array quando > 2 valores)
- Documentar com JSDoc se complexo
- Colocar em `src/hooks/`

```tsx
// src/hooks/useUserData.ts
import { useState, useEffect } from 'react';
import type { User } from '@/types';

interface UseUserDataReturn {
  user: User | null;
  loading: boolean;
  error: string | null;
  refetch: () => Promise<void>;
}

/**
 * Hook para carregar dados de um usuário.
 * @param userId ID do usuário
 */
export function useUserData(userId: string): UseUserDataReturn {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function fetchUser() {
    setLoading(true);
    try {
      const data = await api.getUser(userId);
      setUser(data);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchUser();
  }, [userId]);

  return { user, loading, error, refetch: fetchUser };
}
```

## Estado (Zustand)

### Store Structure
```tsx
// src/stores/userStore.ts
import { create } from 'zustand';
import type { User } from '@/types';

interface UserState {
  // State
  users: User[];
  currentUser: User | null;
  loading: boolean;
  
  // Actions
  setUsers: (users: User[]) => void;
  setCurrentUser: (user: User | null) => void;
  addUser: (user: User) => void;
  removeUser: (userId: string) => void;
  updateUser: (userId: string, updates: Partial<User>) => void;
}

export const useUserStore = create<UserState>((set) => ({
  // Initial state
  users: [],
  currentUser: null,
  loading: false,
  
  // Actions
  setUsers: (users) => set({ users }),
  
  setCurrentUser: (user) => set({ currentUser: user }),
  
  addUser: (user) => set((state) => ({
    users: [...state.users, user]
  })),
  
  removeUser: (userId) => set((state) => ({
    users: state.users.filter(u => u.id !== userId)
  })),
  
  updateUser: (userId, updates) => set((state) => ({
    users: state.users.map(u => 
      u.id === userId ? { ...u, ...updates } : u
    )
  })),
}));
```

### Usando Stores
```tsx
// ✅ Seletores granulares (recomendado)
const users = useUserStore(s => s.users);
const addUser = useUserStore(s => s.addUser);

// ❌ Evitar (causa re-render em qualquer mudança do store)
const store = useUserStore();

// ✅ Usar computed values no componente
const activeUsers = useUserStore(s => s.users.filter(u => u.active));
```

### DevTools (opcional)
```tsx
import { create } from 'zustand';
import { devtools } from 'zustand/middleware';

export const useUserStore = create<UserState>()(
  devtools(
    (set) => ({
      // ... store implementation
    }),
    { name: 'UserStore' }
  )
);
```

## Tailwind CSS

### Convenções
- **Tailwind-first**: usar classes utilitárias sempre que possível
- Evitar CSS customizado fora do padrão
- Agrupar classes logicamente: layout → spacing → colors → states

```tsx
// ✅ Bem organizado e legível
<button className="
  flex items-center justify-center
  px-4 py-2 gap-2
  bg-blue-500 text-white rounded-lg
  hover:bg-blue-600 active:bg-blue-700
  disabled:opacity-50 disabled:cursor-not-allowed
">
  Submit
</button>

// Para classes muito longas, considere criar um componente
export function PrimaryButton({ children, ...props }: ButtonProps) {
  return (
    <button 
      className="flex items-center justify-center px-4 py-2 gap-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 active:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
      {...props}
    >
      {children}
    </button>
  );
}
```

### Responsive Design
```tsx
// Mobile-first approach
<div className="
  w-full           /* mobile */
  md:w-1/2         /* tablet */
  lg:w-1/3         /* desktop */
  xl:w-1/4         /* large desktop */
">
  {/* content */}
</div>
```

### Variantes condicionais
```tsx
// Usar clsx ou cn helper
import { cn } from '@/lib/utils';

<button className={cn(
  'px-4 py-2 rounded',
  variant === 'primary' && 'bg-blue-500 text-white',
  variant === 'secondary' && 'bg-gray-200 text-gray-800',
  disabled && 'opacity-50 cursor-not-allowed'
)}>
```

## Roteamento (React Router)

```tsx
// src/routes/index.tsx
import { createBrowserRouter } from 'react-router-dom';
import { RootLayout } from '@/layouts/RootLayout';
import { HomePage } from '@/pages/HomePage';
import { UserPage } from '@/pages/UserPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <RootLayout />,
    children: [
      {
        index: true,
        element: <HomePage />
      },
      {
        path: 'users/:userId',
        element: <UserPage />,
        loader: async ({ params }) => {
          // Data loading
        }
      }
    ]
  }
]);

// src/main.tsx
import { RouterProvider } from 'react-router-dom';
import { router } from './routes';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
);
```

## Estrutura de diretórios

```
src/
├── components/       # Componentes reutilizáveis
│   ├── ui/          # Componentes de UI básicos (Button, Input, etc)
│   ├── layout/      # Layouts (Header, Footer, Sidebar)
│   └── features/    # Componentes de features específicas
├── hooks/           # Custom hooks
├── stores/          # Zustand stores
├── pages/           # Páginas/Views (se usando React Router)
├── layouts/         # Layout wrappers
├── lib/             # Utilities, helpers
├── types/           # TypeScript types/interfaces
├── services/        # API services
├── assets/          # Imagens, SVGs
├── App.tsx
├── main.tsx
└── index.css
```

## Performance

### Code Splitting
```tsx
// Lazy loading de páginas
const UserPage = lazy(() => import('@/pages/UserPage'));

<Suspense fallback={<LoadingSpinner />}>
  <UserPage />
</Suspense>
```

### Memoization
```tsx
// React.memo para componentes pesados
export const ExpensiveComponent = memo(({ data }: Props) => {
  // ...
});

// useMemo para computações custosas
const sortedUsers = useMemo(() => {
  return users.sort((a, b) => a.name.localeCompare(b.name));
}, [users]);

// useCallback para funções passadas como props
const handleUpdate = useCallback((user: User) => {
  updateUser(user.id, user);
}, [updateUser]);
```

## Testes

### Vitest + React Testing Library
```tsx
// src/components/Button.test.tsx
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('renders children', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  it('calls onClick when clicked', () => {
    const handleClick = vi.fn();
    render(<Button onClick={handleClick}>Click</Button>);
    
    fireEvent.click(screen.getByText('Click'));
    
    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it('is disabled when disabled prop is true', () => {
    render(<Button disabled>Click</Button>);
    expect(screen.getByText('Click')).toBeDisabled();
  });
});
```

## Boas Práticas

### Acessibilidade
```tsx
// Sempre adicionar labels e aria-* attributes
<button aria-label="Close modal" onClick={onClose}>
  <XIcon />
</button>

// Forms com labels apropriados
<label htmlFor="email">Email</label>
<input id="email" type="email" />

// Navegação por teclado
<button onKeyDown={(e) => e.key === 'Enter' && handleAction()}>
```

### Error Boundaries
```tsx
// src/components/ErrorBoundary.tsx
import { Component, ReactNode } from 'react';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: any) {
    console.error('Error caught:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback || <div>Something went wrong</div>;
    }

    return this.props.children;
  }
}
```

### Environment Variables
```typescript
// src/config/env.ts
export const env = {
  apiUrl: import.meta.env.VITE_API_URL,
  isDevelopment: import.meta.env.DEV,
  isProduction: import.meta.env.PROD,
} as const;

// Uso
import { env } from '@/config/env';
fetch(`${env.apiUrl}/users`);
```

## Formatação e Linting

### Comandos essenciais
```bash
npm run dev          # Dev server
npm run build        # Build de produção
npm run preview      # Preview do build
npm run lint         # ESLint
npm run type-check   # TypeScript
npm test             # Vitest
```

---

**Versão**: 2024-01
**Stack**: React 18.2, Vite 5, TypeScript 5.2, Tailwind 4, Zustand 4.5

