# Code Style - Node.js + Express

Stack: Node.js 18+, Express 4+, TypeScript 5+, Jest, PostgreSQL/MongoDB

## TypeScript

### Configuração
- `strict: true`
- Usar type hints em todas as funções públicas
- Interfaces para objetos de domínio
- Types para utilities

```typescript
// tsconfig.json essencial
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "commonjs",
    "lib": ["ES2022"],
    "outDir": "./dist",
    "rootDir": "./src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true
  }
}
```

### Tipos
```typescript
// Interfaces para entidades de domínio
interface User {
  id: string;
  email: string;
  name: string;
  createdAt: Date;
}

// Types para DTOs e utilitários
type CreateUserDTO = Omit<User, 'id' | 'createdAt'>;
type UpdateUserDTO = Partial<CreateUserDTO>;

// Enums para constantes
enum UserStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  PENDING = 'pending'
}
```

## Express

### Estrutura básica

```typescript
// src/app.ts
import express, { Application } from 'express';
import helmet from 'helmet';
import cors from 'cors';
import { errorHandler } from './middlewares/errorHandler';
import userRoutes from './routes/userRoutes';

export function createApp(): Application {
  const app = express();

  // Middlewares globais
  app.use(helmet());
  app.use(cors());
  app.use(express.json());
  app.use(express.urlencoded({ extended: true }));

  // Routes
  app.use('/api/users', userRoutes);

  // Error handling (último middleware)
  app.use(errorHandler);

  return app;
}

// src/server.ts
import { createApp } from './app';

const PORT = process.env.PORT || 3000;
const app = createApp();

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

### Controllers

```typescript
// src/controllers/userController.ts
import { Request, Response, NextFunction } from 'express';
import { userService } from '../services/userService';
import { CreateUserDTO } from '../types';
import { AppError } from '../utils/AppError';

export class UserController {
  async create(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      const userData: CreateUserDTO = req.body;
      const user = await userService.create(userData);
      res.status(201).json({ data: user });
    } catch (error) {
      next(error);
    }
  }

  async getById(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      const { id } = req.params;
      const user = await userService.findById(id);
      
      if (!user) {
        throw new AppError('User not found', 404);
      }
      
      res.json({ data: user });
    } catch (error) {
      next(error);
    }
  }

  async list(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      const { page = 1, limit = 10 } = req.query;
      const users = await userService.findAll(Number(page), Number(limit));
      res.json({ data: users });
    } catch (error) {
      next(error);
    }
  }

  async update(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      const { id } = req.params;
      const updates: UpdateUserDTO = req.body;
      const user = await userService.update(id, updates);
      res.json({ data: user });
    } catch (error) {
      next(error);
    }
  }

  async delete(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      const { id } = req.params;
      await userService.delete(id);
      res.status(204).send();
    } catch (error) {
      next(error);
    }
  }
}

export const userController = new UserController();
```

### Services (lógica de negócio)

```typescript
// src/services/userService.ts
import { User, CreateUserDTO, UpdateUserDTO } from '../types';
import { userRepository } from '../repositories/userRepository';
import { AppError } from '../utils/AppError';

class UserService {
  async create(data: CreateUserDTO): Promise<User> {
    // Validação
    const existingUser = await userRepository.findByEmail(data.email);
    if (existingUser) {
      throw new AppError('Email already in use', 400);
    }

    // Criação
    const user = await userRepository.create(data);
    return user;
  }

  async findById(id: string): Promise<User | null> {
    return userRepository.findById(id);
  }

  async findAll(page: number, limit: number): Promise<User[]> {
    return userRepository.findAll(page, limit);
  }

  async update(id: string, data: UpdateUserDTO): Promise<User> {
    const user = await userRepository.findById(id);
    if (!user) {
      throw new AppError('User not found', 404);
    }

    return userRepository.update(id, data);
  }

  async delete(id: string): Promise<void> {
    const user = await userRepository.findById(id);
    if (!user) {
      throw new AppError('User not found', 404);
    }

    await userRepository.delete(id);
  }
}

export const userService = new UserService();
```

### Routes

```typescript
// src/routes/userRoutes.ts
import { Router } from 'express';
import { userController } from '../controllers/userController';
import { authenticate } from '../middlewares/auth';
import { validateRequest } from '../middlewares/validation';
import { createUserSchema, updateUserSchema } from '../schemas/userSchemas';

const router = Router();

router.post(
  '/',
  authenticate,
  validateRequest(createUserSchema),
  (req, res, next) => userController.create(req, res, next)
);

router.get(
  '/',
  authenticate,
  (req, res, next) => userController.list(req, res, next)
);

router.get(
  '/:id',
  authenticate,
  (req, res, next) => userController.getById(req, res, next)
);

router.put(
  '/:id',
  authenticate,
  validateRequest(updateUserSchema),
  (req, res, next) => userController.update(req, res, next)
);

router.delete(
  '/:id',
  authenticate,
  (req, res, next) => userController.delete(req, res, next)
);

export default router;
```

### Middlewares

```typescript
// src/middlewares/errorHandler.ts
import { Request, Response, NextFunction } from 'express';
import { AppError } from '../utils/AppError';

export function errorHandler(
  error: Error,
  req: Request,
  res: Response,
  next: NextFunction
): void {
  if (error instanceof AppError) {
    res.status(error.statusCode).json({
      status: 'error',
      message: error.message,
    });
    return;
  }

  console.error('Unhandled error:', error);
  res.status(500).json({
    status: 'error',
    message: 'Internal server error',
  });
}

// src/middlewares/auth.ts
import { Request, Response, NextFunction } from 'express';
import jwt from 'jsonwebtoken';
import { AppError } from '../utils/AppError';

export async function authenticate(
  req: Request,
  res: Response,
  next: NextFunction
): Promise<void> {
  try {
    const token = req.headers.authorization?.replace('Bearer ', '');
    
    if (!token) {
      throw new AppError('No token provided', 401);
    }

    const decoded = jwt.verify(token, process.env.JWT_SECRET!);
    req.user = decoded;
    next();
  } catch (error) {
    next(new AppError('Invalid token', 401));
  }
}
```

## Estrutura de diretórios

```
src/
├── controllers/      # Handlers de rotas
├── services/         # Lógica de negócio
├── repositories/     # Acesso a dados
├── middlewares/      # Middlewares Express
├── routes/           # Definição de rotas
├── models/           # Models de dados (ORM)
├── types/            # TypeScript types/interfaces
├── schemas/          # Validação (Zod, Joi)
├── utils/            # Utilitários
├── config/           # Configurações
├── app.ts            # Setup do Express
└── server.ts         # Entry point

tests/
├── unit/
├── integration/
└── e2e/
```

## Validação (Zod)

```typescript
// src/schemas/userSchemas.ts
import { z } from 'zod';

export const createUserSchema = z.object({
  body: z.object({
    email: z.string().email(),
    name: z.string().min(2).max(100),
    password: z.string().min(8),
  }),
});

export const updateUserSchema = z.object({
  body: z.object({
    email: z.string().email().optional(),
    name: z.string().min(2).max(100).optional(),
  }),
});

// src/middlewares/validation.ts
import { Request, Response, NextFunction } from 'express';
import { AnyZodObject } from 'zod';
import { AppError } from '../utils/AppError';

export function validateRequest(schema: AnyZodObject) {
  return async (req: Request, res: Response, next: NextFunction) => {
    try {
      await schema.parseAsync({
        body: req.body,
        query: req.query,
        params: req.params,
      });
      next();
    } catch (error) {
      next(new AppError('Validation error', 400));
    }
  };
}
```

## Testes (Jest)

```typescript
// tests/unit/services/userService.test.ts
import { userService } from '../../../src/services/userService';
import { userRepository } from '../../../src/repositories/userRepository';
import { AppError } from '../../../src/utils/AppError';

jest.mock('../../../src/repositories/userRepository');

describe('UserService', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('create', () => {
    it('should create a user successfully', async () => {
      const userData = { email: 'test@test.com', name: 'Test User' };
      const mockUser = { id: '1', ...userData, createdAt: new Date() };

      (userRepository.findByEmail as jest.Mock).mockResolvedValue(null);
      (userRepository.create as jest.Mock).mockResolvedValue(mockUser);

      const result = await userService.create(userData);

      expect(result).toEqual(mockUser);
      expect(userRepository.findByEmail).toHaveBeenCalledWith(userData.email);
      expect(userRepository.create).toHaveBeenCalledWith(userData);
    });

    it('should throw error if email already exists', async () => {
      const userData = { email: 'test@test.com', name: 'Test User' };

      (userRepository.findByEmail as jest.Mock).mockResolvedValue({ id: '1' });

      await expect(userService.create(userData)).rejects.toThrow(AppError);
      await expect(userService.create(userData)).rejects.toThrow('Email already in use');
    });
  });
});
```

## Formatação e Linting

### Ferramentas
- **ESLint**: Linting
- **Prettier**: Formatação
- **TypeScript**: Type checking

### Configuração

#### .eslintrc.json
```json
{
  "parser": "@typescript-eslint/parser",
  "extends": [
    "eslint:recommended",
    "plugin:@typescript-eslint/recommended",
    "prettier"
  ],
  "rules": {
    "@typescript-eslint/no-explicit-any": "error",
    "@typescript-eslint/explicit-function-return-type": "warn",
    "no-console": ["warn", { "allow": ["error"] }]
  }
}
```

### Comandos
```bash
npm run lint          # ESLint
npm run format        # Prettier
npm run type-check    # TypeScript
npm test              # Jest
npm run test:watch    # Jest watch mode
npm run test:coverage # Coverage report
```

## Boas Práticas

### Variáveis de ambiente
```typescript
// src/config/env.ts
import { z } from 'zod';

const envSchema = z.object({
  NODE_ENV: z.enum(['development', 'test', 'production']),
  PORT: z.string().default('3000'),
  DATABASE_URL: z.string(),
  JWT_SECRET: z.string(),
});

export const env = envSchema.parse(process.env);
```

### Error handling
```typescript
// src/utils/AppError.ts
export class AppError extends Error {
  constructor(
    public message: string,
    public statusCode: number = 400
  ) {
    super(message);
    this.name = 'AppError';
  }
}
```

### Logging
```typescript
// Usar winston ou pino
import winston from 'winston';

export const logger = winston.createLogger({
  level: 'info',
  format: winston.format.json(),
  transports: [
    new winston.transports.File({ filename: 'error.log', level: 'error' }),
    new winston.transports.File({ filename: 'combined.log' }),
  ],
});
```

---

**Versão**: 2024-01
**Stack**: Node.js 20, Express 4.18, TypeScript 5.2, Jest 29, PostgreSQL 15

