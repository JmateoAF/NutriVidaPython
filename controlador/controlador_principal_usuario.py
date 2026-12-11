from controlador.controlador_acerca_de import ControladorAcercaDe
from controlador.controlador_consumo import ControladorConsumo
from controlador.controlador_mi_perfil import ControladorMiPerfil
from controlador.controlador_reportes import ControladorReportes
from vista.vista_acerca_de import VistaAcercaDe
from vista.vista_consumo import VistaConsumo
from vista.vista_mi_perfil import VistaMiPerfil
from vista.vista_reportes import VistaReportes


class ControladorPrincipalUsuario:
    def __init__(self, modelo, vista_principal, persona, al_cerrar_sesion):
        self.modelo = modelo
        self.vista = vista_principal
        self.persona = persona
        self.al_cerrar_sesion = al_cerrar_sesion

        self.vista_perfil = self.controlador_perfil = None
        self.vista_consumo = self.controlador_consumo = None
        self.vista_reportes = self.controlador_reportes = None
        self.vista_acerca_de = self.controlador_acerca_de = None

        self.vista.actMiPerfil.triggered.connect(self.abrir_mi_perfil)
        self.vista.actConsumo.triggered.connect(self.abrir_consumo)
        self.vista.actReportes.triggered.connect(self.abrir_reportes_general)
        self.vista.actReporteHistorial.triggered.connect(self.abrir_reporte_historial)
        self.vista.actReporteCalorias.triggered.connect(self.abrir_reporte_calorias)
        self.vista.actReporteCumplimiento.triggered.connect(self.abrir_reporte_cumplimiento)
        self.vista.actAcercaDe.triggered.connect(self.abrir_acerca_de)
        self.vista.actCerrarSesion.triggered.connect(self.al_cerrar_sesion)
        self.vista.actSalir.triggered.connect(self.vista.close)

    def iniciar(self):
        self.vista.show()

    def abrir_mi_perfil(self):
        self.vista_perfil = VistaMiPerfil()
        self.controlador_perfil = ControladorMiPerfil(self.modelo, self.vista_perfil, self.persona)
        self.controlador_perfil.mostrar()

    def abrir_consumo(self):
        self.vista_consumo = VistaConsumo()
        self.controlador_consumo = ControladorConsumo(self.modelo, self.vista_consumo, self.persona)
        self.controlador_consumo.mostrar()

    def abrir_reportes(self, indice=None):
        self.vista_reportes = VistaReportes()
        self.controlador_reportes = ControladorReportes(self.modelo, self.vista_reportes, self.persona)
        if indice is not None:
            self.vista_reportes.seleccionar_opcion(indice)
        self.controlador_reportes.mostrar()

    def abrir_reportes_general(self):
        self.abrir_reportes()

    def abrir_reporte_historial(self):
        self.abrir_reportes(0)

    def abrir_reporte_calorias(self):
        self.abrir_reportes(1)

    def abrir_reporte_cumplimiento(self):
        self.abrir_reportes(2)

    def abrir_acerca_de(self):
        self.vista_acerca_de = VistaAcercaDe()
        self.controlador_acerca_de = ControladorAcercaDe(self.vista_acerca_de)
        self.controlador_acerca_de.mostrar()
