# Word Puzzle -- Juego de búsqueda de palabras con Trie y Tkinter

Word Puzzle es un juego tipo "sopa de letras inversa" donde, dado un
tablero de letras aleatorias, el jugador debe encontrar todas las
palabras válidas posibles.\
El programa usa estructuras de datos eficientes (principalmente un
**Trie**) para validar palabras en tiempo real y determinar qué
combinaciones son posibles en el tablero.

Incluye: - Generación de tableros N×N con mínimo de vocales. -
Validación inteligente usando un diccionario en español. - Buscador de
palabras posibles basado en multiconjuntos de letras (sin adyacencia). -
Interfaz gráfica creada con **Tkinter**. - Sistema de puntuación y
registro de palabras encontradas.

## Características principales

### Diccionario basado en Trie

El archivo `spanish_words.txt` funciona como fuente de datos. Todas las
palabras se cargan en un **Trie** para permitir validaciones rápidas y
eficientes.

### Tablero aleatorio configurable

-   Tamaños permitidos: **3×3**, **4×4**, **5×5**
-   Opción de exigir un mínimo de vocales
-   Función *shuffle* para remezclar las letras

### Solver inteligente

Determina todas las palabras posibles usando un análisis de frecuencias
de letras, sin reglas de adyacencia.

### Interfaz Tkinter

Permite seleccionar celdas libres, escribir manualmente, ver palabras
posibles, consultar puntaje y más.

------------------------------------------------------------------------

## Estructuras de datos utilizadas

### Árbol Trie

Empleados en `Dictionary` y `TrieNode` para validar palabras
eficientemente.

### Matriz

El tablero se modela como una matriz N×N, manejada como lista de listas.

### HashMaps (diccionarios)

Usados en: - `TrieNode.children` - `Counter` para conteo de letras -
Registro de puntaje y palabras encontradas

------------------------------------------------------------------------

## Arquitectura del proyecto

    .
    ├── main.py
    ├── spanish_words.txt
    └── README.md

Clases principales: `TrieNode`, `Dictionary`, `Board`, `Solver`,
`FoundWords`, `ScoreManager`, `Game`, `TkinterUI`.

------------------------------------------------------------------------

## Instalación y ejecución

### 1. Clona el repositorio

    git clone https://github.com/jidiaz-fusi/wordpuzzle
    cd word-puzzle

### 2. Ejecuta el juego

    python main.py

------------------------------------------------------------------------

## Diccionario (spanish_words.txt)

Archivo de texto con **una palabra por línea**.\
Si no existe, el programa genera uno automáticamente.

------------------------------------------------------------------------

## Modo de uso

-   Crea partida nueva
-   Selecciona celdas o escribe manualmente
-   Envía palabras
-   Mezcla el tablero
-   Consulta palabras posibles
-   Sistema de puntos:

------------------------------------------------------------------------

## Contribuir

1.  Haz fork\
2.  Crea una rama\
3.  Haz commit\
4.  Abre un pull request

------------------------------------------------------------------------

## Licencia

MIT License
