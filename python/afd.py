KEYMAP = {
    'estados': 'states', 'states': 'states',
    'alfabeto': 'alphabet', 'alphabet': 'alphabet',
    'inicial': 'start', 'start': 'start',
    'aceptacion': 'accepting', 'finales': 'accepting', 'accept': 'accepting', 'accepting': 'accepting',
    'transiciones': 'transitions', 'delta': 'transitions',
    'modo': 'mode', 'mode': 'mode',
}

class AFD:
    def __init__(self, estados, alfabeto, comienzo, aceptado, transiciones):
        self.estados = estados
        self.alfabeto = alfabeto
        self.comienzo = comienzo
        self.aceptado = aceptado
        self.transiciones = transiciones
        
    def completa_con_sink(self):
        # '⊘' es un simbolo que reemplaza el error al faltar un transicion
        # mandandolo a un estado de sumidero, en el cual todas las transiciones vuelven a el mismo
        # por lo que nunca estar en un estado de aceptacion
        sink = '⊘'
        if sink in self.estados:
            i = 1
            while "⊘" + str(i) in self.estados:
                i += 1
            sink = "⊘" + str(i)
        
        added = False
        #recorre todos los pares (estado, simbolo) posibles
        #si falta una definicion para el par en el diccionario se asigna sink
        #por lo que no abra situacion en la que no exista simbolo
        for q in list(self.estados):
            for a in self.alfabeto:
                if (q, a) not in self.transiciones:
                    self.transiciones[(q, a)] = sink
                    added = True
                  
        #si es necesario crear alguna transicion a sink
        if added:
            for a in self.alfabeto:
                self.transiciones[(sink, a)] = sink
            # agregar sink al conjunto de estados
            self.estados.add(sink)
            
    def paso(self, estado, simbolo):
        if (estado, simbolo) not in self.transiciones:
            raise ValueError("Transicion no definida: δ(" + estado + "," + simbolo + ")")
        return self.transiciones[(estado,simbolo)]
        
    # simula la ejecución del autómata sobre una cadena
    # returna true si termina en un estado de aceptacion
    def acepta(self, s):
        q = self.comienzo
        for sim in s:
            q = self.paso(q, sim)
        return q in self.aceptado
        
# convierte una línea del archivo de configuración en una lista limpia
def tokenizar_set(valor):
    valor = valor.replace(',',' ')
    partes = [p for p in valor.strip().split() if p]
    return partes

def parse_config(camino):
    try:
        f = open(camino, 'r', encoding='utf-8')
        leer_lineas = f.readlines()
        f.close()
    except:
        raise ValueError("No se puede abrir " + camino)
    
    # quita comentarios y limpia espacios sobrantes 
    # de cada linea del archivo de configuracion
    def scrip_comentario(linea):
        if '#' in linea:
            linea = linea.split('#', 1)[0]
        return linea.strip()
    
    # lista de lineas quitandole los comentarios y espacios
    lineas = [scrip_comentario(ln) for ln in leer_lineas]
    # elimina las lineas que quedaron vacias
    lineas = [ln for ln in lineas if ln]
    
    seccion = None
    transiciones_buf = []
    estados = None
    alfabeto = None
    comienzo = None
    aceptado = None
    mode = 'permisivo'
    
    for ln in lineas:
        if ':' in ln:
            # la linea se divide en 2 variables
            # antes y despues de los 2 puntos
            key_row, valor = ln.split(':', 1)
            # quitar espacios y volver minusculas
            key_row = key_row.strip().lower()
            valor = valor.strip()
            key = KEYMAP.get(key_row)
            
            if key is None:
                raise ValueError("Clave desconocida: " + key_row)
            if key == 'states':
                estados = set(tokenizar_set(valor))
            elif key == 'alphabet':
                alfabeto = set(tokenizar_set(valor))
            elif key == 'start':
                comienzo = valor
            elif key == 'accepting':
                aceptado = set(tokenizar_set(valor))
            elif key == 'mode':
                val = valor.lower()
                if val in ['estricto', 'strict']:
                    mode = 'estricto'
                else:
                    mode = 'permisivo'
            elif key == 'transitions':
                seccion = 'transitions'
            continue
        
        if seccion == 'transitions':
            #filtrar elementos vacios
            cols = [c for c in ln.strip().split() if c]
            # verificar que la linea tenga 3 partes
            if len(cols) != 3:
                raise ValueError("Línea de transición inválida: " + ln)
            # q = estado origen
            # a = simbolo del alfabeto
            # qn = estado destino
            q, a, qn = cols
            transiciones_buf.append((q, a, qn))
        
    if estados is None: raise ValueError("Falta 'estados'")
    if alfabeto is None: raise ValueError("Falta 'alfabeto'")
    if comienzo is None: raise ValueError("Falta 'inicial'")
    if aceptado is None: raise ValueError("Falta 'aceptacion'")
    
    if comienzo not in estados:
        raise ValueError("Estado inicial no está en 'estados'")
    
    for a in aceptado:
        if a not in estados:
            raise ValueError("Estado de aceptación no definido: " + a)
        
    transiciones = {}
    for q, a, qn in transiciones_buf:
        if q not in estados:
            raise ValueError("Estado inexistente en transición: " + q)
        if qn not in estados:
            raise ValueError("Destino inexistente en transición: " + qn)
        if a not in alfabeto:
            raise ValueError("Símbolo fuera de alfabeto: " + a)
        if (q, a) in transiciones:
            raise ValueError("Transición duplicada para δ(" + q + "," + a + ")")
        transiciones[(q, a)] = qn
        
    afd = AFD(estados, alfabeto, comienzo, comienzo, transiciones)
    
    if mode == 'permisivo':
        afd.completa_con_sink()
    else:
        ausente = []
        for q in estados:
            for a in alfabeto:
                if (q, a) not in transiciones:
                    ausente.append((q, a))
        
        if ausente:
            raise ValueError("Faltan transiciones en modo estricto")
        
    return afd

def leer_strings(camino):
    try:
        f = open(camino, 'r', encoding='utf-8')
        # quita los saltos de lineas de las lineas
        # tambien quita el retorno de carro
        lineas = [ln.rstrip('\n').rstrip('\r') for ln in f]
        f.close()
        return lineas
    except:
        raise ValueError("No se pudo abrir " + camino)
    
def main():
    # strip() elimina los espacios en blanco
    conf_camino = input("Ingresa la ruta de conf.txt: ").strip()
    strigs_camino = input("Ingrese la ruta de Cadenas.txt: ").strip()
    try: 
        afd = parse_config(conf_camino)
        inputs = leer_strings(strigs_camino)
    except ValueError as e:
        print(str(e))
        return
    
    for i in inputs:
        try:
            ok = afd.acepta(i)
        except ValueError as e:
            print(str(e))
            return
        
        if ok:
            print("acepta")
        else:
            print("NO acepta")

if __name__ == '__main__':
    main()
