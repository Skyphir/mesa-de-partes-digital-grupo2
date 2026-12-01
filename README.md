# Mesa de Partes Digital

Prototipo de consola en Python para registrar, validar, buscar, ordenar y guardar expedientes de una mesa de partes.
Es el proyecto del desafío **"Del archivador al algoritmo"**, curso Fundamentos de Programación (CIIN1205P), UPN, Grupo 2.

## Funciones

- Registrar expedientes. El código `EXP-AAAA-NNNN` y la fecha-hora se generan automáticamente.
- Validar los datos: DNI de 8 dígitos, longitud de los textos, folios entre 1 y 999, opciones numeradas.
- Buscar por código: binaria si la lista está ordenada, secuencial si no. También por nombre, DNI, estado, prioridad, área o folios.
- Ordenar por inserción con 9 criterios. Una sola función mueve las 6 listas paralelas a la vez.
- Dar seguimiento: estado, prioridad, área de destino y derivación.
- Ver un reporte resumen por estado, prioridad y tipo.
- Guardar en `expedientes.txt` y `seguimiento.txt`. Se escribe primero un archivo temporal y luego se reemplaza el original.

## Requisitos y uso

Solo se necesita Python 3, sin librerías externas.

```bash
python mesa_de_partes.py          # ejecutar el programa
python -m unittest -v             # ejecutar las 18 pruebas automáticas
```

## Estructura

| Archivo | Contenido |
|---|---|
| `mesa_de_partes.py` | Programa, en 8 secciones: configuración, entradas, archivos, búsqueda, ordenamiento, salidas, operaciones y principal |
| `test_mesa_de_partes.py` | Pruebas automáticas con `unittest` |

Los archivos `expedientes.txt` y `seguimiento.txt` se crean al usar el programa. No se suben al repositorio porque contienen datos personales (DNI).
