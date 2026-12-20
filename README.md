# Embalaje3D

Aplicación de escritorio en **Python**, **Kivy** y **Google OR-Tools** para gestionar paquetes y optimizar su carga dentro de contenedores, con una vista de simulación 3D interactiva.

## Requisitos

- **Python 3.11** (recomendado; probado con Python 3.11.9)
- **Kivy** (`kivy[base]`)
- **Google OR-Tools** (`ortools`)

## Instalación

1. **Crear el entorno virtual**

   ```powershell
   python -m venv kivy_env
   ```

2. **Activar el entorno virtual (PowerShell)**

   ```powershell
   .\kivy_env\Scripts\Activate.ps1
   ```

3. **Actualizar `pip`, `setuptools` y `wheel`**

   ```powershell
   python -m pip install --upgrade pip setuptools wheel
   ```

4. **Instalar dependencias**

   ```powershell
   pip install "kivy[base]" ortools
   ```

## Ejecución

Con el entorno virtual activado:

```powershell
python main.py
```

O directamente sin activarlo:

```powershell
.\kivy_env\Scripts\python.exe main.py
```

## Pruebas automatizadas

El proyecto incluye una suite de pruebas con `unittest` en `tests/test_embalaje3d.py` que cubre:

- Creación de tablas (`inicializar_db`) y operaciones CRUD de paquetes sobre una base de datos temporal.
- Validación de que `data/carga_contenedores.db` sea una base de datos SQLite válida con las tablas `paquetes` y `contenedores`.
- Registro de pantallas (`login`, `home`, `carga`, `admin`, `simulator`).
- Optimización de carga con OR-Tools (`optimizar_carga`) respetando el volumen del contenedor.
- Carga y validación de paquetes en `SimuladorScreen` (3 y 4 elementos) y formato de vértices/índices en `Simulador3D`.

Para ejecutar las pruebas:

```powershell
.\kivy_env\Scripts\python.exe -m unittest discover -s tests -v
```

## Estructura principal

```text
Embalaje3D/
├── main.py                      # Punto de entrada y navegación de pantallas
├── functions_db.py              # Inicialización y CRUD sobre SQLite
├── cargacontenedores.kv         # Diseño de la pantalla de login
├── data/
│   └── carga_contenedores.db    # Base de datos SQLite (tablas paquetes y contenedores)
├── screens/
│   ├── home.kv                  # Diseño del menú principal
│   ├── pantalla_identificate.py # Pantalla de inicio de sesión
│   ├── pantalla_inicio.py       # Pantalla principal
│   ├── pantalla_admin.py        # Gestión de paquetes
│   ├── pantalla_carga.py        # Formulario de carga y optimización (OR-Tools)
│   └── pantalla_simulacion.py   # Visualizador 3D de la carga
└── tests/
    └── test_embalaje3d.py       # Pruebas unitarias (unittest)
```

## Notas

- Si la base de datos `data/carga_contenedores.db` no existe o está vacía, puedes crear las tablas ejecutando `inicializar_db()` desde `functions_db.py`.
- El simulador 3D permite rotar la escena arrastrando el cursor y hacer zoom con la rueda del ratón.
