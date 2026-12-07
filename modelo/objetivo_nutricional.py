class ObjetivoNutricional:
    TIPOS = ["Bajar de peso", "Mantener peso", "Subir de peso"]

    def __init__(self, tipo_objetivo, meta_calorica_diaria, peso_deseado, fecha_inicio):
        self.tipo_objetivo = tipo_objetivo
        self.meta_calorica_diaria = meta_calorica_diaria
        self.peso_deseado = peso_deseado
        self.fecha_inicio = fecha_inicio

    def esta_cumplido(self, peso_actual):
        if peso_actual is None:
            return False
        if self.tipo_objetivo == "Bajar de peso":
            return peso_actual <= self.peso_deseado

        if self.tipo_objetivo == "Subir de peso":
            return peso_actual >= self.peso_deseado

        # Mantener peso: tolerancia de 1 kg
        return abs(peso_actual - self.peso_deseado) <= 1