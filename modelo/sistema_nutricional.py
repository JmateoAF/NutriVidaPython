import pickle
import os

class SistemaNutricional:
    
    CARPETA_DATOS = "datos"
    ARCHIVO_PERSONAS = os.path.join(CARPETA_DATOS, "personas.dat")
    ARCHIVO_ALIMENTOS = os.path.join(CARPETA_DATOS, "alimentos.dat")

    def __init__(self):
        self.personas = {}
        self.catalogo_alimentos = {}

    def agregar_persona(self, persona):
        if persona.cedula in self.personas:
            return False #Encontro una persona con la misma cedula
        self.personas[persona.cedula] = persona
        return True

    def buscar_persona(self, cedula):
        return self.personas.get(cedula) #devuelve el objeto asociado a esa clave

    def modificar_persona(self, cedula, nombre, edad, estatura, sexo):
        persona = self.buscar_persona(cedula)
        if persona is None:
            return False
        persona.nombre = nombre
        persona.edad = edad
        persona.estatura = estatura
        persona.sexo = sexo
        return True

    def eliminar_persona(self, cedula):
        if cedula not in self.personas:
            return False
        self.personas.pop(cedula)
        return True

    def agregar_alimento(self, alimento):
        if alimento.codigo in self.catalogo_alimentos:
            return False #Encontro un alimento con el mismo codigo
        self.catalogo_alimentos[alimento.codigo] = alimento
        return True

    def buscar_alimento(self, codigo):
        return self.catalogo_alimentos.get(codigo)

    def modificar_alimento(self, alimento):
        if alimento.codigo not in self.catalogo_alimentos:
            return False
        self.catalogo_alimentos[alimento.codigo] = alimento
        return True

    def eliminar_alimento(self, codigo):
        if codigo not in self.catalogo_alimentos:
            return False
        self.catalogo_alimentos.pop(codigo)
        return True

def serializar_personas(self):
    os.makedirs(self.CARPETA_DATOS, exist_ok=True)
    with open(self.ARCHIVO_PERSONAS, "wb") as archivo:
        pickle.dump(self.personas, archivo)

def deserializar_personas(self):
    try:
        with open(self.ARCHIVO_PERSONAS, "rb") as archivo:
            self.personas = pickle.load(archivo)
    except (FileNotFoundError, EOFError):
        self.personas = {}

def serializar_alimentos(self):
    os.makedirs(self.CARPETA_DATOS, exist_ok=True)
    with open(self.ARCHIVO_ALIMENTOS, "wb") as archivo:
        pickle.dump(self.catalogo_alimentos, archivo)

def deserializar_alimentos(self):
    try:
        with open(self.ARCHIVO_ALIMENTOS, "rb") as archivo:
            self.catalogo_alimentos = pickle.load(archivo)
    except (FileNotFoundError, EOFError):
        self.catalogo_alimentos = {}

def serializar_datos(self):
    self.serializar_personas()
    self.serializar_alimentos()

def deserializar_datos(self):
    self.deserializar_personas()
    self.deserializar_alimentos()