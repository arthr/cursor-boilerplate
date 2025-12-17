# Code Style - React + TypeScript

Stack: React 18+, TypeScript 5+, Tailwind CSS, Zustand (state management)

## React

### Componentes
- Componentes sempre **funcionais** (hooks).
- **Exports nomeados** (evitar default export).
- Props tipadas com `interface`.
- Componentes pequenos e focados (ideal: < 200 linhas).
- Preferir **composição** a herança.

Exemplo:

```tsx
interface ButtonProps {
  label: string;
  onClick: () => void;
  disabled?: boolean;
  variant?: 'primary' | 'secondary';
}

export function Button({ 
  label, 
  onClick, 
  disabled = false,
  variant = 'primary' 
}: ButtonProps) {
  return (
    <button 
      onClick={onClick} 
      disabled={disabled}
      className={`btn btn-${variant}`}
    >
      {label}
    </button>
  );
}
```

### Organização de arquivos
```
components/
  ├── Button/
  │   ├── Button.tsx
  │   ├── Button.test.tsx
  │   └── index.ts (re-export)
```

## TypeScript

### Configuração
- Manter `strict: true` no tsconfig.json.
- Evitar `any`; usar `unknown` quando tipo é realmente desconhecido.
- **Interfaces** para objetos; **types** para unions/primitivos.
- Tipar explicitamente boundaries (ex.: payloads de API, eventos, props de componentes raiz).

### Tipos
```tsx
// Interfaces para objetos
interface User {
  id: string;
  name: string;
  email: string;
}

// Types para unions e primitivos
type Status = 'idle' | 'loading' | 'success' | 'error';
type UserId = string;

// Evitar any
function processData(data: unknown) {
  if (typeof data === 'string') {
    // usar data como string
  }
}
```

## Hooks

### Convenções
- Prefixo `use` obrigatório.
- Retornar **objeto nomeado** (evitar array quando houver muitos valores).
- Se o hook ficar complexo, documentar com JSDoc.

Exemplo:

```tsx
/**
 * Hook para gerenciar ações do jogo.
 * @returns Objeto com ações disponíveis
 */
export function useGameActions() {
  const startGame = useGameStore(s => s.startGame);
  const resetGame = useGameStore(s => s.resetGame);
  const pauseGame = useGameStore(s => s.pauseGame);

  return { startGame, resetGame, pauseGame };
}

// Uso:
const { startGame, resetGame } = useGameActions();
```

## Zustand (State Management)

### Stores
- Preferir **seletores granulares** (`useStore(s => s.x)`) para evitar re-render.
- Evitar desestruturar store dentro de loops/callbacks.
- Estado deve ser **imutável** e **serializável**.

Exemplo:

```tsx
// ❌ Evitar (re-render a cada mudança no store)
const store = useGameStore();

// ✅ Preferir (re-render apenas quando count muda)
const count = useGameStore(s => s.count);
const increment = useGameStore(s => s.increment);

// Store definition
interface GameStore {
  count: number;
  increment: () => void;
}

export const useGameStore = create<GameStore>((set) => ({
  count: 0,
  increment: () => set(state => ({ count: state.count + 1 })),
}));
```

## Tailwind CSS

### Convenções
- **Tailwind-first**: usar classes utilitárias sempre que possível.
- Evitar CSS customizado fora do padrão do projeto.
- Agrupar classes logicamente (layout, spacing, colors, states).

```tsx
// ✅ Bem organizado
<div className="flex items-center gap-4 p-4 bg-white rounded-lg shadow-md hover:shadow-lg">

// ❌ Evitar misturar demais
<div className="p-4 flex bg-white gap-4 rounded-lg items-center shadow-md hover:shadow-lg">
```

### Responsive
```tsx
<div className="w-full md:w-1/2 lg:w-1/3">
  {/* mobile-first approach */}
</div>
```

## Arquitetura (camadas)

```
components/     # UI pura
  └─ Button.tsx
hooks/          # Bridge entre UI e state
  └─ useGameActions.ts
stores/         # Estado global (Zustand)
  └─ gameStore.ts
core/           # Lógica pura, determinística
  └─ utils/
  └─ adapters/
```

Fluxo:
```
components -> hooks -> stores -> core/utils -> adapters/infra
```

## Testes

### Ferramentas
- Jest / Vitest
- React Testing Library
- Playwright (E2E)

### Convenções
```tsx
// Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('should render label', () => {
    render(<Button label="Click me" onClick={() => {}} />);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  it('should call onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button label="Click" onClick={handleClick} />);
    fireEvent.click(screen.getByText('Click'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

## Formatação e Linting

### Ferramentas
- **ESLint**: Linting
- **Prettier**: Formatação
- **TypeScript**: Type checking

### Comandos
```bash
npm run lint       # ESLint
npm run format     # Prettier
npm run type-check # TypeScript
```

### Configuração recomendada (.eslintrc)
```json
{
  "extends": [
    "eslint:recommended",
    "plugin:react/recommended",
    "plugin:react-hooks/recommended",
    "plugin:@typescript-eslint/recommended"
  ],
  "rules": {
    "react/react-in-jsx-scope": "off",
    "@typescript-eslint/no-explicit-any": "error"
  }
}
```

## Boas práticas

### Performance
- Usar `React.memo()` para componentes pesados
- `useMemo()` e `useCallback()` quando necessário (não prematuramente)
- Lazy loading de componentes: `React.lazy()`

### Acessibilidade
- Sempre usar atributos `aria-*` em componentes interativos
- Labels em formulários
- Navegação por teclado

### Segurança
- Sanitizar inputs de usuário
- Usar Content Security Policy
- Validar no backend (nunca confiar apenas em frontend)

---

**Versão**: 2024-01 (atualizar conforme stack evolui)
**Stack**: React 18.2, TypeScript 5.2, Vite 5, Tailwind 4, Zustand 4.5

