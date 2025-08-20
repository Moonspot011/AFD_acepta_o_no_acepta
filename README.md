Este proyecto implementa un AFD (Autómata Finito Determinista) en dos versiones:

- Python puro

- C con Flex y Bison

Ambas versiones leen la configuración del autómata desde un archivo conf.txt y evalúan cadenas de prueba desde un archivo cadenas.txt.

Estructura del repositorio:
AFD/
├── python/
│   ├── conf.txt
│   ├── cadenas.txt
│   └── afd.py
├── c/
│   ├── afd.l
│   ├── afd.y
│   ├── main.c
│   ├── conf.txt
│   └── cadenas.txt
└── README.md

Versión en Python:

cd python
python3 afd.py

El programa pedirá las rutas de conf.txt y cadenas.txt y luego imprimirá, para cada cadena:

acepta
acepta
acepta
NO acepta
NO acepta

Versión en C con Flex y Bison:

Compilación:

bison -d afd.y
flex afd.l
gcc main.c afd.tab.c lex.yy.c -o afd

Ejecución:

./afd

El programa pedirá las rutas de conf.txt y cadenas.txt y luego dará la misma salida que la versión de Python.
