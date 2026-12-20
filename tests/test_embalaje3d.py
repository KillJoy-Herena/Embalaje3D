from contextlib import closing
import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import functions_db
from main import CargaContenedoresApp
from screens.pantalla_simulacion import Simulador3D


class TestFunctionsDB(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test.db")
        self._conns = []

        def _connect():
            conn = sqlite3.connect(self.db_path)
            self._conns.append(conn)
            return conn

        self._patcher = patch.object(
            functions_db,
            "conectar_db",
            side_effect=_connect,
        )
        self._patcher.start()
        functions_db.inicializar_db()

    def tearDown(self):
        self._patcher.stop()
        for conn in self._conns:
            conn.close()
        self.tmpdir.cleanup()

    def test_inicializar_db_crea_tablas(self):
        with closing(sqlite3.connect(self.db_path)) as conn:
            tablas = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        self.assertIn("paquetes", tablas)
        self.assertIn("contenedores", tablas)

    def test_crud_paquetes(self):
        self.assertEqual(functions_db.obtener_paquetes(), [])

        functions_db.insertar_paquete("Caja A", 10.5, 1.2)
        filas = functions_db.obtener_paquetes()
        self.assertEqual(len(filas), 1)
        pid, nombre, peso, volumen = filas[0]
        self.assertEqual((nombre, peso, volumen), ("Caja A", 10.5, 1.2))

        functions_db.editar_paquete(pid, "Caja B", 15.0, 2.0)
        filas = functions_db.obtener_paquetes()
        self.assertEqual(filas[0][1:], ("Caja B", 15.0, 2.0))

        functions_db.eliminar_paquete(pid)
        self.assertEqual(functions_db.obtener_paquetes(), [])

    def test_insertar_paquete_invalido(self):
        with self.assertRaises(ValueError):
            functions_db.insertar_paquete("", 5.0, 1.0)
        with self.assertRaises(ValueError):
            functions_db.insertar_paquete("Caja", 0.0, 1.0)
        with self.assertRaises(ValueError):
            functions_db.insertar_paquete("Caja", 5.0, -1.0)


class TestDatabaseFile(unittest.TestCase):
    def test_archivo_db_es_sqlite_valido(self):
        db_path = os.path.join("data", "carga_contenedores.db")
        self.assertTrue(os.path.exists(db_path))
        with closing(sqlite3.connect(db_path)) as conn:
            tablas = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        self.assertTrue({"paquetes", "contenedores"}.issubset(tablas))


class TestAppAndSimulator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = CargaContenedoresApp()
        cls.sm = cls.app.build()
        cls.carga = cls.sm.get_screen("carga")
        cls.sim = cls.sm.get_screen("simulator")

    def test_pantallas_registradas(self):
        self.assertEqual(
            self.sm.screen_names,
            ["login", "home", "carga", "admin", "simulator"],
        )

    def test_optimizar_carga_todos_caben(self):
        contenedor = (2.0, 2.0, 4.0)
        paquetes = [[1.0, 1.0, 1.0], [1.5, 1.0, 1.0], [0.8, 0.8, 0.8]]
        opt = self.carga.optimizar_carga(contenedor, paquetes)
        self.assertEqual(len(opt), 3)

    def test_optimizar_carga_respeta_volumen(self):
        contenedor = (1.0, 1.0, 2.0)  # volumen = 2.0
        paquetes = [[1.0, 1.0, 1.5], [1.0, 1.0, 1.5]]  # cada uno = 1.5
        opt = self.carga.optimizar_carga(contenedor, paquetes)
        self.assertEqual(len(opt), 1)

    def test_simulador_acepta_3_tuplas(self):
        contenedor = (2.0, 2.0, 4.0)
        paquetes = [[1.0, 1.0, 1.0], [1.5, 1.0, 1.0], [0.8, 0.8, 0.8]]
        self.sim.cargar_datos(contenedor, paquetes)
        self.assertEqual(self.sim.contenedor_dim, contenedor)
        self.assertEqual(self.sim.paquete_posiciones, paquetes)

    def test_simulador_acepta_4_tuplas(self):
        contenedor = (2.0, 2.0, 4.0)
        paquetes = [
            (0.5, 0.5, 0.5, (0.0, 0.0, 0.0)),
            (0.5, 0.5, 0.5, (1.0, 0.0, 0.0)),
        ]
        self.sim.cargar_datos(contenedor, paquetes)
        self.assertEqual(self.sim.paquete_posiciones, paquetes)

    def test_simulador_rechaza_paquetes_invalidos(self):
        contenedor = (2.0, 2.0, 4.0)
        with self.assertRaises(ValueError):
            self.sim.cargar_datos(contenedor, [[1.0, 2.0]])
        with self.assertRaises(ValueError):
            self.sim.cargar_datos(contenedor, [[1.0, 2.0, 3.0, (0, 0, 0), "extra"]])

    def test_create_cube_data_formato(self):
        vertices, indices, _ = Simulador3D.create_cube_data(None, 2.0, 3.0, 4.0)
        self.assertEqual(len(vertices), 24)  # 8 vertices * 3 coordenadas
        self.assertEqual(len(indices), 24)  # 12 aristas * 2 indices


if __name__ == "__main__":
    unittest.main()
