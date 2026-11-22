""" --- MENÚ PRINCIPAL ---
from funciones.comprobacion_ip import menu_comprobacion_ip
from funciones.informacion_mac import info_mac
from funciones.configuracion_red import informe_adaptador
"""

from funciones.P2.comprobacion_ip import menu_comprobacion_ip
from funciones.P2.informacion_mac import info_mac
from funciones.P2.configuracion_red import informe_adaptador
from funciones.P3.archivos import solicitar_archivo_dns
from funciones.P3.configuracion_red_completa import menu_configuracion_red_completa
from funciones.P3.modificar_dns import menu_modificar_dns
from funciones.P3.modificar_dns import desempatar_por_saltos


def menu_principal():

    """ inicializa la variable de opción """
    opcion = ""

    # bucle principal del menú con salida cuando el usuario ingresa "0"
    while opcion != "0":
        print("\n----------- MENÚ PRINCIPAL -----------")
        print("1. Comprobación de IP")
        print("2. Información de MAC")
        print("3. Configuración de Red")
        print("4. Leer IPs DNS")
        print("5. Configuración de Red Completa")
        print("6. Modificar DNS")
        print("0. Salir")

        # lee la opción del usuario
        opcion = input("Seleccione una opción: ").strip()

        # llama a la función correspondiente según la opción seleccionada
        if opcion == "1":
            menu_comprobacion_ip()
        elif opcion == "2":
            info_mac()
        elif opcion == "3":
            informe_adaptador()
        elif opcion == "4":
            solicitar_archivo_dns()
        elif opcion == "5":
            menu_configuracion_red_completa()
        elif opcion == "6":
            ganador, saltos = desempatar_por_saltos(["8.8.8.8", "1.1.1.1"])
            print("Resultado:", ganador, saltos)
            # menu_modificar_dns()
        else:
            if opcion != "0":
                print("Opción inválida. Por favor, seleccione una opción válida.")


if __name__ == "__main__":
    menu_principal()
