import json
import sqlite3
from pathlib import Path
from time import perf_counter

from heritage_agents.config import make_client

DB = Path(__file__).parent / "data" / "demo.db"

tools = [
    {
        "type": "function",
        "function": {
            "name": "chercher",
            "description": "Cherche des actes dans la base de données. C'est du FTS5 : "
            "les mots composés ou à tirets vont entre guillemets doubles ; "
            "on peut cibler une colonne de l'index avec place:, parties: ou text:, et seulement celles-là ; "
            "paroisse, type d'acte et années passent par leurs paramètres, pas par query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "La requête de recherche dans la base de données; mots-clés FTS5 sur text, parties et place",
                    },
                    "parish": {"type": "string"},
                    "kind": {"type": "string"},
                    "year_min": {"type": "integer"},
                    "year_max": {"type": "integer"},
                    "limit": {"type": "integer"},
                },
                "required": ["query"],
            },
        },
    }
]


def chercher(query, parish=None, kind=None, year_min=None, year_max=None, limit=5):
    sql = """SELECT deeds.id, deeds.year, deeds.kind, deeds.parish, deeds.place, deeds.parties, deeds.text
             FROM deeds_fts JOIN deeds ON deeds.id = deeds_fts.rowid
             WHERE deeds_fts MATCH ?"""
    params = [query]
    if parish:
        sql += " AND deeds.parish = ?"
        params.append(parish)
    if kind:
        sql += " AND deeds.kind = ?"
        params.append(kind)
    if year_min:
        sql += " AND deeds.year >= ?"
        params.append(year_min)
    if year_max:
        sql += " AND deeds.year <= ?"
        params.append(year_max)
    sql += " LIMIT ?"
    params.append(limit or 5)

    print("sql:", sql)
    with sqlite3.connect(DB) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def call_model_with_tools(client, model, messages, tools):
    debut = perf_counter()

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
    )

    if not response.choices:
        raise ValueError("La réponse ne contient aucun choix.")
    messages.append(response.choices[0].message)

    texte = response.choices[0].message.content
    print(f"Réponse : {texte if texte is not None else '(aucun texte)'}")
    MAX_TURNS = 5
    for tour in range(MAX_TURNS):
        if len(response.choices[0].message.tool_calls or []) == 0:
            break
        for tool_call in response.choices[0].message.tool_calls or []:
            if tool_call.function.name == "chercher":
                # 3. Execute the function logic for chercher
                try:
                    args = json.loads(tool_call.function.arguments)
                    print(f"ARGS : {args}")
                    try:
                        result = chercher(**args)
                        content = {"chercher": result}
                    except (sqlite3.Error, TypeError) as e:
                        result = str(e)
                        content = {"error in chercher": result}
                except json.JSONDecodeError as e:
                    print(f"Erreur lors du parsing des arguments : {e}")
                    result = str(e)
                    content = {"error in args parsing": result}

                # 4. Provide function call results to the model
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(content),
                    }
                )
            else:
                print(f"Unknown tool: {tool_call.function.name}")
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": f"Unknown tool: {tool_call.function.name}",
                    }
                )
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        messages.append(response.choices[0].message)
    else:
        print(f"Nombre maximal de tours atteint ({MAX_TURNS})")
        for tool_call in response.choices[0].message.tool_calls or []:
            messages.append({"role": "tool", "tool_call_id": tool_call.id,
                     "content": json.dumps({"error": "budget d'appels épuisé"})})
        messages.append({"role": "user", "content": "Nombre maximal d'appels atteint : réponds maintenant avec les informations déjà obtenues"})
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="none",
        )
        

    duree = perf_counter() - debut

    # 5. The model should be able to give a response!
    print(response.choices[0].message.content)

    if response.usage is None:
        print("Usage : non communiqué par le serveur")
    else:
        print(f"Tokens du prompt : {response.usage.prompt_tokens}")
        print(f"Tokens générés : {response.usage.completion_tokens}")
        print(f"Total : {response.usage.total_tokens}")

    print(f"Durée de l'appel : {duree:.2f} s")


def main():
    client, model = make_client()
    messages = [
        {"role": "system", "content": "Tu es un assistant concis."},
        {
            "role": "user",
            "content": " Donne moi un acte contenant le nom Valec.",
        },
    ]
    call_model_with_tools(client, model, messages, tools)

    messages = [
        {"role": "system", "content": "Tu es un assistant concis."},
        {
            "role": "user",
            "content": "Que sait-on de la famille Dorval, et dans quelles paroisses ?",
        },
    ]
    call_model_with_tools(client, model, messages, tools)
    messages = [
        {"role": "system", "content": "Tu es un assistant concis."},
        {
            "role": "user",
            "content": "Donne moi un acte contenant le lieu Fontaine-aux-Brumes",
        },
    ]
    call_model_with_tools(client, model, messages, tools)


if __name__ == "__main__":
    main()
