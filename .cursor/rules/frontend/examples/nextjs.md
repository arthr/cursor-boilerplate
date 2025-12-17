# Frontend - Next.js

Stack: Next.js 14+, React 18+, TypeScript 5+, App Router, Tailwind CSS

## Stack Base
Antes de afirmar versões específicas, sempre conferir `package.json`.

**Stack esperada:**
- Next.js 14+
- React 18+
- TypeScript 5+
- Tailwind CSS 3+
- App Router (não Pages Router)

## App Router vs Pages Router

Este guia foca no **App Router** (padrão no Next.js 13+). Se estiver usando Pages Router, adapte conforme necessário.

## Convenções de Componentes

### Nomeação
- **Arquivos de página**: `page.tsx` (dentro de diretórios de rota)
- **Componentes**: PascalCase (`UserCard.tsx`, `NavigationBar.tsx`)
- **Server Components**: Padrão (sem marcação)
- **Client Components**: `'use client'` no topo

```tsx
// ✅ Server Component (padrão)
// app/components/UserList.tsx
import { getUsers } from '@/lib/api';

export async function UserList() {
  const users = await getUsers();
  
  return (
    <ul>
      {users.map(user => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}

// ✅ Client Component (interatividade)
// app/components/Counter.tsx
'use client';

import { useState } from 'react';

export function Counter() {
  const [count, setCount] = useState(0);
  
  return (
    <button onClick={() => setCount(c => c + 1)}>
      Count: {count}
    </button>
  );
}
```

## Estrutura de diretórios (App Router)

```
app/
├── (auth)/              # Route group (não afeta URL)
│   ├── login/
│   │   └── page.tsx    # /login
│   └── register/
│       └── page.tsx    # /register
├── api/                 # API routes
│   └── users/
│       └── route.ts    # /api/users
├── users/
│   ├── [id]/
│   │   └── page.tsx    # /users/:id
│   ├── layout.tsx      # Layout para /users/*
│   └── page.tsx        # /users
├── layout.tsx           # Root layout
├── page.tsx             # Home (/)
├── loading.tsx          # Loading UI
├── error.tsx            # Error UI
└── not-found.tsx        # 404

components/              # Componentes reutilizáveis
lib/                     # Utilities, API clients
types/                   # TypeScript types
public/                  # Assets estáticos
```

## Páginas (Server Components)

### Página básica
```tsx
// app/page.tsx
import { UserList } from '@/components/UserList';

export default function HomePage() {
  return (
    <main className="container mx-auto p-4">
      <h1 className="text-3xl font-bold">Welcome</h1>
      <UserList />
    </main>
  );
}
```

### Página com params dinâmicos
```tsx
// app/users/[id]/page.tsx
import { notFound } from 'next/navigation';

interface Props {
  params: { id: string };
  searchParams: { [key: string]: string | string[] | undefined };
}

export default async function UserPage({ params }: Props) {
  const user = await fetchUser(params.id);
  
  if (!user) {
    notFound();
  }
  
  return (
    <div>
      <h1>{user.name}</h1>
      <p>{user.email}</p>
    </div>
  );
}

// Gerar metadata dinâmico
export async function generateMetadata({ params }: Props) {
  const user = await fetchUser(params.id);
  
  return {
    title: user?.name || 'User',
    description: `Profile of ${user?.name}`,
  };
}
```

### Data Fetching
```tsx
// Server Component - fetch direto
export default async function UsersPage() {
  // Automaticamente cached e deduplicado
  const users = await fetch('https://api.example.com/users').then(r => r.json());
  
  return (
    <ul>
      {users.map(user => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}

// Com revalidação
async function getUsers() {
  const res = await fetch('https://api.example.com/users', {
    next: { revalidate: 3600 } // revalidar a cada hora
  });
  return res.json();
}

// Sem cache
async function getUsers() {
  const res = await fetch('https://api.example.com/users', {
    cache: 'no-store'
  });
  return res.json();
}
```

## Client Components

Use `'use client'` quando precisar de:
- useState, useEffect, outros hooks
- Event listeners
- Browser APIs
- Third-party libraries que dependem do navegador

```tsx
// components/SearchInput.tsx
'use client';

import { useState } from 'react';

export function SearchInput({ onSearch }: { onSearch: (query: string) => void }) {
  const [query, setQuery] = useState('');
  
  return (
    <input
      value={query}
      onChange={(e) => {
        setQuery(e.target.value);
        onSearch(e.target.value);
      }}
      placeholder="Search..."
    />
  );
}
```

## Layouts

```tsx
// app/layout.tsx (Root Layout)
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'My App',
  description: 'My app description',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <nav>
          {/* Global navigation */}
        </nav>
        {children}
      </body>
    </html>
  );
}

// app/users/layout.tsx (Nested Layout)
export default function UsersLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="users-layout">
      <aside>
        {/* Sidebar específico para /users/* */}
      </aside>
      <main>{children}</main>
    </div>
  );
}
```

## API Routes

```typescript
// app/api/users/route.ts
import { NextRequest, NextResponse } from 'next/server';

// GET /api/users
export async function GET(request: NextRequest) {
  const searchParams = request.nextUrl.searchParams;
  const page = searchParams.get('page') || '1';
  
  const users = await fetchUsers(Number(page));
  
  return NextResponse.json(users);
}

// POST /api/users
export async function POST(request: NextRequest) {
  const body = await request.json();
  
  // Validar
  if (!body.email) {
    return NextResponse.json(
      { error: 'Email is required' },
      { status: 400 }
    );
  }
  
  const user = await createUser(body);
  
  return NextResponse.json(user, { status: 201 });
}

// app/api/users/[id]/route.ts
interface Context {
  params: { id: string };
}

// GET /api/users/:id
export async function GET(request: NextRequest, { params }: Context) {
  const user = await fetchUser(params.id);
  
  if (!user) {
    return NextResponse.json(
      { error: 'User not found' },
      { status: 404 }
    );
  }
  
  return NextResponse.json(user);
}

// DELETE /api/users/:id
export async function DELETE(request: NextRequest, { params }: Context) {
  await deleteUser(params.id);
  
  return new NextResponse(null, { status: 204 });
}
```

## Estado Global

### Context API (recomendado para Next.js)
```tsx
// providers/UserProvider.tsx
'use client';

import { createContext, useContext, useState } from 'react';

interface UserContextType {
  user: User | null;
  setUser: (user: User | null) => void;
}

const UserContext = createContext<UserContextType | undefined>(undefined);

export function UserProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  
  return (
    <UserContext.Provider value={{ user, setUser }}>
      {children}
    </UserContext.Provider>
  );
}

export function useUser() {
  const context = useContext(UserContext);
  if (!context) {
    throw new Error('useUser must be used within UserProvider');
  }
  return context;
}

// app/layout.tsx
import { UserProvider } from '@/providers/UserProvider';

export default function RootLayout({ children }) {
  return (
    <html>
      <body>
        <UserProvider>
          {children}
        </UserProvider>
      </body>
    </html>
  );
}
```

### Zustand (alternativa)
```typescript
// store/userStore.ts
'use client';

import { create } from 'zustand';

interface UserStore {
  user: User | null;
  setUser: (user: User | null) => void;
}

export const useUserStore = create<UserStore>((set) => ({
  user: null,
  setUser: (user) => set({ user }),
}));
```

## Server Actions

```tsx
// app/actions/users.ts
'use server';

import { revalidatePath } from 'next/cache';

export async function createUser(formData: FormData) {
  const name = formData.get('name') as string;
  const email = formData.get('email') as string;
  
  // Validar
  if (!email) {
    return { error: 'Email is required' };
  }
  
  // Criar usuário
  const user = await db.user.create({
    data: { name, email }
  });
  
  // Revalidar cache
  revalidatePath('/users');
  
  return { success: true, user };
}

// app/users/new/page.tsx
import { createUser } from '@/app/actions/users';

export default function NewUserPage() {
  return (
    <form action={createUser}>
      <input name="name" type="text" required />
      <input name="email" type="email" required />
      <button type="submit">Create User</button>
    </form>
  );
}
```

## Navegação

```tsx
// Client Component
'use client';

import { useRouter, usePathname, useSearchParams } from 'next/navigation';
import Link from 'next/link';

export function Navigation() {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  
  return (
    <nav>
      {/* Link component (preferido) */}
      <Link href="/users">Users</Link>
      <Link href="/about" prefetch>About</Link>
      
      {/* Programaticamente */}
      <button onClick={() => router.push('/users')}>
        Go to Users
      </button>
      
      <button onClick={() => router.back()}>
        Back
      </button>
    </nav>
  );
}
```

## Loading & Error States

```tsx
// app/users/loading.tsx
export default function Loading() {
  return <div>Loading users...</div>;
}

// app/users/error.tsx
'use client';

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div>
      <h2>Something went wrong!</h2>
      <button onClick={() => reset()}>Try again</button>
    </div>
  );
}

// app/users/not-found.tsx
export default function NotFound() {
  return <div>Users not found</div>;
}
```

## Tailwind CSS

Configuração automática no Next.js:

```tsx
// Uso normal
<div className="flex items-center gap-4 p-4 bg-white rounded-lg shadow hover:shadow-lg">
  <h2 className="text-xl font-bold">Title</h2>
</div>
```

## Metadata & SEO

```tsx
// app/page.tsx
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Home',
  description: 'Welcome to my app',
  openGraph: {
    title: 'Home',
    description: 'Welcome to my app',
    images: ['/og-image.jpg'],
  },
};

// Ou dinâmico
export async function generateMetadata({ params }): Promise<Metadata> {
  const user = await fetchUser(params.id);
  
  return {
    title: user.name,
    description: `Profile of ${user.name}`,
  };
}
```

## Environment Variables

```bash
# .env.local
NEXT_PUBLIC_API_URL=https://api.example.com
DATABASE_URL=postgresql://...
```

```typescript
// Uso
// Client: apenas NEXT_PUBLIC_*
const apiUrl = process.env.NEXT_PUBLIC_API_URL;

// Server: todos
const dbUrl = process.env.DATABASE_URL;
```

## Comandos essenciais

```bash
npm run dev          # Dev server
npm run build        # Build de produção
npm run start        # Servidor de produção
npm run lint         # ESLint
npm test             # Testes (se configurado)
```

---

**Versão**: 2024-01
**Stack**: Next.js 14, React 18, TypeScript 5, Tailwind 3, App Router

