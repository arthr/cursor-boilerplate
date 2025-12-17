# Code Style - Vue + TypeScript

Stack: Vue 3, TypeScript 5+, Composition API, Pinia (state management), Vite

## Vue 3

### Composition API
Preferir Composition API com `<script setup>`:

```vue
<script setup lang="ts">
import { ref, computed } from 'vue';

interface Props {
  initialCount?: number;
}

const props = withDefaults(defineProps<Props>(), {
  initialCount: 0
});

const emit = defineEmits<{
  (e: 'update', value: number): void;
  (e: 'reset'): void;
}>();

const count = ref(props.initialCount);

const doubled = computed(() => count.value * 2);

function increment() {
  count.value++;
  emit('update', count.value);
}

function reset() {
  count.value = props.initialCount;
  emit('reset');
}
</script>

<template>
  <div class="counter">
    <p>Count: {{ count }}</p>
    <p>Doubled: {{ doubled }}</p>
    <button @click="increment">Increment</button>
    <button @click="reset">Reset</button>
  </div>
</template>

<style scoped>
.counter {
  padding: 1rem;
  border: 1px solid #ccc;
  border-radius: 4px;
}
</style>
```

### Componentes

#### Convenções
- Nome de arquivo: PascalCase (`UserCard.vue`)
- Nome de componente: PascalCase
- Props tipadas com TypeScript
- Emits tipados
- `<script setup>` para setup simples
- Componentes pequenos e focados (< 300 linhas)

#### Estrutura
```vue
<!-- UserCard.vue -->
<script setup lang="ts">
// 1. Imports
import { ref, computed } from 'vue';
import type { User } from '@/types';

// 2. Props
interface Props {
  user: User;
  variant?: 'default' | 'compact';
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'default'
});

// 3. Emits
const emit = defineEmits<{
  (e: 'edit', user: User): void;
  (e: 'delete', id: string): void;
}>();

// 4. State
const isExpanded = ref(false);

// 5. Computed
const fullName = computed(() => 
  `${props.user.firstName} ${props.user.lastName}`
);

// 6. Methods
function handleEdit() {
  emit('edit', props.user);
}

function handleDelete() {
  if (confirm('Are you sure?')) {
    emit('delete', props.user.id);
  }
}
</script>

<template>
  <div :class="['user-card', `user-card--${variant}`]">
    <h3>{{ fullName }}</h3>
    <p>{{ user.email }}</p>
    
    <div v-if="isExpanded" class="details">
      <!-- detalhes expandidos -->
    </div>
    
    <div class="actions">
      <button @click="handleEdit">Edit</button>
      <button @click="handleDelete">Delete</button>
    </div>
  </div>
</template>

<style scoped>
.user-card {
  padding: 1rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.user-card--compact {
  padding: 0.5rem;
}
</style>
```

## TypeScript

### Tipos para Vue
```typescript
// src/types/user.ts
export interface User {
  id: string;
  email: string;
  firstName: string;
  lastName: string;
  role: UserRole;
  createdAt: Date;
}

export enum UserRole {
  ADMIN = 'admin',
  USER = 'user',
  GUEST = 'guest'
}

export type CreateUserDTO = Omit<User, 'id' | 'createdAt'>;
export type UpdateUserDTO = Partial<CreateUserDTO>;

// Tipos para componentes
export interface UserCardProps {
  user: User;
  variant?: 'default' | 'compact';
}

export interface UserCardEmits {
  (e: 'edit', user: User): void;
  (e: 'delete', id: string): void;
}
```

### Composables (hooks)
```typescript
// src/composables/useUsers.ts
import { ref, computed } from 'vue';
import type { Ref } from 'vue';
import type { User } from '@/types';
import { userService } from '@/services/userService';

export function useUsers() {
  const users = ref<User[]>([]);
  const loading = ref(false);
  const error = ref<string | null>(null);

  const activeUsers = computed(() => 
    users.value.filter(u => u.role !== 'guest')
  );

  async function fetchUsers(): Promise<void> {
    loading.value = true;
    error.value = null;
    
    try {
      users.value = await userService.getAll();
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Unknown error';
    } finally {
      loading.value = false;
    }
  }

  async function deleteUser(id: string): Promise<void> {
    await userService.delete(id);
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

## Pinia (State Management)

### Store
```typescript
// src/stores/userStore.ts
import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import type { User } from '@/types';
import { userService } from '@/services/userService';

export const useUserStore = defineStore('user', () => {
  // State
  const users = ref<User[]>([]);
  const currentUser = ref<User | null>(null);
  const loading = ref(false);

  // Getters
  const userCount = computed(() => users.value.length);
  const activeUsers = computed(() => 
    users.value.filter(u => u.role !== 'guest')
  );

  // Actions
  async function fetchUsers() {
    loading.value = true;
    try {
      users.value = await userService.getAll();
    } finally {
      loading.value = false;
    }
  }

  async function fetchUser(id: string) {
    loading.value = true;
    try {
      currentUser.value = await userService.getById(id);
    } finally {
      loading.value = false;
    }
  }

  async function createUser(data: CreateUserDTO) {
    const user = await userService.create(data);
    users.value.push(user);
    return user;
  }

  async function updateUser(id: string, data: UpdateUserDTO) {
    const updated = await userService.update(id, data);
    const index = users.value.findIndex(u => u.id === id);
    if (index !== -1) {
      users.value[index] = updated;
    }
    return updated;
  }

  async function deleteUser(id: string) {
    await userService.delete(id);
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
import { onMounted } from 'vue';
import { useUserStore } from '@/stores/userStore';

const userStore = useUserStore();

onMounted(() => {
  userStore.fetchUsers();
});
</script>

<template>
  <div>
    <p>Total users: {{ userStore.userCount }}</p>
    <p v-if="userStore.loading">Loading...</p>
    
    <ul v-else>
      <li v-for="user in userStore.activeUsers" :key="user.id">
        {{ user.firstName }} {{ user.lastName }}
      </li>
    </ul>
  </div>
</template>
```

## Vue Router

```typescript
// src/router/index.ts
import { createRouter, createWebHistory } from 'vue-router';
import type { RouteRecordRaw } from 'vue-router';

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue')
  },
  {
    path: '/users',
    name: 'Users',
    component: () => import('@/views/UsersView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/users/:id',
    name: 'UserDetail',
    component: () => import('@/views/UserDetailView.vue'),
    props: true
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

// Navigation guard
router.beforeEach((to, from, next) => {
  const isAuthenticated = /* check auth */;
  
  if (to.meta.requiresAuth && !isAuthenticated) {
    next({ name: 'Login' });
  } else {
    next();
  }
});

export default router;
```

## Estrutura de diretórios

```
src/
├── assets/           # Imagens, fontes, etc
├── components/       # Componentes reutilizáveis
│   ├── common/      # Componentes genéricos
│   └── users/       # Componentes específicos
├── composables/      # Composables (hooks)
├── layouts/          # Layouts de página
├── router/           # Configuração de rotas
├── stores/           # Pinia stores
├── services/         # Serviços de API
├── types/            # TypeScript types
├── utils/            # Utilitários
├── views/            # Páginas/Views
├── App.vue
└── main.ts

tests/
├── unit/
├── integration/
└── e2e/
```

## Testes (Vitest + Vue Test Utils)

```typescript
// tests/unit/UserCard.test.ts
import { describe, it, expect } from 'vitest';
import { mount } from '@vue/test-utils';
import UserCard from '@/components/UserCard.vue';
import type { User } from '@/types';

const mockUser: User = {
  id: '1',
  email: 'test@test.com',
  firstName: 'John',
  lastName: 'Doe',
  role: 'user',
  createdAt: new Date()
};

describe('UserCard', () => {
  it('renders user name', () => {
    const wrapper = mount(UserCard, {
      props: { user: mockUser }
    });
    
    expect(wrapper.text()).toContain('John Doe');
  });

  it('emits edit event when edit button clicked', async () => {
    const wrapper = mount(UserCard, {
      props: { user: mockUser }
    });
    
    await wrapper.find('button').trigger('click');
    
    expect(wrapper.emitted('edit')).toBeTruthy();
    expect(wrapper.emitted('edit')?.[0]).toEqual([mockUser]);
  });
});

// tests/unit/useUsers.test.ts
import { describe, it, expect, vi } from 'vitest';
import { useUsers } from '@/composables/useUsers';
import { userService } from '@/services/userService';

vi.mock('@/services/userService');

describe('useUsers', () => {
  it('fetches users successfully', async () => {
    const mockUsers = [mockUser];
    vi.mocked(userService.getAll).mockResolvedValue(mockUsers);
    
    const { users, loading, fetchUsers } = useUsers();
    
    expect(loading.value).toBe(false);
    
    await fetchUsers();
    
    expect(loading.value).toBe(false);
    expect(users.value).toEqual(mockUsers);
  });
});
```

## Formatação e Linting

### Ferramentas
- **ESLint**: Linting (com plugin Vue)
- **Prettier**: Formatação
- **TypeScript**: Type checking

### Configuração

#### .eslintrc.cjs
```javascript
module.exports = {
  root: true,
  env: {
    node: true,
  },
  extends: [
    'plugin:vue/vue3-recommended',
    'eslint:recommended',
    '@vue/typescript/recommended',
    '@vue/prettier',
  ],
  rules: {
    'vue/multi-word-component-names': 'off',
    '@typescript-eslint/no-explicit-any': 'error',
  },
};
```

### Comandos
```bash
npm run lint          # ESLint
npm run format        # Prettier
npm run type-check    # TypeScript
npm test              # Vitest
npm run test:ui       # Vitest UI
npm run test:coverage # Coverage report
```

## Boas Práticas

### Performance
- Usar `v-show` vs `v-if` apropriadamente
- Lazy loading de componentes e rotas
- `defineAsyncComponent` para componentes pesados
- Virtual scrolling para listas grandes

### Acessibilidade
- Usar atributos `aria-*` apropriados
- Labels em formulários
- Navegação por teclado
- Semantic HTML

### Composição
```vue
<!-- Preferir composição a prop drilling -->
<script setup lang="ts">
import { provide } from 'vue';
import type { User } from '@/types';

const user = ref<User>(/* ... */);
provide('currentUser', user);
</script>

<!-- Componente filho -->
<script setup lang="ts">
import { inject } from 'vue';
import type { Ref } from 'vue';
import type { User } from '@/types';

const user = inject<Ref<User>>('currentUser');
</script>
```

---

**Versão**: 2024-01
**Stack**: Vue 3.3, TypeScript 5.2, Vite 5, Pinia 2, Vue Router 4

