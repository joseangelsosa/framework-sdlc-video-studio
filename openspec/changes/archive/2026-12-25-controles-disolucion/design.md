# Design
Los botones conservan sus acciones y etiquetas accesibles. Cada frontera visual contigua muestra un control con estado. La barra actúa sobre la frontera de entrada del visual seleccionado o, sin selección visual, sobre el cursor situado exactamente en una frontera. Se informa del resultado y se conserva la preferencia por pareja.

## Patrones de diseño
La resolución de fronteras se mantiene en el módulo de dominio y la interfaz comunica las acciones y el estado. Las pruebas cubren selección, límites y representación.
