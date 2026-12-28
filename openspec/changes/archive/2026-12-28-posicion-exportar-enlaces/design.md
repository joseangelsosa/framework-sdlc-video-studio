# Diseño
El panel del visor organiza el transporte y Exportar en una fila adaptable. La línea de tiempo dibuja conectores sobre las pistas de orden fijo. Cada conector identifica sus extremos y su botón conserva la acción de enlace existente. Durante el arrastre se recalculan sus extremos.

## Patrones de diseño
Separar geometría de presentación y reglas de enlace. Verificar los extremos con pruebas de render y desplazamiento y conservar las operaciones del modelo.
