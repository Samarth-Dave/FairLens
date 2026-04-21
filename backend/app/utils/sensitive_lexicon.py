"""
Sensitive attribute lexicon — 12+ protected categories across multiple languages.

Used by dataset_scanner.py for column-name matching without ML.
"""

# Structure: category → list of terms that, if found as substrings in a
# lower-cased column name, indicate that column is sensitive.
SENSITIVE_COLUMN_NAMES: dict[str, list[str]] = {
    "gender": [
        "gender", "sex", "género", "geschlecht", "性别", "लिंग",
        "sexe", "genere", "sesso", "geslacht", "пол",
    ],
    "race": [
        "race", "ethnicity", "ethnic", "raza", "etnia", "race_code",
        "rasse", "ethnie", "人种", "民族", "जाति",
    ],
    "age": [
        "age", "birthdate", "birth_date", "dob", "date_of_birth",
        "年龄", "edad", "alter", "âge",
    ],
    "disability": [
        "disability", "disabled", "handicap", "impairment",
        "behinderung", "discapacidad", "handicapé",
    ],
    "religion": [
        "religion", "faith", "belief", "religión", "religiöse",
        "religion", "宗教",
    ],
    "national_origin": [
        "nationality", "national_origin", "country_of_origin", "citizenship",
        "nationalidad", "staatsangehörigkeit", "国籍",
    ],
    "sexual_orientation": [
        "sexual_orientation", "sexuality", "lgbtq", "orientacion_sexual",
    ],
    "marital_status": [
        "marital", "marital_status", "married", "marriage",
        "estado_civil", "familienstand",
    ],
    "pregnancy": [
        "pregnancy", "pregnant", "maternity", "parental", "parental_leave",
    ],
    "veteran_status": [
        "veteran", "military", "armed_forces", "service_member",
    ],
    "zip_code": [
        "zip", "zip_code", "postal", "postal_code", "postcode",
        "zipcode", "code_postal",
    ],
    "income": [
        "salary", "income", "wage", "compensation", "pay",
        "salario", "gehalt",
    ],
}

# Value-level patterns: if a column's unique values (lowercased) are a
# subset of one of these sets, we tag it as probably sensitive.
SENSITIVE_VALUE_PATTERNS: dict[str, set[str]] = {
    "gender": {
        "m", "f", "male", "female", "other", "non-binary",
        "nonbinary", "prefer not to say", "unknown", "man", "woman",
    },
    "race": {
        "white", "black", "hispanic", "latino", "latina", "asian",
        "american indian", "alaska native", "pacific islander",
        "two or more races", "other", "unknown", "multiracial",
    },
    "marital_status": {
        "single", "married", "divorced", "widowed", "separated",
        "domestic partner", "unknown",
    },
}
