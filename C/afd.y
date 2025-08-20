%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_ESTADOS 100
#define MAX_ALFABETO 50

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

DFA afd;
char estado_actual[50];
char buffer[1000];
int pos_buffer = 0;

int symbol_index(char c);
char* transition(char *estado, char simbolo);
void iniciar_dfa();
void procesar_cadena();

extern int yylex();
extern FILE *yyin;
int yyerror(const char *s);
%}

%union { char c; }

%token <c> SYMBOL
%token ENDLINE

%%

input
  : /* vacío */
  | input linea
  ;

linea
  : simbolos ENDLINE   { procesar_cadena(); pos_buffer = 0; }
  | simbolos           { if (pos_buffer > 0) { procesar_cadena(); } pos_buffer = 0; }
  ;

simbolos
  : /* vacío */
  | simbolos SYMBOL    { buffer[pos_buffer++] = $2; buffer[pos_buffer] = '\0'; }
  ;
%%

int symbol_index(char c) {
    for (int i=0; i<afd.num_simbolos; i++) if (afd.alfabeto[i] == c) return i;
    return -1;
}

char* transition(char *estado, char simbolo) {
    int i, j;
    for (i=0; i<afd.num_estados; i++) {
        if (strcmp(afd.estados[i], estado) == 0) {
            j = symbol_index(simbolo);
            if (j == -1) return NULL;
            return afd.transiciones[i][j];
        }
    }
    return NULL;
}

void iniciar_dfa() { strcpy(estado_actual, afd.inicial); }

int pertenece(char *estado, char *lista[], int n) {
    for (int i=0; i<n; i++) if (strcmp(lista[i], estado) == 0) return 1;
    return 0;
}

void procesar_cadena() {
    iniciar_dfa();
    for (int i=0; i<pos_buffer; i++) {
        char *nuevo = transition(estado_actual, buffer[i]);
        if (!nuevo) { printf("NO acepta\n"); return; }
        strcpy(estado_actual, nuevo);
    }
    printf(pertenece(estado_actual, afd.aceptacion, afd.num_aceptacion) ? "acepta\n" : "NO acepta\n");
}

int yyerror(const char *s) { fprintf(stderr, "Error: %s\n", s); return 0; }
