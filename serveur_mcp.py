"""Serveur MCP : donne l'outil SQL a d'autres applications (Claude, VS Code...).

MCP est un protocole standard : une application compatible peut decouvrir
l'outil et l'appeler, sans connaitre notre code.

L'application lance elle-meme ce fichier : python serveur_mcp.py
Pour l'essayer : python test_mcp.py
"""

from mcp.server.fastmcp import FastMCP

from src.tools import recherche_sql

serveur = FastMCP("UniGuide")


# Meme description et memes garde-fous (lecture seule) que l'outil de l'agent
@serveur.tool(name="recherche_sql", description=recherche_sql.description)
def recherche_sql_mcp(requete_sql: str) -> str:
    return recherche_sql.invoke({"requete_sql": requete_sql})


if __name__ == "__main__":
    serveur.run()  # communication par stdin / stdout
