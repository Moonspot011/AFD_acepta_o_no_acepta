%{
#include "afd.tab.h"

int yywrap(void) { return 1; }
%}

%%

[0-9a-zA-Z]   { yylval.c = yytext[0]; return SYMBOL; }
\n            { return ENDLINE; }
[ \t\r]       ;   /* ignorar espacios */
.             ;   /* ignorar otros caracteres */
<<EOF>>       { return 0; }   /* fin real de la entrada */

%%