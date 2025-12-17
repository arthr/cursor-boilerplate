# Frontend - Angular

Stack: Angular 17+, TypeScript 5+, RxJS 7+, Standalone Components

## Stack Base
Antes de afirmar versões específicas, sempre conferir `package.json`.

**Stack esperada:**
- Angular 17+
- TypeScript 5+
- RxJS 7+
- Standalone Components (padrão no Angular 17+)
- Signals (novo sistema de reatividade)

## Convenções de Componentes

### Nomeação
- **Arquivos**: kebab-case (`user-profile.component.ts`)
- **Classes**: PascalCase com sufixo (`UserProfileComponent`)
- **Seletores**: kebab-case com prefixo (`app-user-profile`)

### Estrutura de componente
```typescript
// user-profile/user-profile.component.ts
import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';

interface User {
  id: string;
  name: string;
  email: string;
}

@Component({
  selector: 'app-user-profile',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './user-profile.component.html',
  styleUrls: ['./user-profile.component.css']
})
export class UserProfileComponent {
  @Input({ required: true }) user!: User;
  @Input() variant: 'default' | 'compact' = 'default';
  
  @Output() edit = new EventEmitter<User>();
  @Output() delete = new EventEmitter<string>();
  
  onEdit(): void {
    this.edit.emit(this.user);
  }
  
  onDelete(): void {
    if (confirm('Are you sure?')) {
      this.delete.emit(this.user.id);
    }
  }
}
```

```html
<!-- user-profile.component.html -->
<div [class]="'user-profile user-profile--' + variant">
  <h2>{{ user.name }}</h2>
  <p>{{ user.email }}</p>
  
  <div class="actions">
    <button (click)="onEdit()">Edit</button>
    <button (click)="onDelete()">Delete</button>
  </div>
</div>
```

```css
/* user-profile.component.css */
.user-profile {
  padding: 1rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
}

.user-profile--compact {
  padding: 0.5rem;
}
```

## Signals (Sistema de Reatividade Moderno)

```typescript
import { Component, signal, computed } from '@angular/core';

@Component({
  selector: 'app-counter',
  standalone: true,
  template: `
    <div>
      <p>Count: {{ count() }}</p>
      <p>Doubled: {{ doubled() }}</p>
      <button (click)="increment()">+</button>
      <button (click)="reset()">Reset</button>
    </div>
  `
})
export class CounterComponent {
  count = signal(0);
  doubled = computed(() => this.count() * 2);
  
  increment(): void {
    this.count.update(c => c + 1);
  }
  
  reset(): void {
    this.count.set(0);
  }
}
```

## Services

### Convenções
- Um service por responsabilidade
- Sufixo `Service` no nome
- `providedIn: 'root'` para singleton
- Usar Signals ou RxJS conforme necessário

```typescript
// services/user.service.ts
import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';

export interface User {
  id: string;
  name: string;
  email: string;
}

@Injectable({
  providedIn: 'root'
})
export class UserService {
  private apiUrl = 'https://api.example.com';
  
  // State com Signals
  users = signal<User[]>([]);
  loading = signal(false);
  
  constructor(private http: HttpClient) {}
  
  getUsers(): Observable<User[]> {
    this.loading.set(true);
    
    return this.http.get<User[]>(`${this.apiUrl}/users`).pipe(
      tap(users => {
        this.users.set(users);
        this.loading.set(false);
      })
    );
  }
  
  getUserById(id: string): Observable<User> {
    return this.http.get<User>(`${this.apiUrl}/users/${id}`);
  }
  
  createUser(userData: Omit<User, 'id'>): Observable<User> {
    return this.http.post<User>(`${this.apiUrl}/users`, userData).pipe(
      tap(user => {
        this.users.update(users => [...users, user]);
      })
    );
  }
  
  updateUser(id: string, updates: Partial<User>): Observable<User> {
    return this.http.put<User>(`${this.apiUrl}/users/${id}`, updates).pipe(
      tap(updated => {
        this.users.update(users =>
          users.map(u => u.id === id ? updated : u)
        );
      })
    );
  }
  
  deleteUser(id: string): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/users/${id}`).pipe(
      tap(() => {
        this.users.update(users => users.filter(u => u.id !== id));
      })
    );
  }
}
```

### Usando Service em componente
```typescript
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { UserService } from './services/user.service';

@Component({
  selector: 'app-user-list',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div>
      <p *ngIf="userService.loading()">Loading...</p>
      
      <ul *ngIf="!userService.loading()">
        <li *ngFor="let user of userService.users()">
          {{ user.name }}
        </li>
      </ul>
    </div>
  `
})
export class UserListComponent implements OnInit {
  constructor(public userService: UserService) {}
  
  ngOnInit(): void {
    this.userService.getUsers().subscribe();
  }
}
```

## Roteamento

```typescript
// app.routes.ts
import { Routes } from '@angular/router';
import { HomeComponent } from './pages/home/home.component';
import { UserListComponent } from './pages/users/user-list.component';
import { UserDetailComponent } from './pages/users/user-detail.component';
import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: '', component: HomeComponent },
  {
    path: 'users',
    canActivate: [authGuard],
    children: [
      { path: '', component: UserListComponent },
      { path: ':id', component: UserDetailComponent }
    ]
  },
  // Lazy loading
  {
    path: 'admin',
    loadChildren: () => import('./admin/admin.routes').then(m => m.ADMIN_ROUTES)
  },
  { path: '**', redirectTo: '' }
];

// main.ts
import { bootstrapApplication } from '@angular/platform-browser';
import { provideRouter } from '@angular/router';
import { provideHttpClient } from '@angular/common/http';
import { AppComponent } from './app/app.component';
import { routes } from './app/app.routes';

bootstrapApplication(AppComponent, {
  providers: [
    provideRouter(routes),
    provideHttpClient()
  ]
});
```

### Navegação
```typescript
import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { RouterLink, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterLink, RouterOutlet],
  template: `
    <nav>
      <a routerLink="/">Home</a>
      <a routerLink="/users" routerLinkActive="active">Users</a>
      <button (click)="navigateToUsers()">Go to Users</button>
    </nav>
    
    <router-outlet></router-outlet>
  `
})
export class AppComponent {
  constructor(private router: Router) {}
  
  navigateToUsers(): void {
    this.router.navigate(['/users']);
  }
}
```

## Forms

### Reactive Forms (recomendado)
```typescript
import { Component } from '@angular/core';
import { FormBuilder, FormGroup, Validators, ReactiveFormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-user-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <form [formGroup]="userForm" (ngSubmit)="onSubmit()">
      <div>
        <label for="name">Name</label>
        <input id="name" formControlName="name" />
        <div *ngIf="userForm.get('name')?.invalid && userForm.get('name')?.touched">
          Name is required
        </div>
      </div>
      
      <div>
        <label for="email">Email</label>
        <input id="email" type="email" formControlName="email" />
        <div *ngIf="userForm.get('email')?.invalid && userForm.get('email')?.touched">
          Valid email is required
        </div>
      </div>
      
      <button type="submit" [disabled]="userForm.invalid">
        Submit
      </button>
    </form>
  `
})
export class UserFormComponent {
  userForm: FormGroup;
  
  constructor(private fb: FormBuilder) {
    this.userForm = this.fb.group({
      name: ['', [Validators.required, Validators.minLength(2)]],
      email: ['', [Validators.required, Validators.email]]
    });
  }
  
  onSubmit(): void {
    if (this.userForm.valid) {
      console.log(this.userForm.value);
    }
  }
}
```

## RxJS Patterns

### Subscription Management
```typescript
import { Component, OnDestroy } from '@angular/core';
import { Subject, takeUntil } from 'rxjs';
import { UserService } from './services/user.service';

@Component({
  selector: 'app-user-list',
  template: `...`
})
export class UserListComponent implements OnDestroy {
  private destroy$ = new Subject<void>();
  users: User[] = [];
  
  constructor(private userService: UserService) {
    this.userService.getUsers()
      .pipe(takeUntil(this.destroy$))
      .subscribe(users => {
        this.users = users;
      });
  }
  
  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }
}
```

### Async Pipe (preferido)
```typescript
import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Observable } from 'rxjs';
import { UserService, User } from './services/user.service';

@Component({
  selector: 'app-user-list',
  standalone: true,
  imports: [CommonModule],
  template: `
    <ul *ngIf="users$ | async as users">
      <li *ngFor="let user of users">
        {{ user.name }}
      </li>
    </ul>
  `
})
export class UserListComponent {
  users$: Observable<User[]>;
  
  constructor(private userService: UserService) {
    this.users$ = this.userService.getUsers();
  }
}
```

## Estrutura de diretórios

```
src/
├── app/
│   ├── components/      # Componentes reutilizáveis
│   ├── pages/           # Páginas/Views
│   ├── services/        # Services
│   ├── guards/          # Route guards
│   ├── interceptors/    # HTTP interceptors
│   ├── pipes/           # Custom pipes
│   ├── directives/      # Custom directives
│   ├── models/          # Interfaces/types
│   ├── app.component.ts
│   ├── app.routes.ts
│   └── app.config.ts
├── assets/              # Assets estáticos
├── environments/        # Environment configs
└── main.ts
```

## Pipes

```typescript
// pipes/full-name.pipe.ts
import { Pipe, PipeTransform } from '@angular/core';

interface User {
  firstName: string;
  lastName: string;
}

@Pipe({
  name: 'fullName',
  standalone: true
})
export class FullNamePipe implements PipeTransform {
  transform(user: User): string {
    return `${user.firstName} ${user.lastName}`;
  }
}

// Uso
<p>{{ user | fullName }}</p>
```

## Directives

```typescript
// directives/highlight.directive.ts
import { Directive, ElementRef, HostListener, Input } from '@angular/core';

@Directive({
  selector: '[appHighlight]',
  standalone: true
})
export class HighlightDirective {
  @Input() appHighlight = 'yellow';
  
  constructor(private el: ElementRef) {}
  
  @HostListener('mouseenter') onMouseEnter(): void {
    this.highlight(this.appHighlight);
  }
  
  @HostListener('mouseleave') onMouseLeave(): void {
    this.highlight('');
  }
  
  private highlight(color: string): void {
    this.el.nativeElement.style.backgroundColor = color;
  }
}

// Uso
<p appHighlight="lightblue">Hover me!</p>
```

## HTTP Interceptors

```typescript
// interceptors/auth.interceptor.ts
import { HttpInterceptorFn } from '@angular/common/http';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = localStorage.getItem('token');
  
  if (token) {
    const cloned = req.clone({
      headers: req.headers.set('Authorization', `Bearer ${token}`)
    });
    return next(cloned);
  }
  
  return next(req);
};

// app.config.ts
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { authInterceptor } from './interceptors/auth.interceptor';

export const appConfig = {
  providers: [
    provideHttpClient(
      withInterceptors([authInterceptor])
    )
  ]
};
```

## Testing

### Component Test
```typescript
// user-profile.component.spec.ts
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { UserProfileComponent } from './user-profile.component';

describe('UserProfileComponent', () => {
  let component: UserProfileComponent;
  let fixture: ComponentFixture<UserProfileComponent>;
  
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [UserProfileComponent]
    }).compileComponents();
    
    fixture = TestBed.createComponent(UserProfileComponent);
    component = fixture.componentInstance;
  });
  
  it('should create', () => {
    expect(component).toBeTruthy();
  });
  
  it('should display user name', () => {
    component.user = { id: '1', name: 'John Doe', email: 'john@test.com' };
    fixture.detectChanges();
    
    const compiled = fixture.nativeElement;
    expect(compiled.querySelector('h2')?.textContent).toContain('John Doe');
  });
  
  it('should emit edit event', () => {
    component.user = { id: '1', name: 'John', email: 'john@test.com' };
    let emittedUser: any;
    
    component.edit.subscribe((user) => {
      emittedUser = user;
    });
    
    component.onEdit();
    
    expect(emittedUser).toEqual(component.user);
  });
});
```

### Service Test
```typescript
// user.service.spec.ts
import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';
import { UserService } from './user.service';

describe('UserService', () => {
  let service: UserService;
  let httpMock: HttpTestingController;
  
  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [UserService]
    });
    
    service = TestBed.inject(UserService);
    httpMock = TestBed.inject(HttpTestingController);
  });
  
  afterEach(() => {
    httpMock.verify();
  });
  
  it('should fetch users', () => {
    const mockUsers = [
      { id: '1', name: 'John', email: 'john@test.com' }
    ];
    
    service.getUsers().subscribe(users => {
      expect(users).toEqual(mockUsers);
    });
    
    const req = httpMock.expectOne(`${service['apiUrl']}/users`);
    expect(req.request.method).toBe('GET');
    req.flush(mockUsers);
  });
});
```

## Comandos essenciais

```bash
ng serve                  # Dev server
ng build                  # Build de produção
ng test                   # Testes (Karma/Jasmine)
ng lint                   # ESLint
ng generate component X   # Gerar componente
ng generate service X     # Gerar service
```

---

**Versão**: 2024-01
**Stack**: Angular 17, TypeScript 5, RxJS 7, Standalone Components, Signals

