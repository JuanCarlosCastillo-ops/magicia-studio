# MagicIA Studio v1.7.1 - Quickstart Windows

## 1. Extraer el ZIP

Coloca `magicia_studio_v1_0.zip` en `C:\AGENTES` y extrae:

```powershell
mkdir C:\AGENTES -Force
Expand-Archive -Path C:\AGENTES\magicia_studio_v1_0.zip -DestinationPath C:\AGENTES -Force
cd C:\AGENTES\magicia_studio_v1_0
```

## 2. Arranque recomendado

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\start_windows.ps1
```

Abrir:

```text
http://127.0.0.1:8000
```

## 3. Usuarios demo

```text
admin@edupilot.local / Admin12345!
coordinador@edupilot.local / Coord12345!
profesor@edupilot.local / Profe12345!
revisor@edupilot.local / Revisor12345!
```

## 4. Si falla por dependencias

Ejecuta manualmente:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python scripts\init_db.py
python scripts\seed_demo.py
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 5. Nota sobre v1.3.0

La v1.3.0 podía fallar en `pip install -e ".[dev]"` por autodetección de paquetes de setuptools cuando veía `app` y `frontend` al mismo nivel. La v1.7.1 fija explícitamente que el paquete Python instalable es `app*`.
