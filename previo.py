class Empleado:
    def __init__(self, numero_empleado: str, nombre: str, departamento: str):
        self.numero_empleado = numero_empleado
        self.nombre = nombre
        self.departamento = departamento

    def calcular_pago(self) -> float:
        raise NotImplementedError("Subclases deben implementar calcular_pago()")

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

    def registrar_empleado(self, empleado: Empleado) -> None:
        self.empleados.append(empleado)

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

    def eliminar_empleado(self, empleado: Empleado) -> None:
        self.empleados.remove(empleado)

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

    def capturar_empleado(self, opcion: str) -> None:
        numero = self.solicitar_numero_empleado()
        nombre = self.solicitar_nombre()
        departamento = input("Departamento: ").strip()

        if opcion == "1":
            empleado = EmpleadoFijo(numero, nombre, departamento)
        elif opcion == "2":
            ventas = float(input("Total de ventas del mes ($): "))
            empleado = EmpleadoComision(numero, nombre, departamento, ventas)
        else:
            horas = float(input("Horas trabajadas en el mes: "))
            empleado = EmpleadoPorHora(numero, nombre, departamento, horas)

        self.registrar_empleado(empleado)
        print("Empleado registrado correctamente.")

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
                    self.eliminar_empleado(empleado)
                    print(
                        f"Empleado con ID {empleado.numero_empleado} "
                        "eliminado correctamente."
                    )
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
    sistema.registrar_empleado(EmpleadoFijo("101", "Ana López", "Administración"))
    sistema.registrar_empleado(
        EmpleadoComision("102", "Carlos Ruiz", "Ventas", 50000.0)
    )
    sistema.registrar_empleado(
        EmpleadoPorHora("103", "Luis Gómez", "Soporte", 120.0)
    )
    menu = MenuNomina(sistema)
    menu.ejecutar()
