# GeoPy 📍

Diretório de empresas com mapa interativo, rotas e painel administrativo, construído com **FastAPI**, **Vue.js**, **SQLite** e **Leaflet**.

---

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Backend | FastAPI + Python 3.12 |
| Frontend | Vue.js 3 + Tailwind CSS |
| Banco de dados | SQLite |
| Mapa | Leaflet + OpenStreetMap |
| Rotas | Leaflet Routing Machine (OSRM) |
| Geocoding | ViaCEP + Nominatim |
| Seed de dados | Faker (pt_BR) |

---

## Estrutura do Projeto (MVC)

```
GeoPy/
├── main.py                         # Entrypoint da aplicação
├── empresas.db                     # Banco de dados SQLite (gerado automaticamente)
├── reqyuriments.txt                # Dependências Python
├── app/
│   ├── config/
│   │   └── settings.py             # Configurações globais (DB, credenciais, paths)
│   ├── models/
│   │   └── empresa.py              # Model: acesso ao banco, CRUD, seed
│   ├── controllers/
│   │   ├── view_controller.py      # Controller: rotas de páginas HTML
│   │   ├── empresa_controller.py   # Controller: API pública de empresas
│   │   └── admin_controller.py     # Controller: API protegida do admin
│   └── views/
│       ├── templates/
│       │   ├── location.html       # View: diretório público com mapa
│       │   └── admin.html          # View: painel administrativo
│       └── static/
│           └── js/
│               └── app.js          # Lógica Vue.js do frontend
```

---

## Funcionalidades

### Diretório Público (`/`)
- Lista todas as empresas cadastradas
- Ordena por proximidade ao ativar localização
- Filtro por categoria
- Mapa interativo com marcadores
- Cálculo de rota com distância e tempo estimado (OpenStreetMap)

### Painel Admin (`/admin`)
- Autenticação HTTP Basic
- Listagem de todas as empresas
- Modal para criar e editar empresas
- Busca automática de endereço por CEP (ViaCEP)
- Preenchimento automático de latitude/longitude (Nominatim)
- Exclusão de empresas

---

## Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/dsantosinfo/geopy.git
cd geopy

# 2. Crie e ative o ambiente virtual
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Linux/macOS

# 3. Instale as dependências
pip install -r reqyuriments.txt

# 4. Inicie o servidor
uvicorn main:app --reload
```

Acesse em: [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## Credenciais Admin

| Campo | Valor |
|---|---|
| Usuário | `admin` |
| Senha | `123456` |

Acesse o painel em: [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin)

---

## API Endpoints

| Método | Rota | Descrição | Auth |
|---|---|---|---|
| GET | `/` | Página do diretório | ❌ |
| GET | `/admin` | Painel administrativo | ✅ |
| GET | `/empresas` | Lista empresas (com filtros) | ❌ |
| GET | `/categorias` | Lista categorias | ❌ |
| POST | `/admin/empresas` | Cria empresa | ✅ |
| PUT | `/admin/empresas/{id}` | Atualiza empresa | ✅ |
| DELETE | `/admin/empresas/{id}` | Remove empresa | ✅ |

### Parâmetros de `/empresas`

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `lat` | float | Latitude do usuário (ordena por proximidade) |
| `lng` | float | Longitude do usuário (ordena por proximidade) |
| `categoria` | string | Filtra por categoria |

---

## Dependências

```
fastapi
uvicorn
jinja2
faker
```
