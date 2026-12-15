from controlador.controlador_acerca_de import ControladorAcercaDe
from controlador.controlador_alimento import ControladorAlimento
from controlador.controlador_persona import ControladorPersona
from controlador.controlador_reportes import ControladorReportes
from vista.vista_acerca_de import VistaAcercaDe
from vista.vista_alimento import VistaAlimento
from vista.vista_persona import VistaPersona
from vista.vista_reportes import VistaReportes

class ControladorPrincipalAdmin:
    def __init__(self, modelo, vista_principal, administrador, al_cerrar_sesion):
        self.modelo = modelo
        self.vista = vista_principal
        self.al_cerrar_sesion = al_cerrar_sesion

        self.vista.lblBienvenida.setText(f"Bienvenido, {administrador.nombre} ({administrador.cargo}).")
        self.vista.statusbar.showMessage(f"Sesión iniciada como Administrador: {administrador.usuario}")

        self.vista_persona = None
        self.controlador_persona = None
        self.vista.actPersonas.triggered.connect(self.abrir_persona)

        self.vista_alimento = None
        self.controlador_alimento = None
        self.vista.actAlimentos.triggered.connect(self.abrir_alimento)

        self.vista_reportes = None
        self.controlador_reportes = None
        self.vista.actReportes.triggered.connect(self.abrir_reportes_general)
        self.vista.actReporteSobrepeso.triggered.connect(self.abrir_reporte_sobrepeso)
        self.vista.actReporteHistorial.triggered.connect(self.abrir_reporte_historial)
        self.vista.actReporteImcSexo.triggered.connect(self.abrir_reporte_imc_sexo)
        self.vista.actReporteCalorias.triggered.connect(self.abrir_reporte_calorias)
        self.vista.actReporteCumplimiento.triggered.connect(self.abrir_reporte_cumplimiento)

        self.vista_acerca_de = None
        self.controlador_acerca_de = None
        self.vista.actAcercaDe.triggered.connect(self.abrir_acerca_de)

        self.vista.actCerrarSesion.triggered.connect(self.al_cerrar_sesion)
        self.vista.actSalir.triggered.connect(self.vista.close)

    def iniciar(self):
        self.vista.show()

    def abrir_persona(self):
        self.vista_persona = VistaPersona()
        self.controlador_persona = ControladorPersona(self.modelo, self.vista_persona)
        self.controlador_persona.mostrar_persona()

    def abrir_alimento(self):
        self.vista_alimento = VistaAlimento()
        self.controlador_alimento = ControladorAlimento(self.modelo, self.vista_alimento)
        self.controlador_alimento.mostrar_alimento()

    def abrir_reportes(self, indice=None):
        self.vista_reportes = VistaReportes()
        self.controlador_reportes = ControladorReportes(self.modelo, self.vista_reportes)

        if indice is not None: self.vista_reportes.seleccionar_opcion(indice)

        self.controlador_reportes.mostrar_reportes()

    def abrir_reportes_general(self):
        self.abrir_reportes()

    def abrir_reporte_sobrepeso(self):
        self.abrir_reportes(0)

    def abrir_reporte_historial(self):
        self.abrir_reportes(1)

    def abrir_reporte_imc_sexo(self):
        self.abrir_reportes(2)

    def abrir_reporte_calorias(self):
        self.abrir_reportes(3)

    def abrir_reporte_cumplimiento(self):
        self.abrir_reportes(4)

    def abrir_acerca_de(self):
        self.vista_acerca_de = VistaAcercaDe()
        self.controlador_acerca_de = ControladorAcercaDe(self.vista_acerca_de)
        self.controlador_acerca_de.mostrar_acerca_de()
