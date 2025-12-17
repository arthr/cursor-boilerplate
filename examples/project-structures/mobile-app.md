# Estrutura de Projeto - Mobile App

Exemplo de estrutura de projeto mobile com React Native.

## Overview

**Stack**:
- Framework: React Native + Expo
- Linguagem: TypeScript
- State: Zustand
- Navegação: React Navigation
- Estilização: NativeWind (Tailwind for React Native)
- Backend: Supabase / Firebase

---

## Estrutura de Diretórios

```
project-root/
├── .cursor/
│   ├── mcp.json
│   └── rules/
│       ├── core/
│       ├── code-style/
│       ├── mobile/
│       ├── git/
│       ├── task-execute/
│       ├── task-planning/
│       └── docs-workflow/
│
├── docs/
│   ├── 00-start-here/
│   │   ├── index.md
│   │   ├── setup-local.md
│   │   └── estrutura-do-projeto.md
│   ├── 01-features/
│   ├── 02-arquitetura/
│   └── 99-apendice/
│
├── steering/
│   ├── product.md
│   ├── tech.md
│   └── structure.md
│
├── tasks/
│   └── task-feat-*/
│
├── src/
│   ├── screens/
│   │   ├── HomeScreen.tsx
│   │   ├── ProfileScreen.tsx
│   │   └── SettingsScreen.tsx
│   │
│   ├── components/
│   │   ├── ui/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   └── Card.tsx
│   │   ├── navigation/
│   │   │   └── TabBar.tsx
│   │   └── features/
│   │       └── user/
│   │           ├── UserCard.tsx
│   │           └── UserList.tsx
│   │
│   ├── navigation/
│   │   ├── RootNavigator.tsx
│   │   ├── AppNavigator.tsx
│   │   ├── AuthNavigator.tsx
│   │   └── types.ts
│   │
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useUser.ts
│   │   └── useTheme.ts
│   │
│   ├── stores/
│   │   ├── authStore.ts
│   │   ├── userStore.ts
│   │   └── appStore.ts
│   │
│   ├── services/
│   │   ├── api.ts
│   │   ├── auth.ts
│   │   ├── storage.ts
│   │   └── notifications.ts
│   │
│   ├── types/
│   │   ├── user.ts
│   │   ├── auth.ts
│   │   └── navigation.ts
│   │
│   ├── utils/
│   │   ├── formatting.ts
│   │   ├── validation.ts
│   │   └── constants.ts
│   │
│   ├── theme/
│   │   ├── colors.ts
│   │   ├── spacing.ts
│   │   └── typography.ts
│   │
│   └── App.tsx
│
├── assets/
│   ├── images/
│   ├── fonts/
│   └── icons/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── .gitignore
├── .env.example
├── app.json
├── babel.config.js
├── package.json
├── tsconfig.json
└── README.md
```

---

## Adaptando Cursor Rules

### 1. Criar Mobile Rule

Crie `.cursor/rules/mobile/RULE.md`:

```markdown
---
description: "Always apply: mobile (React Native / Expo)"
alwaysApply: true
---

# Mobile - React Native + Expo

## Stack
- React Native + Expo SDK 49+
- TypeScript 5+
- React Navigation 6
- NativeWind (Tailwind)
- Zustand (state)

## Convenções de Componentes
- Componentes: PascalCase, exports nomeados
- Screens: sufixo `Screen` (HomeScreen.tsx)
- Props: interface com sufixo `Props`

## Estrutura
```
src/
├── screens/      # Telas navegáveis
├── components/   # Componentes reutilizáveis
├── navigation/   # Configuração de navegação
├── hooks/        # Custom hooks
├── stores/       # Zustand stores
├── services/     # APIs, storage, etc
└── types/        # TypeScript types
```

## React Native específico
- Usar View, Text, ScrollView (não div, span)
- Styles com StyleSheet ou NativeWind
- SafeAreaView para iOS notch
- Platform-specific code quando necessário

## Performance
- Usar FlatList/SectionList para listas longas
- Lazy load de imagens
- Memoization com React.memo/useMemo
- Evitar re-renders desnecessários

## Navegação
```typescript
import { useNavigation } from '@react-navigation/native';
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';

type HomeScreenNavigationProp = NativeStackNavigationProp<RootStackParamList, 'Home'>;

export function HomeScreen() {
  const navigation = useNavigation<HomeScreenNavigationProp>();
  
  return (
    <View>
      <Button onPress={() => navigation.navigate('Profile')}>
        Go to Profile
      </Button>
    </View>
  );
}
```

## NativeWind (Tailwind)
```tsx
<View className="flex-1 items-center justify-center bg-white p-4">
  <Text className="text-2xl font-bold text-gray-800">
    Hello World
  </Text>
</View>
```

## Storage
```typescript
import AsyncStorage from '@react-native-async-storage/async-storage';

// Salvar
await AsyncStorage.setItem('@user', JSON.stringify(user));

// Carregar
const userJson = await AsyncStorage.getItem('@user');
const user = userJson ? JSON.parse(userJson) : null;
```

## Dependências
- Não adicionar libs nativas sem necessidade real
- Preferir bibliotecas mantidas pelo Expo quando possível
- Documentar dependências nativas (requer rebuild)
```

---

### 2. Code Style

Adapte `.cursor/rules/code-style/RULE.md` para React Native:

```markdown
## React Native

### Componentes
- Usar componentes nativos: View, Text, ScrollView, etc
- SafeAreaView para iOS notch/home indicator
- Platform-specific code: Platform.OS === 'ios'

### Exemplo
```tsx
import { View, Text, StyleSheet, Platform } from 'react-native';
import type { ViewStyle } from 'react-native';

interface CardProps {
  title: string;
  subtitle?: string;
}

export function Card({ title, subtitle }: CardProps) {
  return (
    <View style={styles.card}>
      <Text style={styles.title}>{title}</Text>
      {subtitle && <Text style={styles.subtitle}>{subtitle}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    padding: 16,
    backgroundColor: 'white',
    borderRadius: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3, // Android
  },
  title: {
    fontSize: 18,
    fontWeight: 'bold',
  },
  subtitle: {
    fontSize: 14,
    color: '#666',
    marginTop: 4,
  },
});
```

### Performance
- FlatList para listas longas (não map)
- Image: usar FastImage ou Expo Image
- Evitar operações pesadas na thread principal
```

---

## Navigation Types

```typescript
// src/navigation/types.ts
import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import type { BottomTabNavigationProp } from '@react-navigation/bottom-tabs';

export type RootStackParamList = {
  Auth: undefined;
  App: undefined;
};

export type AuthStackParamList = {
  Login: undefined;
  Register: undefined;
  ForgotPassword: undefined;
};

export type AppTabParamList = {
  Home: undefined;
  Profile: undefined;
  Settings: undefined;
};

// Helper types
export type HomeScreenNavigationProp = NativeStackNavigationProp<AppTabParamList, 'Home'>;
```

---

## Comandos Úteis

```bash
# Instalar dependências
npm install

# Dev
npx expo start

# iOS
npx expo start --ios

# Android
npx expo start --android

# Build
eas build --platform ios
eas build --platform android

# Testes
npm test

# Lint
npm run lint

# Type check
npm run type-check
```

---

## Configuração Expo (app.json)

```json
{
  "expo": {
    "name": "MyApp",
    "slug": "my-app",
    "version": "1.0.0",
    "orientation": "portrait",
    "icon": "./assets/icon.png",
    "userInterfaceStyle": "automatic",
    "splash": {
      "image": "./assets/splash.png",
      "resizeMode": "contain",
      "backgroundColor": "#ffffff"
    },
    "assetBundlePatterns": [
      "**/*"
    ],
    "ios": {
      "supportsTablet": true,
      "bundleIdentifier": "com.mycompany.myapp"
    },
    "android": {
      "adaptiveIcon": {
        "foregroundImage": "./assets/adaptive-icon.png",
        "backgroundColor": "#ffffff"
      },
      "package": "com.mycompany.myapp"
    },
    "plugins": [
      "expo-router"
    ]
  }
}
```

---

## Notas

### Vantagens desta estrutura
- ✅ Separação clara por tipo (screens, components, services)
- ✅ Navegação tipada com TypeScript
- ✅ Fácil de testar
- ✅ Escalável

### Considerações
- React Native tem particularidades (não é web)
- Libs nativas requerem rebuild após instalação
- Testar em dispositivos reais é essencial
- Performance é crítica em mobile

---

## Referências
- [React Native](https://reactnative.dev/)
- [Expo](https://expo.dev/)
- [React Navigation](https://reactnavigation.org/)
- [NativeWind](https://www.nativewind.dev/)

