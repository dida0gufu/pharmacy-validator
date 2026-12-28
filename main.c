#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tokens.h"

static int read_double_input(const char *prompt, double *out_val) {
    char buf[128];
    char *endptr = NULL;
    double val;

    while (1) {
        printf("%s", prompt);
        if (!fgets(buf, sizeof(buf), stdin)) return 0;
        buf[strcspn(buf, "\r\n")] = '\0';

        if (strcmp(buf, "exit") == 0 || strcmp(buf, "EXIT") == 0) return 0;
        if (strlen(buf) == 0) continue;

        val = strtod(buf, &endptr);
        if (endptr == buf || *endptr != '\0') {
            printf("Invalid number. Try again (or type 'exit').\n");
            continue;
        }
        *out_val = val;
        return 1;
    }
}

static int read_text_input(const char *prompt, char *out_buf, int buf_size) {
    while (1) {
        printf("%s", prompt);
        if (!fgets(out_buf, buf_size, stdin)) return 0;
        out_buf[strcspn(out_buf, "\r\n")] = '\0';

        if (strcmp(out_buf, "exit") == 0 || strcmp(out_buf, "EXIT") == 0) return 0;
        if (strlen(out_buf) == 0) continue;
        return 1;
    }
}

int main(void) {
    char rule[256];
    char drug[64];
    char disease[64];
    PatientContext ctx;
    double dose = 0.0;

    printf("================================================================\n");
    printf("  Group 4: Pharmacy Dosage & Prescription Rule Validator        \n");
    printf("================================================================\n");
    printf("Symptoms (8): fever, pain, infection, cough, allergies,\n");
    printf("              nausea, diarrhea, acid_reflux\n");
    printf("Diseases (9): influenza, migraine, bacterial_infection,\n");
    printf("              bronchitis, allergic_rhinitis, gastritis,\n");
    printf("              acute_enteritis, gerd, common_cold\n");
    printf("Drugs   (11): Paracetamol, Ibuprofen, Amoxicillin, Azithromycin,\n");
    printf("              Cetirizine, Loratadine, Ondansetron, Loperamide,\n");
    printf("              Oral_Rehydration_Salts, Omeprazole, Dextromethorphan\n");
    printf("Type 'exit' at any prompt to quit.\n\n");

    while (1) {
        if (!read_double_input("Enter patient age (years)         > ", &ctx.age)) break;
        if (!read_double_input("Enter patient weight (kg)         > ", &ctx.weight)) break;
        if (!read_text_input(  "Enter symptom                     > ", ctx.symptom, sizeof(ctx.symptom))) break;

        if (!is_known_symptom(ctx.symptom)) {
            printf("[Warning] '%s' is outside the 8 predefined symptoms.\n", ctx.symptom);
        }

        strcpy(ctx.disease, suggest_disease(&ctx));
        printf("Suggested disease from symptom    : %s\n", ctx.disease);
        printf("Suggested drug (age & symptom)    : %s\n", suggest_default_drug(&ctx));

        if (!read_double_input("Enter MAX_DOSE limit (mg)         > ", &ctx.max_safe_dose)) break;

        printf("\nExample: IF symptom == cough AND age >= 12 THEN disease = bronchitis drug = Dextromethorphan dose = weight * 2 ELSE dose = MAX_DOSE\n");

        while (1) {
            printf("Rule (or 'next' for new patient / 'exit') > ");
            if (!fgets(rule, sizeof(rule), stdin)) return 0;
            rule[strcspn(rule, "\r\n")] = '\0';

            if (strcmp(rule, "exit") == 0 || strcmp(rule, "EXIT") == 0) return 0;
            if (strcmp(rule, "next") == 0 || strcmp(rule, "NEXT") == 0) {
                printf("\n");
                break;
            }
            if (strlen(rule) == 0) continue;

            if (parse_and_validate_rule(rule, &ctx, &dose, drug, sizeof(drug), disease, sizeof(disease))) {
                printf("[VALID & SAFE] Disease: %s | Drug: %s | Dose: %.2f mg\n\n", disease, drug, dose);
            } else {
                printf("[REJECTED] Rule failed syntax, semantic, or safety validation.\n\n");
            }
        }
    }

    printf("Exiting validator. Goodbye!\n");
    return 0;
}
