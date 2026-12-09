from controlador.controlador_acerca_de import ControladorAcercaDe
from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_consumo import ControladorConsumo
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_reportes import ControladorReportes
from vista.vista_acerca_de import VistaAcercaDe
from vista.vista_alimento import VistaAlimento
from vista.vista_consumo import VistaConsumo
from vista.vista_persona import VistaPersona
from vista.vista_reportes import VistaReportes

class ControladorPrincipal:
    def __init__(self, modelo, vista_principal):
        self.modelo = modelo
        self.vista = vista_principal

        # Se guardan las referencias para que Python no destruya las ventanas abiertas
        self.vista_persona = self.controlador_persona = None
        self.vista_alimento = self.controlador_alimento = None
        self.vista_consumo = self.controlador_consumo = None
        self.vista_reportes = self.controlador_reportes = None
        self.vista_acerca_de = self.controlador_acerca_de = None

        self.vista.actPersonas.triggered.connect(self.abrir_persona)
        self.vista.actAlimentos.triggered.connect(self.abrir_alimento)
        self.vista.actConsumo.triggered.connect(self.abrir_consumo)
        self.vista.actReportes.triggered.connect(lambda _marcado=False: self.abrir_reportes())
        acciones_reportes = [self.vista.actReporteSobrepeso, self.vista.actReporteHistorial, self.vista.actReporteImcSexo,
                             self.vista.actReporteCalorias, self.vista.actReporteCumplimiento]
        for indice, accion in enumerate(acciones_reportes):
            accion.triggered.connect(lambda _marcado=False, i=indice: self.abrir_reportes(i))
        self.vista.actAcercaDe.triggered.connect(self.abrir_acerca_de)
        self.vista.actSalir.triggered.connect(self.vista.close)

    def iniciar(self):
        self.vista.show()

    def abrir_persona(self):
        self.vista_persona = VistaPersona()
        self.controlador_persona = ControladorPersona(self.modelo, self.vista_persona)
        self.controlador_persona.mostrar()

    def abrir_alimento(self):
        self.vista_alimento = VistaAlimento()
        self.controlador_alimento = ControladorAlimento(self.modelo, self.vista_alimento)
        self.controlador_alimento.mostrar()

    def abrir_consumo(self):
        self.vista_consumo = VistaConsumo()
        self.controlador_consumo = ControladorConsumo(self.modelo, self.vista_consumo)
        self.controlador_consumo.mostrar()

    def abrir_reportes(self, indice=None):
        self.vista_reportes = VistaReportes()
        self.controlador_reportes = ControladorReportes(self.modelo, self.vista_reportes)
        if indice is not None:
            self.vista_reportes.seleccionar_opcion(indice)
        self.controlador_reportes.mostrar()

    def abrir_acerca_de(self):
        self.vista_acerca_de = VistaAcercaDe()
        self.controlador_acerca_de = ControladorAcercaDe(self.vista_acerca_de)
        self.controlador_acerca_de.mostrar()
