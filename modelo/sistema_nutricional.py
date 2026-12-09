import os
import pickle

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class SistemaNutricional:
    ARCHIVO_DATOS = os.path.join(RAIZ, "datos", "nutrivida.dat")

    def __init__(self, archivo=None):
        self.archivo = archivo or self.ARCHIVO_DATOS
        self.personas = {}  # clave: cédula
        self.catalogo_alimentos = {}  # clave: código

    # ---------------------------------------------------------------- personas
    def agregar_persona(self, persona):
        if persona.cedula in self.personas:
            return False  # Encontró una persona con la misma cédula
        self.personas[persona.cedula] = persona
        return True

    def buscar_persona(self, cedula):
        return self.personas.get(cedula)  # devuelve el objeto asociado a esa clave

    def listar_personas(self):
        return list(self.personas.values())

    def modificar_persona(self, cedula, nombre, edad, estatura, sexo):
        persona = self.buscar_persona(cedula)
        if persona is None:
            return False
        persona.nombre = nombre
        persona.edad = edad
        persona.estatura = estatura
        persona.sexo = sexo
        persona.recalcular_imc_evaluaciones()
        return True

    def eliminar_persona(self, cedula):
        if cedula not in self.personas:
            return False
        self.personas.pop(cedula)
        return True

    # ---------------------------------------------------------------- alimentos
    def agregar_alimento(self, alimento):
        if alimento.codigo in self.catalogo_alimentos:
            return False  # Encontró un alimento con el mismo código
        self.catalogo_alimentos[alimento.codigo] = alimento
        return True

    def buscar_alimento(self, codigo):
        return self.catalogo_alimentos.get(codigo)

    def listar_alimentos(self):
        return list(self.catalogo_alimentos.values())

    def alimento_en_uso(self, codigo):
        """True si algún registro diario de cualquier persona consumió ese alimento."""
        return any(detalle.alimento_consumido.codigo == codigo
                   for persona in self.personas.values()
                   for registro in persona.registros
                   for detalle in registro.detalles)

    def modificar_alimento(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas, cantidad, es_alcoholica=False):
        alimento = self.buscar_alimento(codigo)
        if alimento is None:
            return False
        # Se modifica el mismo objeto (no se reemplaza) para que el historial de consumo siga apuntando a él
        alimento.nombre = nombre
        alimento.calorias = calorias
        alimento.proteinas = proteinas
        alimento.carbohidratos = carbohidratos
        alimento.grasas = grasas
        alimento.establecer_cantidad(cantidad)
        if alimento.obtener_tipo() == "Bebida":
            alimento.es_alcoholica = es_alcoholica
        return True

    def eliminar_alimento(self, codigo):
        if codigo not in self.catalogo_alimentos or self.alimento_en_uso(codigo):
            return False
        self.catalogo_alimentos.pop(codigo)
        return True

    # ---------------------------------------------------------------- persistencia
    def serializar_datos(self):
        """Guarda personas y alimentos en un solo archivo para conservar las referencias entre ellos."""
        os.makedirs(os.path.dirname(self.archivo), exist_ok=True)
        temporal = self.archivo + ".tmp"
        with open(temporal, "wb") as archivo:
            pickle.dump({"personas": self.personas, "alimentos": self.catalogo_alimentos}, archivo)
        os.replace(temporal, self.archivo)  # evita dejar el archivo a medias si falla la escritura

    def deserializar_datos(self):
        try:
            with open(self.archivo, "rb") as archivo:
                datos = pickle.load(archivo)
            self.personas = datos["personas"]
            self.catalogo_alimentos = datos["alimentos"]
        except (FileNotFoundError, EOFError, KeyError, AttributeError, pickle.UnpicklingError):
            self.personas = {}
            self.catalogo_alimentos = {}
