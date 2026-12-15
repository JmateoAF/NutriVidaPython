# NutriVida - Sistema de Gestión y Seguimiento Nutricional

Proyecto final de Lenguajes de Programación (Python) - Universidad de Cuenca, Facultad de Ingeniería.
**Autores:** Jostin Aucancela y José Tenesaca.

## Requisitos

- Python 3.10 o superior (probado en Python 3.14)
- PyQt6
- matplotlib

## Instalación

En la terminal (dentro del entorno virtual del proyecto o en el intérprete base):

```bash
pip install PyQt6 matplotlib
```

## Ejecución

1. Abrir el proyecto en IntelliJ IDEA con el intérprete de Python configurado.
2. Ejecutar `main.py` (o desde la terminal con `python main.py`).

## Acceso y guía rápida de uso

Al iniciar se muestra la ventana de acceso al sistema con dos pestañas (**Iniciar sesión** y **Registrarse**):

### 1. Administrador
- **Credenciales por defecto:** usuario `admin`, contraseña `1234`.
- **Mantenimiento -> Alimentos:** permite registrar, buscar, modificar y eliminar alimentos (comidas sólidas y bebidas) del catálogo general. Es recomendable tener alimentos registrados antes de ingresar consumos diarios.
- **Mantenimiento -> Personas:** permite registrar, buscar, modificar y eliminar personas con su objetivo nutricional (contraseña inicial `1234`), así como registrar evaluaciones de seguimiento (peso, IMC automático y observaciones).
- **Reportes:** acceso a los 5 reportes del sistema (sobrepeso con gráfica de barras, historial por fechas, IMC por sexo con gráfica circular, calorías acumuladas con gráfica circular y cumplimiento general de objetivos).

### 2. Usuario
- Puede crear su cuenta desde la pestaña **Registrarse** ingresando una cédula ecuatoriana válida, sus datos básicos y su contraseña, o iniciar sesión con una cédula creada por el administrador.
- **Mi cuenta -> Mi perfil y seguimiento:** permite actualizar datos personales, definir o editar el objetivo nutricional y registrar evaluaciones periódicas de peso e IMC.
- **Consumo -> Consumo diario:** permite registrar los alimentos consumidos por fecha y tipo de comida, comparando el total diario frente a la meta calórica.
- **Mis reportes:** consulta personal de historial de consumo por fechas, calorías acumuladas (con gráfica circular) y cumplimiento del objetivo nutricional.

## Persistencia de datos

La información se guarda automáticamente mediante serialización (`pickle`) en la carpeta `datos/` en tres archivos independientes (`personas.dat`, `alimentos.dat` y `administradores.dat`). Si la carpeta o los archivos no existen, el sistema los crea automáticamente al iniciar y al registrar información.
