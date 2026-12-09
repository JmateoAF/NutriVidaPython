class EvaluacionSeguimiento:
    def __init__(self, fecha_registro, peso_registrado, imc_calculado, observaciones):
        self.fecha_registro = fecha_registro  # datetime.date
        self.peso_registrado = peso_registrado  # peso en kg
        self.imc_calculado = imc_calculado
        self.observaciones = observaciones
