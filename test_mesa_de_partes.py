"""Pruebas automáticas del prototipo. Ejecutar con:  python -m unittest -v"""

import os
import tempfile
import unittest
from datetime import datetime
from unittest import mock

import mesa_de_partes as mp

ANIO = datetime.now().year


def datos_ejemplo():
    codigos = [f"EXP-{ANIO}-0003", f"EXP-{ANIO}-0001", f"EXP-{ANIO}-0002"]
    fechas = ["03/03/2026 10:00:00", "01/03/2026 09:00:00", "02/03/2026 08:30:00"]
    tipos = ["Oficio", "Carta", "Solicitud"]
    remitentes = ["Carlos Ruiz", "Ana Torres", "beatriz Soto"]
    asuntos = ["Asunto tres", "Asunto uno", "Asunto dos"]
    dnis = ["33333333", "11111111", "22222222"]
    seguimiento = {
        codigos[0]: mp.crear_seguimiento("Baja", "Archivo", "3", fechas[0]),
        codigos[1]: mp.crear_seguimiento("Alta", "Contabilidad", "1", fechas[1]),
        codigos[2]: mp.crear_seguimiento("Media", "Archivo", "2", fechas[2]),
    }
    return codigos, fechas, tipos, remitentes, asuntos, dnis, seguimiento


class PruebasCodigo(unittest.TestCase):
    def test_primer_codigo_del_anio(self):
        self.assertEqual(mp.generar_codigo([]), f"EXP-{ANIO}-0001")

    def test_codigo_siguiente_al_mayor(self):
        self.assertEqual(mp.generar_codigo([f"EXP-{ANIO}-0007", f"EXP-{ANIO}-0002"]), f"EXP-{ANIO}-0008")

    def test_normalizar_codigo(self):
        self.assertEqual(mp.normalizar_codigo(" exp-2026-12 "), "EXP-2026-0012")


class PruebasBusqueda(unittest.TestCase):
    def setUp(self):
        self.codigos = [f"EXP-{ANIO}-{n:04d}" for n in range(1, 101)]

    def test_secuencial_y_binaria_coinciden(self):
        for buscado in self.codigos + [f"EXP-{ANIO}-0500", "EXP-1999-0001"]:
            self.assertEqual(mp.buscar_secuencial(self.codigos, buscado)[0],
                             mp.buscar_binaria(self.codigos, buscado)[0])

    def test_binaria_hace_menos_comparaciones(self):
        _, pasos_bin = mp.buscar_binaria(self.codigos, f"EXP-{ANIO}-0100")
        _, pasos_sec = mp.buscar_secuencial(self.codigos, f"EXP-{ANIO}-0100")
        self.assertLessEqual(pasos_bin, 7)
        self.assertEqual(pasos_sec, 100)

    def test_localizar_elige_metodo(self):
        self.assertEqual(mp.localizar_codigo(self.codigos, f"exp-{ANIO}-5")[:2], (4, "binaria"))
        desordenados = list(reversed(self.codigos))
        self.assertEqual(mp.localizar_codigo(desordenados, f"EXP-{ANIO}-0100")[:2], (0, "secuencial"))

    def test_coincidencias_parciales_sin_mayusculas(self):
        self.assertEqual(mp.buscar_coincidencias(["Ana Torres", "JUAN ana", "Luis"], "ANA", parcial=True), [0, 1])
        self.assertEqual(mp.buscar_coincidencias(["Alta", "Media", "Alta"], "alta"), [0, 2])


class PruebasOrdenamiento(unittest.TestCase):
    def test_ordenar_por_codigo_mantiene_arreglos_alineados(self):
        c, f, t, r, a, d, s = datos_ejemplo()
        mp.ordenar_por_insercion(mp.calcular_claves("codigo", c, f, t, r, s), [c, f, t, r, a, d])
        self.assertEqual(c, [f"EXP-{ANIO}-0001", f"EXP-{ANIO}-0002", f"EXP-{ANIO}-0003"])
        self.assertEqual(r, ["Ana Torres", "beatriz Soto", "Carlos Ruiz"])
        self.assertEqual(d, ["11111111", "22222222", "33333333"])

    def test_nombre_descendente_ignora_mayusculas(self):
        c, f, t, r, a, d, s = datos_ejemplo()
        mp.ordenar_por_insercion(mp.calcular_claves("remitente", c, f, t, r, s), [c, f, t, r, a, d], True)
        self.assertEqual(r, ["Carlos Ruiz", "beatriz Soto", "Ana Torres"])

    def test_listar_por_prioridad_no_modifica_arreglos(self):
        c, f, t, r, a, d, s = datos_ejemplo()
        copia = list(c)
        posiciones = [0, 1, 2]
        mp.ordenar_por_insercion(mp.calcular_claves("prioridad", c, f, t, r, s), [posiciones])
        self.assertEqual([s[c[p]]["prioridad"] for p in posiciones], ["Alta", "Media", "Baja"])
        self.assertEqual(c, copia)

    def test_es_estable(self):
        posiciones = [0, 1, 2, 3]
        mp.ordenar_por_insercion([2, 1, 2, 1], [posiciones])
        self.assertEqual(posiciones, [1, 3, 0, 2])


class PruebasArchivos(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.parches = [
            mock.patch.object(mp, "ARCHIVO", os.path.join(self.carpeta.name, "expedientes.txt")),
            mock.patch.object(mp, "ARCHIVO_SEGUIMIENTO", os.path.join(self.carpeta.name, "seguimiento.txt")),
        ]
        for p in self.parches:
            p.start()

    def tearDown(self):
        for p in self.parches:
            p.stop()
        self.carpeta.cleanup()

    def test_guardar_y_cargar(self):
        c, f, t, r, a, d, s = datos_ejemplo()
        self.assertTrue(mp.guardar_todo(c, f, t, r, a, d, s))
        c2, f2, t2, r2, a2, d2, s2 = [], [], [], [], [], [], {}
        self.assertEqual(mp.cargar_expedientes(c2, f2, t2, r2, a2, d2), 0)
        mp.cargar_seguimiento(s2)
        self.assertEqual((c2, f2, t2, r2, a2, d2, s2), (c, f, t, r, a, d, s))

    def test_archivo_inexistente(self):
        c = []
        self.assertEqual(mp.cargar_expedientes(c, [], [], [], [], []), 0)
        self.assertEqual(c, [])

    def test_descarta_lineas_danadas_y_repetidas(self):
        with open(mp.ARCHIVO, "w", encoding="utf-8") as archivo:
            archivo.write("EXP-2026-0001;01/03/2026;Carta;Ana;Asunto uno;11111111\n")
            archivo.write("línea dañada\n")
            archivo.write("EXP-2026-0001;01/03/2026;Carta;Otra;Repetido;22222222\n")
            archivo.write("EXP-2026-0002;02/03/2026;Oficio;Luis;Sin DNI antiguo\n")
        c, d = [], []
        self.assertEqual(mp.cargar_expedientes(c, [], [], [], [], d), 2)
        self.assertEqual(c, ["EXP-2026-0001", "EXP-2026-0002"])
        self.assertEqual(d, ["11111111", ""])

    def test_completar_seguimiento(self):
        s = {"EXP-2026-0099": mp.crear_seguimiento("Alta", "Archivo", "1", "x")}
        self.assertEqual(mp.completar_seguimiento(["EXP-2026-0001"], s), 2)
        self.assertEqual(list(s), ["EXP-2026-0001"])
        self.assertEqual(s["EXP-2026-0001"]["estado"], "Pendiente")

    def test_sesion_completa_por_menu(self):
        """Registra dos expedientes, deriva uno, elimina otro y sale (entradas simuladas)."""
        entradas = [
            "1", "1", "  Ana   Torres ", "1234567", "12345678", "Solicitud de copia",
            "1", "2", "5", "1",                       # Oficio, Alta, área Archivo, 5 folios, confirmar
            "1", "2", "Luis Paz", "87654321", "Reclamo de servicio", "3", "1", "2", "1",
            "5", f"exp-{ANIO}-1", "3", "7", "Enviado a RR. HH.",   # derivar a Recursos Humanos
            "6", f"EXP-{ANIO}-0002", "1",             # eliminar y confirmar
            "7", "0",
        ]
        with mock.patch("builtins.input", side_effect=entradas), mock.patch("builtins.print"):
            mp.main()
        c, d, s = [], [], {}
        mp.cargar_expedientes(c, [], [], [], [], d)
        mp.cargar_seguimiento(s)
        self.assertEqual(c, [f"EXP-{ANIO}-0001"])
        self.assertEqual(d, ["12345678"])
        self.assertEqual(s[c[0]]["estado"], "Derivado")
        self.assertEqual(s[c[0]]["area"], "Recursos Humanos")
        self.assertEqual(s[c[0]]["observacion"], "Enviado a RR. HH.")

    def test_ctrl_c_guarda_los_datos(self):
        entradas = ["1", "1", "Ana Torres", "12345678", "Solicitud de copia", "1", "1", "2", "1"]
        with mock.patch("builtins.input", side_effect=entradas + [KeyboardInterrupt]), \
                mock.patch("builtins.print"):
            mp.main()
        c = []
        mp.cargar_expedientes(c, [], [], [], [], [])
        self.assertEqual(len(c), 1)


class PruebasReporte(unittest.TestCase):
    def test_contar(self):
        self.assertEqual(mp.contar(["Alta", "Baja", "Alta", "X"], mp.PRIORIDADES_VALIDAS), ([2, 0, 1], 1))


if __name__ == "__main__":
    unittest.main()
