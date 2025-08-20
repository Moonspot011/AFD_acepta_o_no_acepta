#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_ESTADOS 100
#define MAX_ALFABETO 50

extern FILE *yyin;
extern int yyparse();

typedef struct {
    char *estados[MAX_ESTADOS];
    int num_estados;

    char alfabeto[MAX_ALFABETO];
    int num_simbolos;

    char *inicial;
    char *aceptacion[MAX_ESTADOS];
    int num_aceptacion;

    char *transiciones[MAX_ESTADOS][MAX_ALFABETO];
} DFA;

extern DFA afd;

// --- helper para recortar espacios ---
static char* recortar(char *s) {
    while (*s==' ' || *s=='\t' || *s=='\r' || *s=='\n') s++;
    char *end = s + strlen(s);
    while (end > s && (end[-1]==' ' || end[-1]=='\t' || end[-1]=='\r' || end[-1]=='\n')) --end;
    *end = '\0';
    return s;
}

// -------- funciones para cargar conf.txt --------

void cargar_conf(const char *archivo) {
    FILE *f = fopen(archivo, "r");
    if (!f) {
        perror("No se pudo abrir conf.txt");
        exit(1);
    }

    char linea[256];
    while (fgets(linea, sizeof(linea), f)) {
        if (strncmp(linea, "estados:", 8) == 0) {
            char *tok = strtok(linea+8, " \t\n");
            while (tok) {
                afd.estados[afd.num_estados++] = strdup(tok);
                tok = strtok(NULL, " \t\n");
            }
        }
        else if (strncmp(linea, "alfabeto:", 9) == 0) {
            char *tok = strtok(linea+9, " \t\n");
            while (tok) {
                afd.alfabeto[afd.num_simbolos++] = tok[0];
                tok = strtok(NULL, " \t\n");
            }
        }
        else if (strncmp(linea, "inicial:", 8) == 0) {
            char *p = recortar(linea + 8); 
            afd.inicial = strdup(p);
        }
        else if (strncmp(linea, "aceptacion:", 11) == 0) {
            char *tok = strtok(linea+11, " \t\n");
            while (tok) {
                afd.aceptacion[afd.num_aceptacion++] = strdup(tok);
                tok = strtok(NULL, " \t\n");
            }
        }
        else if (strncmp(linea, "transiciones:", 13) == 0) {
            // leer las siguientes líneas de transiciones
            while (fgets(linea, sizeof(linea), f)) {
                if (linea[0] == '\n' || linea[0] == '\0') break;
                char q[50], a, qn[50];
                if (sscanf(linea, "%s %c %s", q, &a, qn) == 3) {
                    int i, j;
                    for (i=0; i<afd.num_estados; i++) {
                        if (strcmp(afd.estados[i], q) == 0) break;
                    }
                    for (j=0; j<afd.num_simbolos; j++) {
                        if (afd.alfabeto[j] == a) break;
                    }
                    afd.transiciones[i][j] = strdup(qn);
                }
            }
        }
    }
    fclose(f);
}

DFA afd = { .num_estados=0, .num_simbolos=0, .num_aceptacion=0 };

int main() {
    char conf_file[100], cadenas_file[100];
    printf("Ingresa la ruta de conf.txt: ");
    scanf("%s", conf_file);
    printf("Ingresa la ruta de cadenas.txt: ");
    scanf("%s", cadenas_file);

    cargar_conf(conf_file);

    yyin = fopen(cadenas_file, "r");
    if (!yyin) {
        perror("Error al abrir cadenas.txt");
        exit(1);
    }

    yyparse();

    fclose(yyin);
    return 0;
}
