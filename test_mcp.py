"""Petit client MCP qui teste le serveur, sans LLM. Commande : python test_mcp.py"""

import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVEUR = StdioServerParameters(
    command=sys.executable, args=[str(Path(__file__).parent / "serveur_mcp.py")]
)


async def main():
    # Le client lance le serveur, puis lui parle avec le protocole MCP
    async with stdio_client(SERVEUR) as (lecture, ecriture):
        async with ClientSession(lecture, ecriture) as session:
            await session.initialize()

            outils = await session.list_tools()
            noms = [outil.name for outil in outils.tools]
            print("Outils disponibles :", noms)

            async def sql(requete):
                resultat = await session.call_tool("recherche_sql", {"requete_sql": requete})
                print("\n" + requete, "\n->", resultat.content[0].text)
                return resultat.content[0].text

            lecture_ok = await sql("SELECT COUNT(*) AS nb FROM etudiants WHERE filiere = 'IoT'")
            blocage_ok = await sql("DELETE FROM etudiants")

    reussi = (
        noms == ["recherche_sql"]
        and lecture_ok == '[{"nb": 6}]'
        and blocage_ok.startswith("Erreur SQL")
    )
    print("\nTest MCP :", "OK" if reussi else "ECHEC")


asyncio.run(main())
