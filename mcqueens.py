import csv
from abc import ABC, abstractmethod
from pathlib import Path


class Empleado(ABC):
    def __init__(self, numero_empleado: str, nombre: str, departamento: str):
        self.numero_empleado = numero_empleado
        self.nombre = nombre
        self.departamento = departamento

    @abstractmethod
    def calcular_pago(self) -> float:
        pass

    def mostrar_resumen(self) -> str:
        pago = self.calcular_pago()
        return (
            f"ID: {self.numero_empleado} | Nombre: {self.nombre} | "
            f"Depto: {self.departamento} | Pago mensual: ${pago:,.2f}"
        )


class EmpleadoFijo(Empleado):
    SUELDO_MENSUAL = 12000.00

    def calcular_pago(self) -> float:
        return self.SUELDO_MENSUAL


class EmpleadoComision(Empleado):
    SUELDO_BASE = 8000.00
    COMISION_VENTAS = 0.05

    def __init__(self, numero_empleado: str, nombre: str, departamento: str, total_ventas: float):
        super().__init__(numero_empleado, nombre, departamento)
        self.total_ventas = total_ventas

    def calcular_pago(self) -> float:
        return self.SUELDO_BASE + (self.total_ventas * self.COMISION_VENTAS)


class EmpleadoPorHora(Empleado):
    TARIFA_HORA = 100.00

    def __init__(self, numero_empleado: str, nombre: str, departamento: str, horas_trabajadas: float):
        super().__init__(numero_empleado, nombre, departamento)
        self.horas_trabajadas = horas_trabajadas

    def calcular_pago(self) -> float:
        return self.horas_trabajadas * self.TARIFA_HORA


class SistemaNomina:
    def __init__(self):
        self.empleados: list[Empleado] = []
        self.archivo_csv = Path(__file__).with_name("empleados.csv")

    def registrar_empleado(self, empleado: Empleado) -> bool:
        self.empleados.append(empleado)
        return self.guardar_empleados()

    def consultar_empleados(self) -> None:
        if not self.empleados:
            print("No hay empleados registrados.")
            return
        for emp in self.empleados:
            print(emp.mostrar_resumen())

    def buscar_por_numero(self, numero_empleado: str) -> Empleado | None:
        for emp in self.empleados:
            if emp.numero_empleado == numero_empleado:
                return emp
        return None

    def eliminar_empleado(self, empleado: Empleado) -> bool:
        self.empleados.remove(empleado)
        return self.guardar_empleados()

    def guardar_empleados(self) -> bool:
        try:
            with self.archivo_csv.open("w", newline="", encoding="utf-8") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow(
                    ["tipo", "numero_empleado", "nombre", "departamento", "dato_extra"]
                )

                for empleado in self.empleados:
                    if isinstance(empleado, EmpleadoComision):
                        fila = [
                            "comision",
                            empleado.numero_empleado,
                            empleado.nombre,
                            empleado.departamento,
                            empleado.total_ventas,
                        ]
                    elif isinstance(empleado, EmpleadoPorHora):
                        fila = [
                            "por_hora",
                            empleado.numero_empleado,
                            empleado.nombre,
                            empleado.departamento,
                            empleado.horas_trabajadas,
                        ]
                    else:
                        fila = [
                            "fijo",
                            empleado.numero_empleado,
                            empleado.nombre,
                            empleado.departamento,
                            "",
                        ]
                    escritor.writerow(fila)
            return True
        except PermissionError:
            print("Error: no tienes permiso para guardar el archivo empleados.csv.")
        except OSError as error:
            print(f"Error al guardar el archivo empleados.csv: {error}")
        return False

    def cargar_empleados(self) -> None:
        empleados_cargados: list[Empleado] = []
        encabezado_esperado = [
            "tipo",
            "numero_empleado",
            "nombre",
            "departamento",
            "dato_extra",
        ]

        try:
            with self.archivo_csv.open("r", newline="", encoding="utf-8") as archivo:
                lector = csv.reader(archivo)
                encabezado = next(lector, None)
                if encabezado != encabezado_esperado:
                    raise ValueError("El encabezado del archivo no es válido.")

                for numero_fila, fila in enumerate(lector, start=2):
                    try:
                        if len(fila) != 5:
                            raise ValueError("La fila debe tener cinco datos.")

                        tipo, numero, nombre, departamento, dato_extra = fila
                        if tipo == "fijo":
                            empleado = EmpleadoFijo(numero, nombre, departamento)
                        elif tipo == "comision":
                            empleado = EmpleadoComision(
                                numero,
                                nombre,
                                departamento,
                                float(dato_extra),
                            )
                        elif tipo == "por_hora":
                            empleado = EmpleadoPorHora(
                                numero,
                                nombre,
                                departamento,
                                float(dato_extra),
                            )
                        else:
                            raise ValueError(f"Tipo de empleado desconocido: {tipo}.")

                        empleados_cargados.append(empleado)
                    except ValueError as error:
                        print(f"Fila {numero_fila} ignorada: {error}")

            self.empleados = empleados_cargados
            print(f"Se cargaron {len(self.empleados)} empleados desde el archivo CSV.")
        except FileNotFoundError:
            print("Todavía no existe empleados.csv. Se creará al registrar un empleado.")
        except PermissionError:
            print("Error: no tienes permiso para leer el archivo empleados.csv.")
        except OSError as error:
            print(f"Error al leer el archivo empleados.csv: {error}")
        except (ValueError, csv.Error) as error:
            print(f"El archivo empleados.csv tiene un formato incorrecto: {error}")

    def solicitar_numero_empleado(
        self,
        mensaje: str = "Número de empleado (solo números): ",
    ) -> str:
        while True:
            numero = input(mensaje).strip()
            if numero.isdigit():
                return numero
            print("Error: el número de empleado solo puede contener dígitos numéricos.")

    def solicitar_nombre(self, mensaje: str = "Nombre del empleado (sin números): ") -> str:
        while True:
            nombre = " ".join(input(mensaje).strip().split())
            if (
                nombre
                and not any(c.isdigit() for c in nombre)
                and all(c.isalpha() or c.isspace() for c in nombre)
            ):
                return nombre
            print("Error: el nombre solo puede contener letras y espacios (sin números).")

    def solicitar_cantidad(self, mensaje: str) -> float:
        while True:
            try:
                return float(input(mensaje))
            except ValueError:
                print("Error: escribe una cantidad numérica válida.")

    def capturar_empleado(self, opcion: str) -> None:
        numero = self.solicitar_numero_empleado()
        nombre = self.solicitar_nombre()
        departamento = input("Departamento: ").strip()

        if opcion == "1":
            empleado = EmpleadoFijo(numero, nombre, departamento)
        elif opcion == "2":
            ventas = self.solicitar_cantidad("Total de ventas del mes ($): ")
            empleado = EmpleadoComision(numero, nombre, departamento, ventas)
        else:
            horas = self.solicitar_cantidad("Horas trabajadas en el mes: ")
            empleado = EmpleadoPorHora(numero, nombre, departamento, horas)

        if self.registrar_empleado(empleado):
            print("Empleado registrado y guardado correctamente.")
        else:
            print("Empleado registrado en memoria, pero no se pudo guardar en el CSV.")

    def menu_eliminar_empleado(self) -> None:
        while True:
            print("\n--- QUITAR EMPLEADO ---")
            if not self.empleados:
                print("No hay empleados registrados para eliminar.")
                return

            print("Lista de empleados registrados:")
            self.consultar_empleados()
            print(
                "\nIngresa el ID del empleado a eliminar "
                "(o escribe 'volver' para regresar al menú principal):"
            )
            seleccion = input("ID: ").strip()

            if seleccion.lower() == "volver":
                return

            empleado = self.buscar_por_numero(seleccion)
            if empleado is None:
                print("No existe ningún empleado con ese ID. Intenta de nuevo.")
                continue

            while True:
                print("\n--- CONFIRMACIÓN DE ELIMINACIÓN ---")
                print(f"Empleado seleccionado: {empleado.mostrar_resumen()}")
                print("1. Confirmar eliminación")
                print("2. Regresar a la lista de empleados a eliminar")
                confirmar = input("Elige una opción: ").strip()

                if confirmar == "1":
                    if self.eliminar_empleado(empleado):
                        print(
                            f"Empleado con ID {empleado.numero_empleado} "
                            "eliminado correctamente."
                        )
                    else:
                        print("Se quitó de la sesión, pero no se pudo actualizar el CSV.")
                    return
                elif confirmar == "2":
                    break
                else:
                    print("Opción no válida. Elige 1 o 2.")


class MenuNomina:
    def __init__(self, sistema: SistemaNomina):
        self.sistema = sistema

    def ejecutar(self) -> None:
        while True:
            print("\n--- SISTEMA DE NÓMINA ---")
            print("1. Registrar empleado fijo ($12,000)")
            print("2. Registrar empleado por comisión ($8,000 + 5% ventas)")
            print("3. Registrar empleado por hora ($100/hora)")
            print("4. Consultar todos los empleados y pagos")
            print("5. Buscar empleado por número")
            print("6. Quitar empleado")
            print("7. Salir")
            opcion = input("Elige una opción: ").strip()

            if opcion in {"1", "2", "3"}:
                self.sistema.capturar_empleado(opcion)

            elif opcion == "4":
                print("\n--- LISTADO DE EMPLEADOS ---")
                self.sistema.consultar_empleados()

            elif opcion == "5":
                numero = self.sistema.solicitar_numero_empleado(
                    "Ingresa el número de empleado a buscar (solo números): "
                )
                empleado = self.sistema.buscar_por_numero(numero)
                if empleado is not None:
                    print(empleado.mostrar_resumen())
                else:
                    print("Empleado no encontrado.")

            elif opcion == "6":
                self.sistema.menu_eliminar_empleado()

            elif opcion == "7":
                return
            else:
                print("Opción no válida.")


if __name__ == "__main__":
    sistema = SistemaNomina()
    sistema.cargar_empleados()
    menu = MenuNomina(sistema)
    menu.ejecutar()
