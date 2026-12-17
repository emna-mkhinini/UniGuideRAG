import pymupdf
import re
from pathlib import Path

keywords = [
    "wifi",
    "wi-fi",
    "wi fi",
    "mot de passe",
    "password",
    "sans fil"
]

for file in sorted(Path("data").glob("*.pdf")):

    print("\nDocument :", file.name)

    matches = []

    with pymupdf.open(file) as pdf:

        for i, page in enumerate(pdf):

            text = page.get_text().lower()
            text = re.sub(r"\s+", " ", text)

            for keyword in keywords:

                if keyword in text:
                    matches.append((i + 1, keyword))

    if not matches:
        print("Aucun mot-cle trouve.")
    else:
        for page, keyword in matches:
            print("Page :", page, "| Mot-cle :", keyword)

print("\n===== VERIFICATION TERMINEE =====")