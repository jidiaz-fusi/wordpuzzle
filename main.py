# main.py (versión comentada línea por línea)
# Archivo original referenciado: main.py. :contentReference[oaicite:1]{index=1}

import os                      # Importa el módulo 'os' para operaciones con el sistema de archivos (rutas, cwd, etc.)
import random                  # Importa 'random' para elegir letras aleatorias y mezclar listas
import string                  # Importa 'string' para acceder a constantes como ascii_uppercase
from typing import List, Set, Tuple, Optional
# Importa tipos de ayuda (List, Set, Tuple, Optional) para anotaciones de tipo, ayudan a entender qué esperan las funciones

import tkinter as tk           # Importa tkinter con alias 'tk' para construir la interfaz gráfica
from tkinter import ttk, messagebox
from tkinter.font import Font
# Importa 'ttk' (widgets estilizados) y 'messagebox' para mostrar diálogos simples

from collections import Counter
# Importa Counter para contar elementos (p. ej. frecuencia de letras en el tablero)

# ===========================
#        TRIE NODE
# ===========================
class TrieNode:
    def __init__(self):
        self.children = {}      # {char: TrieNode} -> diccionario que guarda hijos por carácter
        self.is_end_of_word = False
        # Flag que indica si el nodo representa el final de una palabra completa

# ===========================
#        DICTIONARY
# ===========================
class Dictionary:
    """
    Trie persistido en un TXT simple (una palabra por línea).
    Todas las palabras se guardan en minúscula en el Trie.
    """
    def __init__(self, txt_path: str = "spanish_words.txt"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        # base_dir = carpeta donde está este archivo .py
        self.path = os.path.join(base_dir, txt_path) if not os.path.isabs(txt_path) else txt_path
        # Si el txt_path no es absoluto, lo convierte en absoluto relativo al directorio del script

        self.root = TrieNode()
        # Nodo raíz del trie (estructura de prefijos)
        self._words_cache: Optional[List[str]] = None
        # Cache para iterar palabras rápidamente sin recorrer el trie cada vez
        self.load_or_create()
        # Intenta cargar el diccionario desde el archivo; si no existe, crea uno por defecto

    def load_or_create(self) -> None:
        print(f"[Dictionary] Ruta esperada: {self.path}")
        print(f"[Dictionary] cwd: {os.getcwd()}")
        # Imprime ruta esperada y directorio actual para debug (útil si el archivo no se encuentra)

        if os.path.exists(self.path):
            print(f"[Dictionary] Archivo encontrado: {self.path} (size={os.path.getsize(self.path)} bytes). Cargando...")
            try:
                self.load_from_txt()
                print(f"[Dictionary] Carga finalizada. Palabras en trie: {self._count_words_estimate()} (estimado).")
                # Después de cargar imprime estimación de cantidad de palabras
            except Exception as e:
                print(f"[Dictionary] Error al cargar {self.path}: {e}")
                raise
                # Si hay error vuelve a lanzar excepción para que quien llame lo sepa
        else:
            print(f"[Dictionary] No existe {self.path}. Creando lista por defecto...")
            self.create_default_wordlist()
            self.load_from_txt()
            # Si no existe el archivo, crea uno con palabras por defecto y lo carga

    def create_default_wordlist(self):
        default_words = [
            "hola", "adios", "casa", "perro", "gato",
            "letra", "juego", "puzzle", "mesa", "silla"
        ]
        # Lista simple por defecto en caso de que no haya archivo de palabras
        with open(self.path, "w", encoding="utf-8") as f:
            for word in default_words:
                f.write(word + "\n")
        # Escribe una palabra por línea en el archivo
        print(f"[Dictionary] Archivo por defecto creado en {self.path} con {len(default_words)} palabras.")

    def insert(self, word: str) -> None:
        node = self.root
        # Empieza desde la raíz
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
                # Crea un nuevo hijo si no existe aún para la letra actual
            node = node.children[char]
            # Avanza al nodo hijo
        node.is_end_of_word = True
        # Marca el nodo final como final de palabra
        # invalidar cache si hay inserciones a runtime
        self._words_cache = None
        # Si se insertan palabras mientras corre el programa, invalida la cache de palabras

    def load_from_txt(self) -> None:
        loaded = 0
        # Contador de palabras cargadas
        with open(self.path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if loaded == 0:
                    line = line.lstrip("\ufeff")
                    # Quita BOM si existe en la primera línea
                if not line:
                    continue
                    # Ignora líneas vacías
                word = line.lower()
                # Convierte a minúsculas para uniformidad
                filtered = "".join(ch for ch in word if ch.isalpha() or ch == "ñ")
                # Filtra carácteres, permitiendo sólo letras (y 'ñ')
                if len(filtered) > 1:
                    self.insert(filtered)
                    loaded += 1
                    # Inserta sólo palabras con longitud > 1
        if loaded == 0:
            print(f"[Dictionary] Atención: se cargaron 0 palabras desde {self.path}. Revisa el contenido del archivo.")
        else:
            print(f"[Dictionary] Se cargaron {loaded} palabras desde {self.path}.")

    def contains(self, word: str) -> bool:
        node = self.root
        w = word.strip().lower()
        # Normaliza la palabra a buscar
        for char in w:
            if char not in node.children:
                return False
                # Si la letra no existe en el trie, la palabra no está
            node = node.children[char]
        return node.is_end_of_word
        # Devuelve True sólo si el nodo final está marcado como palabra completa

    def _count_words_estimate(self):
        count = 0
        stack = [(self.root, "")]
        # Recorre el trie como DFS usando pila; cuenta nodos marcados como fin de palabra
        while stack:
            node, _ = stack.pop()
            if node.is_end_of_word:
                count += 1
            for ch, child in node.children.items():
                stack.append((child, _ + ch))
        return count

    def iterate_words(self) -> List[str]:
        if self._words_cache is not None:
            return self._words_cache
            # Si ya calculamos lista de palabras, la devolvemos desde cache

        words: List[str] = []
        stack = [(self.root, "")]
        while stack:
            node, prefix = stack.pop()
            if node.is_end_of_word:
                words.append(prefix)
            for ch, child in node.children.items():
                stack.append((child, prefix + ch))
        self._words_cache = words
        # Guarda en cache para llamadas futuras
        return words

# ===========================
#        BOARD
# ===========================
class Board:
    """Tablero N x N con letras aleatorias. Tamaño permitido: 3,4,5."""
    ALPHABET = string.ascii_uppercase  # opcional: agregar 'Ñ' si quieres
    VOWELS = "AEIOU"

    def __init__(self, size: int = 4, min_vowels: int = 2):
        if size not in (3, 4, 5):
            raise ValueError("size debe ser 3, 4 o 5")
            # Valida que size esté en los valores permitidos
        max_cells = size * size
        if not (0 <= min_vowels <= max_cells):
            raise ValueError("min_vowels debe estar entre 0 y size*size")
            # Valida min_vowels con respecto al tamaño del tablero
        self.size = size
        self.min_vowels = min_vowels
        self._generate()
        # Genera el tablero al crear la instancia

    def _generate(self) -> None:
        flat = [random.choice(self.ALPHABET) for _ in range(self.size * self.size)]
        # Crea una lista plana con size*size letras aleatorias
        vowel_count = sum(1 for ch in flat if ch in self.VOWELS)
        # Cuenta cuántas vocales hay en la lista plana
        while vowel_count < self.min_vowels:
            idx = random.randrange(len(flat))
            if flat[idx] not in self.VOWELS:
                flat[idx] = random.choice(self.VOWELS)
                vowel_count += 1
        # Si hay menos vocales que el mínimo, reemplaza aleatoriamente consonantes por vocales hasta cumplir el mínimo

        it = iter(flat)
        # Convierte la lista plana en una matriz fila x columna
        self.matrix: List[List[str]] = [
            [next(it) for _ in range(self.size)] for _ in range(self.size)
        ]

    def shuffle(self) -> None:
        flat = [ch for row in self.matrix for ch in row]
        # Aplana la matriz a una lista
        random.shuffle(flat)
        # Mezcla la lista de manera aleatoria
        it = iter(flat)
        for r in range(self.size):
            for c in range(self.size):
                self.matrix[r][c] = next(it)
        # Reconstruye la matriz con el orden mezclado

    def set_size(self, new_size: int, min_vowels: int = None) -> None:
        if new_size not in (3, 4, 5):
            raise ValueError("new_size debe ser 3, 4 o 5")
        self.size = new_size
        if min_vowels is not None:
            max_cells = new_size * new_size
            if not (0 <= min_vowels <= max_cells):
                raise ValueError("min_vowels debe estar entre 0 y size*size")
            self.min_vowels = min_vowels
        self._generate()
        # Permite cambiar el tamaño del tablero y regenera las letras

    def get_matrix(self) -> List[List[str]]:
        return self.matrix
        # Devuelve la matriz interna (lista de listas de letras)

    def pretty_print(self) -> None:
        for row in self.matrix:
            print(" ".join(row))
        # Imprime el tablero en consola para debugging/visión rápida

Position = Tuple[int, int]
# Tipo alias para posiciones (fila, columna)

# ===========================
#        SOLVER
# ===========================
class Solver:
    """
    Solver que determina qué palabras son posibles en el tablero
    tomando solo en cuenta el multiconjunto de letras (conteos),
    sin considerar adyacencia.
    """
    def __init__(self, dictionary: Dictionary, min_len: int = 3):
        self.dictionary = dictionary
        # Referencia al objeto Dictionary (trie) para validar palabras
        self.min_len = max(1, min_len)
        # Longitud mínima de palabra aceptada

    def find_all_words(self, board: Board) -> Set[str]:
        flat = [ch.lower() for row in board.get_matrix() for ch in row]
        # Aplana la matriz del tablero y convierte letras a minúsculas (para comparar con el diccionario)
        board_counts = Counter(flat)
        # Cuenta cuántas veces aparece cada letra en el tablero
        found: Set[str] = set()

        for word in self.dictionary.iterate_words():
            if len(word) < self.min_len:
                continue
            w_counts = Counter(word)
            ok = True
            for ch, cnt in w_counts.items():
                if board_counts.get(ch, 0) < cnt:
                    ok = False
                    break
            # Verifica que para cada letra en la palabra, el tablero tenga al menos esa cantidad
            if ok:
                found.add(word)
                # Si el tablero tiene suficientes letras (sin importar posición), agrega la palabra
        return found
        # Devuelve el conjunto de palabras posibles bajo la regla "sin adyacencia"

# ===========================
#        FOUNDWORDS
# ===========================
class FoundWords:
    """Contenedor simple para almacenar palabras encontradas sin duplicados."""
    def __init__(self):
        self.words = set()
        # Usa un set para garantizar unicidad

    def add(self, word: str) -> None:
        self.words.add(word)

    def exists(self, word: str) -> bool:
        return word in self.words

    def get_all(self) -> List[str]:
        return list(self.words)
        # Devuelve la lista de palabras encontradas (orden no garantizado)

    def count(self) -> int:
        return len(self.words)

# ===========================
#        SCOREMANAGER
# ===========================
class ScoreManager:
    """
    Puntos = max(0, len(word) - 2) por defecto.
    """
    def __init__(self):
        self._total = 0
        # Puntuación total acumulada
        self._scored = set()
        # Palabras ya puntuadas (evita duplicados)

    def _points_for(self, word: str) -> int:
        return max(0, len(word) - 2)
        # Regla simple: una palabra de longitud n da n-2 puntos (mínimo 0)

    def add_word(self, word: str) -> int:
        if word in self._scored:
            return 0
            # Si ya se puntuó, no suma más
        pts = self._points_for(word)
        self._scored.add(word)
        self._total += pts
        return pts
        # Añade la palabra a la lista de puntuadas y actualiza total

    def total(self) -> int:
        return self._total

    def reset(self) -> None:
        self._total = 0
        self._scored.clear()
        # Reinicia marcador y lista de palabras puntuadas

# ===========================
#        GAME
# ===========================
class Game:
    """
    Integra Dictionary, Board, Solver, FoundWords y ScoreManager.
    """
    def __init__(self, dict_path: str = "spanish_words.txt", min_word_len: int = 3):
        self.dictionary = Dictionary(dict_path)
        # Crea/abre el diccionario desde archivo
        self.board: Optional[Board] = None
        self.solver: Optional[Solver] = None
        self.found = FoundWords()
        self.score = ScoreManager()
        self.min_word_len = max(1, min_word_len)
        self._possible_words: Set[str] = set()
        # Estado inicial: aún no hay tablero ni solver hasta start_new()

    def start_new(self, size: int = 4, min_vowels: Optional[int] = None) -> None:
        if min_vowels is None:
            self.board = Board(size)
        else:
            self.board = Board(size, min_vowels=min_vowels)
        # Crea nuevo tablero con tamaño y mínimo de vocales opcional
        self.solver = Solver(self.dictionary, min_len=self.min_word_len)
        self.found = FoundWords()
        self.score = ScoreManager()
        # Resetea estado de palabras encontradas y puntaje
        self.recompute_possible_words()
        # Recalcula las palabras posibles en el nuevo tablero

    def recompute_possible_words(self) -> None:
        if self.solver and self.board:
            self._possible_words = self.solver.find_all_words(self.board)
        else:
            self._possible_words = set()
        # Si no hay tablero o solver, lista vacía

    def submit_word(self, word: str):
        if self.board is None:
            return False, "No hay partida iniciada. Llama a start_new(size)."
            # No permite enviar palabras sin iniciar partida
        if not word or not isinstance(word, str):
            return False, "Entrada inválida."
        w = word.strip().lower()
        if len(w) < self.min_word_len:
            return False, f"Palabra demasiado corta (mínimo {self.min_word_len} letras)."
        if not self.dictionary.contains(w):
            return False, "Palabra no encontrada en el diccionario."
        if w not in self._possible_words:
            return False, "Palabra no se puede formar en el tablero actual."
        if self.found.exists(w):
            return False, "Palabra ya fue encontrada."
        # Se realizan una a una las validaciones: longitud, existencia en diccionario,
        # posibilidad con el multiconjunto de letras del tablero y no duplicado

        self.found.add(w)
        pts = self.score.add_word(w)
        return True, pts
        # Si todo OK, añade la palabra a found y suma puntos, devolviendo (True, pts)

    def get_board_matrix(self) -> List[List[str]]:
        return self.board.get_matrix() if self.board else []
        # Devuelve la matriz del tablero o lista vacía si no hay partida

    def pretty_print_board(self) -> None:
        if self.board is None:
            print("No hay tablero.")
            return
        self.board.pretty_print()
        # Imprime el tablero en consola si existe

    def get_found_words(self) -> List[str]:
        return self.found.get_all()

    def count_found(self) -> int:
        return self.found.count()

    def get_score(self) -> int:
        return self.score.total()

    def get_possible_words(self) -> Set[str]:
        return set(self._possible_words)

    def possible_count(self) -> int:
        return len(self._possible_words)

# ===========================
#        TKINTER UI
# ===========================

class TkinterUI:
  # Paleta neón
    BG_DARK = "#071224"
    PANEL = "#0b1a2a"
    CELL_BG = "#071827"
    SELECT_BG = "#00E5FF"
    ACCENT = "#9b59ff"
    ACCENT2 = "#7CFF00"
    TEXT = "#E6F7FF"
    MUTED = "#9fb3c8"

    def __init__(self, master, game):
        import tkinter as tk
        from tkinter import ttk, messagebox
        from tkinter.font import Font

        self.master = master
        self.game = game

        # ---- FUENTES ----
        self.FONT_UI = Font(family="Consolas", size=16, weight="bold")
        self.FONT_BOLD = Font(family="Consolas", size=16, weight="bold")
        self.FONT_CELL = Font(family="Consolas", size=18, weight="bold")

                # ---- CONFIGURACIÓN DE ESTILOS ttk ----
        style = ttk.Style(master)
        try:
            style.theme_use("clam")
        except:
            pass
        style.configure(".", font=self.FONT_UI)

        # ventana principal
        master.title("Word Puzzle")
        master.resizable(False, False)
        master.configure(bg=self.BG_DARK)
        pad = 10 

        # Frames
        style.configure("TFrame", background=self.PANEL)
        style.configure("TLabelframe", background=self.PANEL, foreground=self.TEXT,
                        font=self.FONT_BOLD)
        style.configure("TLabelframe.Label", background=self.PANEL, foreground=self.TEXT)

        # Labels y entradas
        style.configure("TLabel", background=self.PANEL, foreground=self.TEXT, font=self.FONT_UI)
        style.configure("TEntry",
                        fieldbackground=self.PANEL,
                        background=self.PANEL,
                        foreground=self.TEXT,
                        borderwidth=2,
                        insertbackground=self.TEXT,
                        font=self.FONT_UI)

        # Menú desplegable (OptionMenu)
        style.configure("TMenubutton",
                        background=self.ACCENT,
                        foreground=self.TEXT,
                        arrowcolor=self.TEXT,
                        font=self.FONT_UI)
        style.map("TMenubutton",
                  background=[("active", self.ACCENT2)],
                  foreground=[("active", self.BG_DARK)])

        # Botones
        style.configure("TButton",
                        background=self.ACCENT,
                        foreground=self.TEXT,
                        font=self.FONT_UI,
                        padding=6)
        style.map("TButton",
                  background=[("active", self.ACCENT2)],
                  foreground=[("active", self.BG_DARK)])

        # ---- ESTADO ----
        self.selected_positions = []
        self.current_word = ""

        # ======== TOP CONTROLS ========
        top_frame = ttk.Frame(master, padding=pad)
        top_frame.grid(row=0, column=0, columnspan=2, sticky="", padx=pad, pady=(pad, 0))

        ttk.Label(top_frame, text="Tamaño:").grid(row=0, column=0, sticky="")

        self.size_var = tk.IntVar(value=4)

        # *** OPTIONMENU corregido ***
        size_menu = ttk.OptionMenu(top_frame, self.size_var, 4, 3, 4, 5)
        size_menu.grid(row=0, column=1, sticky="w", padx=(6, 12))

        ttk.Button(top_frame, text="Nueva partida", command=self.cmd_new).grid(row=0, column=2, padx=pad)
        ttk.Button(top_frame, text="Solver", command=self.cmd_show_possible).grid(row=0, column=3)
        #ttk.Button(top_frame, text="Mezclar", command=self.cmd_shuffle).grid(row=0, column=3, padx=6)

        # ======== TABLERO ========
        # Contenedor general para botón Mezclar + tablero
        self.board_container = ttk.Frame(master)
        self.board_container.grid(row=1, column=0, padx=pad, pady=(8, pad))

        # Botón Mezclar centrado encima del tablero
        self.shuffle_button = ttk.Button(self.board_container, text="Mezclar", command=self.cmd_shuffle)
        self.shuffle_button.grid(row=0, column=0, pady=(0, 12))

        # Frame real del tablero debajo
        self.board_frame = ttk.LabelFrame(self.board_container, padding=pad, text="Tablero")
        self.board_frame.grid(row=1, column=0)


        # ======== PANEL DERECHO ========
        right = ttk.Frame(master, padding=pad)
        right.grid(row=1, column=1, padx=(0, pad), pady=(8, pad), sticky="ns")

        # ===== Entrada palabra =====
        sub = ttk.Frame(right)
        sub.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        ttk.Label(sub, text="Palabra actual:").grid(row=0, column=0, sticky="w")

        self.entry_word = ttk.Entry(sub, width=30)
        self.entry_word.grid(row=1, column=0, pady=5, sticky="w")

        ttk.Button(sub, text="Enviar", command=self.cmd_submit).grid(row=1, column=1, padx=7)
        ttk.Button(sub, text="Borrar última", command=self.cmd_undo).grid(row=2, column=0, pady=6, sticky="w")
        ttk.Button(sub, text="Limpiar selección", command=self.clear_selection).grid(row=2, column=1, sticky="w")

        # ===== Palabras encontradas =====
        found_frame = ttk.LabelFrame(right, text="Palabras encontradas", padding=8)
        found_frame.grid(row=1, column=0, sticky="nsew")

        # *** LISTBOX corregido ***
        self.found_listbox = tk.Listbox(found_frame, height=14, width=30,
                                        bg=self.PANEL,
                                        fg=self.TEXT,
                                        font=self.FONT_UI,
                                        highlightthickness=0,
                                        bd=0,
                                        relief="flat",
                                        selectbackground=self.SELECT_BG)
        self.found_listbox.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(found_frame, command=self.found_listbox.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.found_listbox.config(yscrollcommand=scroll.set)

        # ===== Puntaje =====
        score_frame = ttk.Frame(right)
        score_frame.grid(row=2, column=0, pady=(10, 0))
        ttk.Label(score_frame, text="Puntaje:").grid(row=0, column=0, sticky="w")
        self.score_var = tk.StringVar(value="0")
        ttk.Label(score_frame, textvariable=self.score_var, font=self.FONT_BOLD).grid(row=0, column=1, padx=6)

        # ===== Barra de estado =====
        status_frame = ttk.Frame(master)
        status_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=pad, pady=(0, pad))

        self.status_var = tk.StringVar(value="WORD PUZZLE")
        ttk.Label(status_frame, textvariable=self.status_var, anchor="w").pack(fill="x")

        master.grid_columnconfigure(0, weight=1)
        master.grid_columnconfigure(1, weight=0)

        # limpiar selección al escribir manualmente
        self.entry_word.bind("<Key>", self.on_entry_key)

        # Inicializar interfaz
        self.update_ui_state()
        # columna izquierda (tablero) NO debe expandirse horizontalmente
        self.master.grid_columnconfigure(0, weight=0)

        # columna derecha (panel lateral) sí puede expandirse si hace falta
        self.master.grid_columnconfigure(1, weight=1)


    # ===================== SELECCIÓN =======================

    def on_cell_click(self, r, c):
        if self.game.board is None:
            return

        pos = (r, c)

        if pos in self.selected_positions:
            self.selected_positions.remove(pos)
            self._deselect_label(pos)
        else:
            self.selected_positions.append(pos)
            self._select_label(pos)

        self.current_word = "".join(
            self.game.board.get_matrix()[rr][cc] for rr, cc in self.selected_positions
        ).lower()

        self.entry_word.delete(0, tk.END)
        self.entry_word.insert(0, self.current_word)

    def _select_label(self, pos):
        r, c = pos
        lbl = self.cell_labels[r][c]
        lbl.config(bg=self.SELECT_BG, fg=self.BG_DARK, relief="raised", bd=3)

    def _deselect_label(self, pos):
        r, c = pos
        lbl = self.cell_labels[r][c]
        lbl.config(bg=self.CELL_BG, fg=self.TEXT, relief="ridge", bd=1)

    def clear_selection(self):
        for pos in self.selected_positions:
            self._deselect_label(pos)
        self.selected_positions.clear()
        self.entry_word.delete(0, tk.END)

    def cmd_undo(self):
        if not self.selected_positions:
            return
        last = self.selected_positions.pop()
        self._deselect_label(last)
        word = "".join(self.game.board.get_matrix()[r][c] for r, c in self.selected_positions)
        self.entry_word.delete(0, tk.END)
        self.entry_word.insert(0, word)

    def on_entry_key(self, event):
        if self.selected_positions:
            for pos in self.selected_positions:
                self._deselect_label(pos)
            self.selected_positions.clear()

    # ====================== UI ===========================

    def update_ui_state(self):
        board = self.game.board
        for w in self.board_frame.winfo_children():
            w.destroy()

        if board is None:
            self.cell_labels = []
            return

        n = board.size
        matrix = board.get_matrix()

        self.cell_labels = []

        for r in range(n):
            row = []
            for c in range(n):
                val = matrix[r][c]
                lbl = tk.Label(
                    self.board_frame,
                    text=val,
                    font=self.FONT_CELL,
                    width=3,
                    bg=self.CELL_BG,
                    fg=self.TEXT,
                    relief="ridge",
                    bd=2,
                    padx=12,
                    pady=12
                )
                lbl.grid(row=r, column=c, padx=6, pady=6)
                lbl.bind("<Button-1>", lambda e, rr=r, cc=c: self.on_cell_click(rr, cc))
                row.append(lbl)
            self.cell_labels.append(row)

        self.refresh_found_and_score()

    def refresh_found_and_score(self):
        self.found_listbox.delete(0, tk.END)
        for w in sorted(self.game.get_found_words()):
            self.found_listbox.insert(tk.END, w)
        self.score_var.set(str(self.game.get_score()))

    # ====================== COMANDOS ======================

    def cmd_new(self):
        size = int(self.size_var.get())
        try:
            self.game.start_new(size)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar partida: {e}")
            return

        self.selected_positions.clear()
        self.entry_word.delete(0, tk.END)
        self.update_ui_state()

    def cmd_shuffle(self):
        if self.game.board is None:
            return
        self.game.board.shuffle()
        self.game.recompute_possible_words()
        self.selected_positions.clear()
        self.entry_word.delete(0, tk.END)
        self.update_ui_state()

    def cmd_submit(self):
        if self.game.board is None:
            return

        if self.selected_positions:
            word = "".join(
                self.game.board.get_matrix()[r][c] for r, c in self.selected_positions
            )
        else:
            word = self.entry_word.get().strip()

        if not word:
            return

        ok, info = self.game.submit_word(word)

        if ok:
            self.clear_selection()
            self.refresh_found_and_score()
            self.status_var.set(f"WORD PUZZLE")
        else:
            self.status_var.set(f"Rechazada: {info}")

    def cmd_show_possible(self):
        if self.game.board is None:
            return
        possible = sorted(self.game.get_possible_words())
        top = tk.Toplevel(self.master)
        top.title("Palabras posibles")
        top.configure(bg=self.BG_DARK)

        lbl = ttk.Label(top, text=f"Total: {len(possible)} palabras")
        lbl.pack(anchor="w", padx=12, pady=6)

        listbox = tk.Listbox(top, bg=self.PANEL, fg=self.TEXT, font=self.FONT_UI)
        listbox.pack(fill="both", expand=True, padx=12, pady=12)

        for w in possible[:1000]:
            listbox.insert(tk.END, w)


if __name__ == "__main__":
    g = Game("spanish_words.txt", min_word_len=3)
    # Crea instancia del juego con ruta al diccionario y longitud mínima de palabras
    g.start_new(4)
    # Inicia una nueva partida por defecto de tamaño 4x4
    root = tk.Tk()
    ui = TkinterUI(root, g)
    root.minsize(600, 420)
    root.mainloop()
    # Inicia el bucle principal de tkinter y muestra la interfaz
