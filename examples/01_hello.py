from time import perf_counter

from heritage_agents.config import make_client


def main():
    client, model = make_client()
    debut = perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Tu es un assistant concis."},
            {"role": "user", "content": "Pourquoi préserver les archives ?"},
        ],
    )
    duree = perf_counter() - debut

    if not response.choices:
        raise ValueError("La réponse ne contient aucun choix.")

    texte = response.choices[0].message.content
    print(f"Réponse : {texte if texte is not None else '(aucun texte)'}")

    if response.usage is None:
        print("Usage : non communiqué par le serveur")
    else:
        print(f"Tokens du prompt : {response.usage.prompt_tokens}")
        print(f"Tokens générés : {response.usage.completion_tokens}")
        print(f"Total : {response.usage.total_tokens}")

    print(f"Durée de l'appel : {duree:.2f} s")


if __name__ == "__main__":
    main()
