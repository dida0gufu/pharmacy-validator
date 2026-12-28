#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include "tokens.h"

static Token lookahead;
static PatientContext active_ctx;
static int has_error = 0;

static const char *KNOWN_SYMPTOMS[8] = {
    "fever", "pain", "infection", "cough",
    "allergies", "nausea", "diarrhea", "acid_reflux"
};

static const char *KNOWN_DISEASES[9] = {
    "influenza", "migraine", "bacterial_infection",
    "bronchitis", "allergic_rhinitis", "gastritis",
    "acute_enteritis", "gerd", "common_cold"
};

static const char *KNOWN_DRUGS[11] = {
    "Paracetamol", "Ibuprofen", "Amoxicillin", "Azithromycin",
    "Cetirizine", "Loratadine", "Ondansetron", "Loperamide",
    "Oral_Rehydration_Salts", "Omeprazole", "Dextromethorphan"
};

static int eq_ci(const char *a, const char *b) {
    while (*a && *b) {
        if (tolower((unsigned char)*a) != tolower((unsigned char)*b))
            return 0;
        a++;
        b++;
    }
    return *a == *b;
}

int is_known_symptom(const char *s) {
    int i;
    for (i = 0; i < 8; i++) {
        if (eq_ci(s, KNOWN_SYMPTOMS[i])) return 1;
    }
    return 0;
}

int is_known_disease(const char *d) {
    int i;
    for (i = 0; i < 9; i++) {
        if (eq_ci(d, KNOWN_DISEASES[i])) return 1;
    }
    return 0;
}

int is_known_drug(const char *dr) {
    int i;
    for (i = 0; i < 11; i++) {
        if (eq_ci(dr, KNOWN_DRUGS[i])) return 1;
    }
    return 0;
}

const char *suggest_disease(const PatientContext *ctx) {
    if (eq_ci(ctx->symptom, "fever"))       return "influenza";
    if (eq_ci(ctx->symptom, "pain"))        return "migraine";
    if (eq_ci(ctx->symptom, "infection"))   return "bacterial_infection";
    if (eq_ci(ctx->symptom, "cough"))       return "bronchitis";
    if (eq_ci(ctx->symptom, "allergies"))   return "allergic_rhinitis";
    if (eq_ci(ctx->symptom, "nausea"))      return "gastritis";
    if (eq_ci(ctx->symptom, "diarrhea"))    return "acute_enteritis";
    if (eq_ci(ctx->symptom, "acid_reflux")) return "gerd";
    return "common_cold";
}

const char *suggest_default_drug(const PatientContext *ctx) {
    if (eq_ci(ctx->symptom, "fever"))       return "Paracetamol";
    if (eq_ci(ctx->symptom, "pain"))        return (ctx->age < 12.0) ? "Paracetamol" : "Ibuprofen";
    if (eq_ci(ctx->symptom, "infection"))   return (ctx->age < 12.0) ? "Amoxicillin" : "Azithromycin";
    if (eq_ci(ctx->symptom, "cough"))       return (ctx->age < 12.0) ? "Amoxicillin" : "Dextromethorphan";
    if (eq_ci(ctx->symptom, "allergies"))   return (ctx->age < 12.0) ? "Cetirizine"  : "Loratadine";
    if (eq_ci(ctx->symptom, "nausea"))      return (ctx->age < 12.0) ? "Ondansetron" : "Omeprazole";
    if (eq_ci(ctx->symptom, "diarrhea"))    return (ctx->age < 12.0) ? "Oral_Rehydration_Salts" : "Loperamide";
    if (eq_ci(ctx->symptom, "acid_reflux")) return "Omeprazole";
    return "Paracetamol";
}

static void advance(void) {
    get_next_token(&lookahead);
}

static int expect(TokenType type, const char *msg) {
    if (lookahead.type == type) {
        advance();
        return 1;
    }
    printf("[Syntax Error] Expected %s, found '%s'\n", msg, lookahead.lexeme);
    has_error = 1;
    return 0;
}

static double parse_expr(void);

static double parse_factor(void) {
    double val = 0.0;
    if (has_error) return 0.0;

    if (lookahead.type == TOK_NUMBER) {
        val = lookahead.value;
        advance();
        return val;
    } else if (lookahead.type == TOK_MAX_DOSE) {
        advance();
        return active_ctx.max_safe_dose;
    } else if (lookahead.type == TOK_IDENT) {
        if (eq_ci(lookahead.lexeme, "age")) {
            val = active_ctx.age;
        } else if (eq_ci(lookahead.lexeme, "weight")) {
            val = active_ctx.weight;
        } else {
            printf("[Semantic Error] Unknown numeric variable '%s'\n", lookahead.lexeme);
            has_error = 1;
            return 0.0;
        }
        advance();
        return val;
    } else if (lookahead.type == TOK_LPAREN) {
        advance();
        val = parse_expr();
        expect(TOK_RPAREN, "')'");
        return val;
    } else if (lookahead.type == TOK_INVALID) {
        printf("[Lexical Error] Invalid character '%s'\n", lookahead.lexeme);
        has_error = 1;
        return 0.0;
    } else {
        printf("[Syntax Error] Unexpected token '%s' in expression\n", lookahead.lexeme);
        has_error = 1;
        return 0.0;
    }
}

static double parse_term(void) {
    double left = parse_factor();
    while (!has_error && (lookahead.type == TOK_MULT || lookahead.type == TOK_DIV)) {
        TokenType op = lookahead.type;
        double right;
        advance();
        right = parse_factor();
        if (op == TOK_MULT) {
            left *= right;
        } else {
            if (right == 0.0) {
                printf("[Safety Error] Division by zero in dosage formula\n");
                has_error = 1;
                return 0.0;
            }
            left /= right;
        }
    }
    return left;
}

static double parse_expr(void) {
    double left = parse_term();
    while (!has_error && (lookahead.type == TOK_PLUS || lookahead.type == TOK_MINUS)) {
        TokenType op = lookahead.type;
        double right;
        advance();
        right = parse_term();
        if (op == TOK_PLUS) left += right;
        else left -= right;
    }
    return left;
}

static int parse_simple_condition(void) {
    if (has_error) return 0;

    if (lookahead.type == TOK_IDENT &&
        (eq_ci(lookahead.lexeme, "symptom") || eq_ci(lookahead.lexeme, "disease"))) {
        int is_symptom = eq_ci(lookahead.lexeme, "symptom");
        TokenType op;
        char target[64];
        advance();

        if (lookahead.type != TOK_EQ && lookahead.type != TOK_NEQ) {
            printf("[Syntax Error] Expected '==' or '!=' after %s\n",
                   is_symptom ? "symptom" : "disease");
            has_error = 1;
            return 0;
        }
        op = lookahead.type;
        advance();

        if (lookahead.type != TOK_IDENT) {
            printf("[Syntax Error] Expected %s name\n", is_symptom ? "symptom" : "disease");
            has_error = 1;
            return 0;
        }
        strncpy(target, lookahead.lexeme, 63);
        target[63] = '\0';
        advance();

        if (is_symptom && !is_known_symptom(target)) {
            printf("[Semantic Warning] Unknown symptom '%s' in rule.\n", target);
        }
        if (!is_symptom && !is_known_disease(target)) {
            printf("[Semantic Warning] Unknown disease '%s' in rule.\n", target);
        }

        if (is_symptom) {
            return (op == TOK_EQ) ? eq_ci(active_ctx.symptom, target)
                                  : !eq_ci(active_ctx.symptom, target);
        } else {
            return (op == TOK_EQ) ? eq_ci(active_ctx.disease, target)
                                  : !eq_ci(active_ctx.disease, target);
        }
    }

    {
        double left = parse_expr();
        TokenType op = lookahead.type;
        double right;
        if (op != TOK_EQ && op != TOK_NEQ && op != TOK_LT &&
            op != TOK_GT && op != TOK_LE && op != TOK_GE) {
            printf("[Syntax Error] Expected comparison operator, found '%s'\n", lookahead.lexeme);
            has_error = 1;
            return 0;
        }
        advance();
        right = parse_expr();
        switch (op) {
            case TOK_EQ:  return left == right;
            case TOK_NEQ: return left != right;
            case TOK_LT:  return left <  right;
            case TOK_GT:  return left >  right;
            case TOK_LE:  return left <= right;
            case TOK_GE:  return left >= right;
            default:      return 0;
        }
    }
}

static int parse_condition(void) {
    int result = parse_simple_condition();
    while (!has_error && (lookahead.type == TOK_AND || lookahead.type == TOK_OR)) {
        TokenType op = lookahead.type;
        int rhs;
        advance();
        rhs = parse_simple_condition();
        if (op == TOK_AND) result = (result && rhs);
        else result = (result || rhs);
    }
    return result;
}

static double parse_action(int execute,
                           char *out_drug, int drug_buf_size,
                           char *out_disease, int disease_buf_size) {
    double computed = 0.0;
    char chosen_drug[64];
    char chosen_disease[64];

    strcpy(chosen_drug, suggest_default_drug(&active_ctx));
    strcpy(chosen_disease, active_ctx.disease[0] ? active_ctx.disease : suggest_disease(&active_ctx));

    /* Optional: disease = <NAME> */
    if (lookahead.type == TOK_IDENT && eq_ci(lookahead.lexeme, "disease")) {
        advance();
        expect(TOK_ASSIGN, "'=' after disease");
        if (lookahead.type == TOK_IDENT) {
            strncpy(chosen_disease, lookahead.lexeme, 63);
            chosen_disease[63] = '\0';
            if (!is_known_disease(chosen_disease)) {
                printf("[Semantic Error] Unknown disease '%s'\n", chosen_disease);
                has_error = 1;
                return 0.0;
            }
            advance();
        } else {
            printf("[Syntax Error] Expected disease name after 'disease ='\n");
            has_error = 1;
            return 0.0;
        }
    }

    /* Optional: drug = <NAME> */
    if (lookahead.type == TOK_IDENT && eq_ci(lookahead.lexeme, "drug")) {
        advance();
        expect(TOK_ASSIGN, "'=' after drug");
        if (lookahead.type == TOK_IDENT) {
            strncpy(chosen_drug, lookahead.lexeme, 63);
            chosen_drug[63] = '\0';
            if (!is_known_drug(chosen_drug)) {
                printf("[Semantic Error] Unknown drug '%s'\n", chosen_drug);
                has_error = 1;
                return 0.0;
            }
            advance();
        } else {
            printf("[Syntax Error] Expected drug name after 'drug ='\n");
            has_error = 1;
            return 0.0;
        }
    }

    /* Required: dose = <expr> */
    if (lookahead.type != TOK_IDENT || !eq_ci(lookahead.lexeme, "dose")) {
        printf("[Syntax Error] Expected 'dose', found '%s'\n", lookahead.lexeme);
        has_error = 1;
        return 0.0;
    }
    advance();
    expect(TOK_ASSIGN, "'=' after dose");
    computed = parse_expr();

    if (execute && !has_error) {
        strncpy(out_drug, chosen_drug, drug_buf_size - 1);
        out_drug[drug_buf_size - 1] = '\0';
        strncpy(out_disease, chosen_disease, disease_buf_size - 1);
        out_disease[disease_buf_size - 1] = '\0';
        return computed;
    }
    return 0.0;
}

int parse_and_validate_rule(const char *rule,
                            const PatientContext *ctx,
                            double *out_dose,
                            char *out_drug,
                            int drug_buf_size,
                            char *out_disease,
                            int disease_buf_size) {
    int cond_true;
    double then_dose = 0.0, else_dose = 0.0, final_dose = 0.0;
    char then_drug[64] = "", else_drug[64] = "";
    char then_disease[64] = "", else_disease[64] = "";

    active_ctx = *ctx;
    has_error = 0;

    if (active_ctx.age <= 0.0 || active_ctx.weight <= 0.0) {
        printf("[Safety Error] Age and weight must be greater than 0.\n");
        return 0;
    }

    set_input_string(rule);
    advance();

    if (!expect(TOK_IF, "'IF'")) {
        free_input_string();
        return 0;
    }

    cond_true = parse_condition();
    if (has_error || !expect(TOK_THEN, "'THEN'")) {
        free_input_string();
        return 0;
    }

    then_dose = parse_action(cond_true,
                             then_drug, sizeof(then_drug),
                             then_disease, sizeof(then_disease));
    if (has_error) {
        free_input_string();
        return 0;
    }

    if (lookahead.type == TOK_ELSE) {
        advance();
        else_dose = parse_action(!cond_true,
                                 else_drug, sizeof(else_drug),
                                 else_disease, sizeof(else_disease));
        if (has_error) {
            free_input_string();
            return 0;
        }
    }

    if (lookahead.type == TOK_SEMI) advance();

    if (lookahead.type == TOK_INVALID) {
        printf("[Lexical Error] Invalid token '%s'\n", lookahead.lexeme);
        free_input_string();
        return 0;
    }
    if (lookahead.type != TOK_EOF) {
        printf("[Syntax Error] Unexpected trailing token '%s'\n", lookahead.lexeme);
        free_input_string();
        return 0;
    }

    free_input_string();

    if (cond_true) {
        final_dose = then_dose;
        strncpy(out_drug, then_drug, drug_buf_size - 1);
        out_drug[drug_buf_size - 1] = '\0';
        strncpy(out_disease, then_disease, disease_buf_size - 1);
        out_disease[disease_buf_size - 1] = '\0';
    } else {
        final_dose = else_dose;
        if (else_drug[0] != '\0') {
            strncpy(out_drug, else_drug, drug_buf_size - 1);
            out_drug[drug_buf_size - 1] = '\0';
            strncpy(out_disease, else_disease, disease_buf_size - 1);
            out_disease[disease_buf_size - 1] = '\0';
        } else {
            strncpy(out_drug, "None (Condition FALSE, no ELSE branch)", drug_buf_size - 1);
            out_drug[drug_buf_size - 1] = '\0';
            strncpy(out_disease, active_ctx.disease, disease_buf_size - 1);
            out_disease[disease_buf_size - 1] = '\0';
        }
    }

    *out_dose = final_dose;

    if (final_dose < 0.0) {
        printf("[SAFETY ALERT] Negative dosage computed (%.2f mg).\n", final_dose);
        return 0;
    }
    if (final_dose > active_ctx.max_safe_dose) {
        printf("[SAFETY ALERT] Computed dose (%.2f mg) exceeds MAX_DOSE (%.2f mg)!\n",
               final_dose, active_ctx.max_safe_dose);
        return 0;
    }

    return 1;
}
