# Code Style - Python + Django

Stack: Python 3.10+, Django 4+, pytest, black, mypy, PostgreSQL

## Python

### Formatação
- **PEP 8** como base
- **Black** para formatação automática (line length: 100)
- **isort** para ordenar imports

### Type Hints
- Usar type hints em todas as funções públicas
- `mypy` no strict mode

```python
from typing import Optional, List, Dict

def process_users(
    users: List[Dict[str, str]], 
    filter_active: bool = True
) -> List[str]:
    """
    Processa lista de usuários e retorna seus nomes.
    
    Args:
        users: Lista de dicionários com dados de usuários
        filter_active: Se True, filtra apenas usuários ativos
        
    Returns:
        Lista de nomes de usuários
    """
    result: List[str] = []
    for user in users:
        if filter_active and not user.get('active'):
            continue
        result.append(user['name'])
    return result
```

## Django

### Models

#### Convenções
- Um model por conceito de negócio
- Métodos `__str__` sempre implementados
- Usar `CharField` com `choices` para enums
- Related names explícitos e no plural

```python
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(models.Model):
    """Modelo de usuário do sistema."""
    
    class Status(models.TextChoices):
        ACTIVE = 'active', _('Ativo')
        INACTIVE = 'inactive', _('Inativo')
        PENDING = 'pending', _('Pendente')
    
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Usuário')
        verbose_name_plural = _('Usuários')
    
    def __str__(self) -> str:
        return f"{self.name} ({self.email})"
    
    def activate(self) -> None:
        """Ativa o usuário."""
        self.status = self.Status.ACTIVE
        self.save(update_fields=['status', 'updated_at'])
```

### Views

#### Class-Based Views
Preferir CBVs para CRUD padrão:

```python
from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin


class UserListView(LoginRequiredMixin, ListView):
    """Lista de usuários."""
    
    model = User
    template_name = 'users/list.html'
    context_object_name = 'users'
    paginate_by = 20
    
    def get_queryset(self):
        """Filtra apenas usuários ativos."""
        return User.objects.filter(status=User.Status.ACTIVE)
```

#### Function-Based Views
Para lógica complexa ou APIs:

```python
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required


@login_required
@require_http_methods(["POST"])
def activate_user(request, user_id: int) -> JsonResponse:
    """Ativa um usuário."""
    try:
        user = User.objects.get(pk=user_id)
        user.activate()
        return JsonResponse({'status': 'success', 'user_id': user_id})
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)
```

### Serializers (Django REST Framework)

```python
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer para User."""
    
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'full_name', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def get_full_name(self, obj: User) -> str:
        """Retorna nome completo formatado."""
        return obj.name.title()
    
    def validate_email(self, value: str) -> str:
        """Valida email."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email já cadastrado.")
        return value.lower()
```

### URLs

```python
# urls.py
from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.UserListView.as_view(), name='list'),
    path('<int:pk>/', views.UserDetailView.as_view(), name='detail'),
    path('<int:user_id>/activate/', views.activate_user, name='activate'),
]
```

## Estrutura de diretórios

```
myproject/
├── apps/
│   ├── users/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   ├── tests/
│   │   │   ├── test_models.py
│   │   │   ├── test_views.py
│   │   │   └── test_serializers.py
│   │   └── migrations/
│   └── core/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── local.py
│   │   └── production.py
│   ├── urls.py
│   └── wsgi.py
├── static/
├── media/
├── requirements/
│   ├── base.txt
│   ├── local.txt
│   └── production.txt
└── manage.py
```

## Testes

### pytest + pytest-django

```python
# tests/test_models.py
import pytest
from apps.users.models import User


@pytest.mark.django_db
class TestUserModel:
    """Testes para o modelo User."""
    
    def test_create_user(self):
        """Testa criação de usuário."""
        user = User.objects.create(
            email='test@example.com',
            name='Test User'
        )
        assert user.id is not None
        assert user.status == User.Status.PENDING
    
    def test_activate_user(self):
        """Testa ativação de usuário."""
        user = User.objects.create(
            email='test@example.com',
            name='Test User'
        )
        user.activate()
        assert user.status == User.Status.ACTIVE
    
    def test_str_representation(self):
        """Testa __str__ do modelo."""
        user = User(email='test@example.com', name='Test User')
        assert str(user) == 'Test User (test@example.com)'


# tests/test_views.py
@pytest.mark.django_db
class TestUserViews:
    """Testes para views de User."""
    
    def test_list_view_requires_authentication(self, client):
        """Testa que lista requer autenticação."""
        response = client.get('/users/')
        assert response.status_code == 302  # redirect to login
    
    def test_list_view_shows_active_users(self, client, django_user_model):
        """Testa que lista mostra apenas usuários ativos."""
        # Setup
        user = django_user_model.objects.create_user(
            username='testuser',
            password='testpass'
        )
        client.force_login(user)
        
        User.objects.create(email='active@test.com', name='Active', status=User.Status.ACTIVE)
        User.objects.create(email='inactive@test.com', name='Inactive', status=User.Status.INACTIVE)
        
        # Execute
        response = client.get('/users/')
        
        # Assert
        assert response.status_code == 200
        assert 'Active' in response.content.decode()
        assert 'Inactive' not in response.content.decode()
```

## Formatação e Linting

### Ferramentas
- **Black**: Formatação de código
- **isort**: Ordenar imports
- **flake8**: Linting
- **mypy**: Type checking
- **pylint**: Análise estática

### Configuração

#### pyproject.toml
```toml
[tool.black]
line-length = 100
target-version = ['py310']
include = '\.pyi?$'

[tool.isort]
profile = "black"
line_length = 100

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_configs = true

[[tool.mypy.overrides]]
module = "django.*"
ignore_missing_imports = true
```

#### .flake8
```ini
[flake8]
max-line-length = 100
extend-ignore = E203, W503
exclude = 
    .git,
    __pycache__,
    migrations,
    venv
```

### Comandos
```bash
black .                    # Formatar código
isort .                    # Ordenar imports
flake8                     # Linting
mypy .                     # Type checking
pytest                     # Testes
pytest --cov=apps          # Testes com cobertura
```

## Boas Práticas

### Queries
```python
# ❌ Evitar N+1 queries
users = User.objects.all()
for user in users:
    print(user.profile.bio)  # query adicional por user!

# ✅ Usar select_related/prefetch_related
users = User.objects.select_related('profile').all()
for user in users:
    print(user.profile.bio)  # sem queries adicionais
```

### Segurança
- Sempre usar `{% csrf_token %}` em forms
- Validar inputs no backend
- Usar ORM (evitar SQL raw quando possível)
- Configurar ALLOWED_HOSTS, CORS, CSP

### Performance
- Usar índices de banco de dados (`db_index=True`)
- Caching com Redis/Memcached
- Celery para tasks assíncronas

---

**Versão**: 2024-01
**Stack**: Python 3.11, Django 4.2, PostgreSQL 15, pytest 7, black 23

