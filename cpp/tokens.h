#ifndef TOKENS_H
#define TOKENS_H

typedef enum {
    TOK_EOF = 0,
    TOK_IF,
    TOK_THEN,
    TOK_ELSE,
    TOK_AND,
    TOK_OR,
    TOK_MAX_DOSE,
    TOK_IDENT,
    TOK_NUMBER,
    TOK_ASSIGN,     /* = */
    TOK_EQ,         /* == */
    TOK_NEQ,        /* != */
    TOK_LT,         /* < */
    TOK_GT,         /* > */
    TOK_LE,         /* <= */
    TOK_GE,         /* >= */
    TOK_PLUS,       /* + */
    TOK_MINUS,      /* - */
    TOK_MULT,       /* * */
    TOK_DIV,        /* / */
    TOK_LPAREN,     /* ( */
    TOK_RPAREN,     /* ) */
    TOK_SEMI,       /* ; */
    TOK_INVALID
} TokenType;

typedef struct {
    TokenType type;
    double value;
    char lexeme[64];
} Token;

typedef struct {
    double age;
    double weight;
    double max_safe_dose;
    char symptom[32];
    char disease[32];
} PatientContext;

/* Scanner helpers implemented in scanner.l */
void set_input_string(const char *str);
void free_input_string(void);
int get_next_token(Token *out_tok);

/* Parser & Validator implemented in parser.c */
int parse_and_validate_rule(const char *rule,
                            const PatientContext *ctx,
                            double *out_dose,
                            char *out_drug,
                            int drug_buf_size,
                            char *out_disease,
                            int disease_buf_size);

const char *suggest_disease(const PatientContext *ctx);
const char *suggest_default_drug(const PatientContext *ctx);
int is_known_symptom(const char *s);
int is_known_disease(const char *d);
int is_known_drug(const char *dr);

#endif
