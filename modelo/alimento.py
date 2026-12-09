from abc import ABC, abstractmethod

class Alimento(ABC):
    TIPOS = ["Comida sólida", "Bebida"]

    # Todos los valores nutricionales corresponden a UNA porción (la cantidad que indica la subclase)
    def __init__(self, codigo, nombre, calorias, proteinas, carbohidratos, grasas):
        self.codigo = codigo
        self.nombre = nombre
        self.calorias = calorias
        self.proteinas = proteinas
        self.carbohidratos = carbohidratos
        self.grasas = grasas

    @abstractmethod
    def obtener_tipo(self):
        pass  # Devuelve si es comida sólida o bebida

    @abstractmethod
    def obtener_cantidad(self):
        pass  # Devuelve la cantidad con su unidad, por ejemplo "150 g"

    @abstractmethod
    def obtener_valor_cantidad(self):
        pass  # Devuelve solo el número (gramos o mililitros)

    @abstractmethod
    def establecer_cantidad(self, valor):
        pass  # Cambia los gramos o mililitros según la subclase

    def etiqueta(self):
        return f"{self.codigo} - {self.nombre} ({self.obtener_cantidad()}, {self.calorias:g} kcal)"
