# NutriVida - Sistema de Gestión y Seguimiento Nutricional

Proyecto de Lenguajes de Programación (Python) - Universidad de Cuenca, Facultad de Ingeniería.
**Autores:** Jostin Aucancela y José Tenesaca.

## Requisitos

- Python 3.14 (compatible con Python 3.10+)
- PyQt6
- matplotlib

## Instalación de librerías

En la terminal (dentro del entorno virtual del proyecto o en el intérprete base):

```bash
pip install PyQt6 matplotlib
```

## Cómo ejecutar el sistema

1. Abrir el proyecto en IntelliJ IDEA con el intérprete de Python configurado.
2. Ejecutar el archivo principal `main.py` (o desde la terminal con `python main.py`).
3. Al iniciar se mostrará la ventana de acceso al sistema:
   - **Administrador por defecto:** usuario `admin`, contraseña `1234`.
   - **Usuario normal:** puede crear una cuenta nueva desde la pestaña **Registrarse** (con una cédula ecuatoriana válida) o iniciar sesión con una cédula ya registrada por el administrador (contraseña inicial `1234`).

## Persistencia de datos

Los datos se almacenan automáticamente mediante serialización (`pickle`) dentro de la carpeta `datos/` en archivos separados (`personas.dat`, `alimentos.dat` y `administradores.dat`). Si la carpeta o los archivos no existen, el sistema los crea automáticamente al iniciar y al guardar información.
