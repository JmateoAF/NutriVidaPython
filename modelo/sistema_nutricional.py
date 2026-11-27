import pickle

class SistemaNutricional:
    def __init__(self):
        self.personas = {}
        self.catalogo_alimentos = {}

    def agregar_persona(self, persona):
        if persona.cedula in self.personas: return True #Encontro una persona con la misma cedula
        self.personas[persona.cedula] = persona
        return False

    def buscar_persona(self, cedula):
        return self.personas.get(cedula) #devuelve el objeto asociada a esa clave

    def eliminar_persona(self, cedula):
        persona_encontrada = self.buscar_persona(cedula)
        if persona_encontrada is None: return False #No encontro a la persona
        self.personas.pop(cedula)
        return True

    def agregar_alimento(self, alimento):
        if alimento.codigo in self.catalogo_alimentos: return True #Encontro un alimento con el mismo codigo
        self.catalogo_alimentos[alimento.codigo] = alimento
        return False

    def buscar_alimento(self, codigo):
        return self.catalogo_alimentos.get(codigo)

    def eliminar_alimento(self, codigo):
        alimento_encontrado = self.buscar_alimento(codigo)
        if alimento_encontrado is None: return False #No encontro el alimento
        self.catalogo_alimentos.pop(codigo)
        return True

    def serializar_datos(self):
        try:
            with open("personas.dat", "wb") as archivo:
                pickle.dump(self.personas, archivo)
        except (OSError, pickle.PickleError) as e:
            print(e)

    def deserializar_datos(self):
        try:
            with open("personas.dat", "rb") as archivo:
                self.personas = pickle.load(archivo)
        except (OSError, pickle.PickleError, EOFError) as e:
            print(e)