# Frontend - Vue + Nuxt

Stack: Vue 3, Nuxt 3, TypeScript 5+, Pinia, Tailwind CSS

## Stack Base
Antes de afirmar versões específicas, sempre conferir `package.json`.

**Stack esperada:**
- Vue 3.3+
- Nuxt 3.8+
- TypeScript 5+
- Pinia 2+
- Tailwind CSS 3+
- VueUse (composables utilities)

## Convenções de Componentes

### Nomeação
- **Arquivos**: PascalCase (`UserProfile.vue`, `NavigationBar.vue`)
- **Componentes**: PascalCase, auto-import no Nuxt
- **Props**: Interface TypeScript

```vue
<!-- ✅ Correto: components/UserProfile.vue -->
<script setup lang="ts">
interface Props {
  userId: string;
  variant?: 'default' | 'compact';
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'default'
});
</script>
```

### Estrutura de componente
```vue
<script setup lang="ts">
// 1. Imports
import { ref, computed, onMounted } from 'vue';
import type { User } from '@/types';

// 2. Props
interface Props {
  userId: string;
}

const props = defineProps<Props>();

// 3. Emits
const emit = defineEmits<{
  (e: 'update', user: User): void;
  (e: 'delete'): void;
}>();

// 4. Composables
const { data: user, pending } = await useFetch(`/api/users/${props.userId}`);

// 5. State
const isExpanded = ref(false);

// 6. Computed
const fullName = computed(() => 
  user.value ? `${user.value.firstName} ${user.value.lastName}` : ''
);

// 7. Methods
function handleUpdate() {
  if (user.value) {
    emit('update', user.value);
  }
}

// 8. Lifecycle
onMounted(() => {
  console.log('Component mounted');
});
</script>

<template>
  <div :class="['user-profile', `user-profile--${variant}`]">
    <div v-if="pending">Loading...</div>
    
    <div v-else-if="user">
      <h2>{{ fullName }}</h2>
      <p>{{ user.email }}</p>
      
      <button @click="handleUpdate">Update</button>
      <button @click="emit('delete')">Delete</button>
    </div>
    
    <div v-else>User not found</div>
  </div>
</template>

<style scoped>
.user-profile {
  padding: 1rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.user-profile--compact {
  padding: 0.5rem;
}
</style>
```

## Composables

### Convenções
- Colocar em `composables/`
- Prefixo `use` obrigatório
- Auto-import pelo Nuxt
- Retornar objeto nomeado

```typescript
// composables/useUsers.ts
export function useUsers() {
  const users = ref<User[]>([]);
  const loading = ref(false);
  const error = ref<string | null>(null);

  const activeUsers = computed(() => 
    users.value.filter(u => u.status === 'active')
  );

  async function fetchUsers() {
    loading.value = true;
    error.value = null;
    
    try {
      const data = await $fetch<User[]>('/api/users');
      users.value = data;
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Unknown error';
    } finally {
      loading.value = false;
    }
  }

  async function deleteUser(id: string) {
    await $fetch(`/api/users/${id}`, { method: 'DELETE' });
    users.value = users.value.filter(u => u.id !== id);
  }

  return {
    users,
    loading,
    error,
    activeUsers,
    fetchUsers,
    deleteUser
  };
}
```

## Estado (Pinia)

### Store Structure
```typescript
// stores/userStore.ts
import { defineStore } from 'pinia';
import type { User } from '@/types';

export const useUserStore = defineStore('user', () => {
  // State
  const users = ref<User[]>([]);
  const currentUser = ref<User | null>(null);
  const loading = ref(false);

  // Getters
  const userCount = computed(() => users.value.length);
  
  const activeUsers = computed(() => 
    users.value.filter(u => u.status === 'active')
  );

  // Actions
  async function fetchUsers() {
    loading.value = true;
    try {
      const data = await $fetch<User[]>('/api/users');
      users.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function fetchUser(id: string) {
    loading.value = true;
    try {
      const data = await $fetch<User>(`/api/users/${id}`);
      currentUser.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createUser(userData: CreateUserDTO) {
    const user = await $fetch<User>('/api/users', {
      method: 'POST',
      body: userData
    });
    users.value.push(user);
    return user;
  }

  async function updateUser(id: string, updates: UpdateUserDTO) {
    const updated = await $fetch<User>(`/api/users/${id}`, {
      method: 'PUT',
      body: updates
    });
    
    const index = users.value.findIndex(u => u.id === id);
    if (index !== -1) {
      users.value[index] = updated;
    }
    
    return updated;
  }

  async function deleteUser(id: string) {
    await $fetch(`/api/users/${id}`, { method: 'DELETE' });
    users.value = users.value.filter(u => u.id !== id);
  }

  return {
    // State
    users,
    currentUser,
    loading,
    // Getters
    userCount,
    activeUsers,
    // Actions
    fetchUsers,
    fetchUser,
    createUser,
    updateUser,
    deleteUser
  };
});
```

### Usando Store em componente
```vue
<script setup lang="ts">
const userStore = useUserStore();

onMounted(() => {
  userStore.fetchUsers();
});
</script>

<template>
  <div>
    <p>Total: {{ userStore.userCount }}</p>
    <p v-if="userStore.loading">Loading...</p>
    
    <ul v-else>
      <li v-for="user in userStore.activeUsers" :key="user.id">
        {{ user.firstName }} {{ user.lastName }}
      </li>
    </ul>
  </div>
</template>
```

## Pages & Routing

Nuxt usa file-based routing automático:

```
pages/
├── index.vue              # /
├── users/
│   ├── index.vue          # /users
│   ├── [id].vue           # /users/:id
│   └── create.vue         # /users/create
└── about.vue              # /about
```

### Página com params
```vue
<!-- pages/users/[id].vue -->
<script setup lang="ts">
const route = useRoute();
const userId = computed(() => route.params.id as string);

const { data: user, pending, error } = await useFetch(
  () => `/api/users/${userId.value}`
);

// SEO
useHead({
  title: computed(() => user.value ? user.value.name : 'User'),
});
</script>

<template>
  <div>
    <div v-if="pending">Loading...</div>
    <div v-else-if="error">Error: {{ error.message }}</div>
    <div v-else-if="user">
      <h1>{{ user.name }}</h1>
      <p>{{ user.email }}</p>
    </div>
  </div>
</template>
```

### Navegação
```vue
<template>
  <!-- Usando NuxtLink -->
  <NuxtLink to="/users">Users</NuxtLink>
  <NuxtLink :to="`/users/${user.id}`">{{ user.name }}</NuxtLink>
  
  <!-- Programaticamente -->
  <button @click="navigateTo('/users')">Go to Users</button>
</template>
```

## Layouts

```vue
<!-- layouts/default.vue -->
<template>
  <div class="app-layout">
    <header>
      <nav><!-- navigation --></nav>
    </header>
    
    <main>
      <slot />
    </main>
    
    <footer><!-- footer --></footer>
  </div>
</template>

<!-- pages/index.vue -->
<script setup lang="ts">
definePageMeta({
  layout: 'default' // ou 'custom', 'admin', etc
});
</script>
```

## Server Routes (API)

```typescript
// server/api/users/index.get.ts
export default defineEventHandler(async (event) => {
  // Listar usuários
  const users = await prisma.user.findMany();
  return users;
});

// server/api/users/index.post.ts
export default defineEventHandler(async (event) => {
  const body = await readBody(event);
  
  // Validar
  // ...
  
  // Criar usuário
  const user = await prisma.user.create({
    data: body
  });
  
  return user;
});

// server/api/users/[id].get.ts
export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id');
  
  const user = await prisma.user.findUnique({
    where: { id }
  });
  
  if (!user) {
    throw createError({
      statusCode: 404,
      message: 'User not found'
    });
  }
  
  return user;
});
```

## Estrutura de diretórios (Nuxt)

```
.nuxt/              # Auto-gerado (git ignore)
assets/             # Assets não processados
components/         # Componentes auto-importados
composables/        # Composables auto-importados
layouts/            # Layouts de página
middleware/         # Route middleware
pages/              # File-based routing
plugins/            # Plugins Vue
public/             # Assets estáticos (servidos na raiz)
server/
├── api/           # API routes
├── routes/        # Server routes
└── middleware/    # Server middleware
stores/            # Pinia stores
types/             # TypeScript types
utils/             # Utilities auto-importadas
app.vue            # App root
nuxt.config.ts     # Configuração Nuxt
```

## Tailwind CSS

### Configuração
```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  modules: ['@nuxtjs/tailwindcss'],
  tailwindcss: {
    cssPath: '~/assets/css/tailwind.css',
    configPath: 'tailwind.config.js',
  }
});
```

### Uso
```vue
<template>
  <div class="flex items-center justify-between p-4 bg-white rounded-lg shadow">
    <h2 class="text-xl font-bold">Title</h2>
    <button class="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600">
      Action
    </button>
  </div>
</template>
```

## Data Fetching

### useFetch (recomendado)
```vue
<script setup lang="ts">
// Auto-refresh e SSR-friendly
const { data: users, pending, error, refresh } = await useFetch<User[]>('/api/users');

// Com opções
const { data: user } = await useFetch<User>(
  () => `/api/users/${userId.value}`,
  {
    key: `user-${userId.value}`,
    watch: [userId],
    transform: (data) => ({
      ...data,
      fullName: `${data.firstName} ${data.lastName}`
    })
  }
);
</script>
```

### useAsyncData (mais controle)
```vue
<script setup lang="ts">
const { data: users, pending, error } = await useAsyncData(
  'users',
  () => $fetch<User[]>('/api/users')
);
</script>
```

## Testes

### Vitest + Vue Test Utils
```typescript
// components/UserCard.test.ts
import { describe, it, expect } from 'vitest';
import { mount } from '@vue/test-utils';
import UserCard from './UserCard.vue';

describe('UserCard', () => {
  it('renders user name', () => {
    const wrapper = mount(UserCard, {
      props: {
        user: {
          id: '1',
          firstName: 'John',
          lastName: 'Doe',
          email: 'john@test.com'
        }
      }
    });
    
    expect(wrapper.text()).toContain('John Doe');
  });
});
```

## Performance

### Lazy Loading
```vue
<script setup lang="ts">
// Lazy load componente
const LazyComponent = defineAsyncComponent(
  () => import('@/components/HeavyComponent.vue')
);
</script>

<template>
  <LazyComponent v-if="show" />
</template>
```

### Preloading & Prefetching
```vue
<template>
  <NuxtLink to="/users" prefetch>Users</NuxtLink>
</template>
```

## SEO & Meta Tags

```vue
<script setup lang="ts">
useHead({
  title: 'My Page Title',
  meta: [
    { name: 'description', content: 'Page description' },
    { property: 'og:title', content: 'My Page Title' },
  ],
  link: [
    { rel: 'canonical', href: 'https://example.com/page' }
  ]
});

// ou usar useSeoMeta
useSeoMeta({
  title: 'My Page',
  description: 'Page description',
  ogImage: '/og-image.jpg',
});
</script>
```

## Environment Variables

```typescript
// .env
NUXT_PUBLIC_API_URL=https://api.example.com

// Uso em qualquer lugar
const config = useRuntimeConfig();
console.log(config.public.apiUrl);
```

## Comandos essenciais

```bash
npm run dev          # Dev server
npm run build        # Build SSR
npm run generate     # Build estático (SSG)
npm run preview      # Preview do build
npm run lint         # ESLint
npm run type-check   # TypeScript
npm test             # Vitest
```

---

**Versão**: 2024-01
**Stack**: Vue 3.3, Nuxt 3.8, TypeScript 5, Pinia 2, Tailwind 3

