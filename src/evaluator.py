def medir_acuracia(resposta, esperado):
    """
    Mede acurácia de acordo com o tipo
    de tarefa.
    """

    resposta = str(resposta).lower().strip()

    # Remove markdown JSON
    resposta = (
        resposta
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )

    # ==========================================
    # CLASSIFICAÇÃO E RESUMO
    # ==========================================

    if isinstance(esperado, str):

        esperado = esperado.lower().strip()

        palavras = esperado.split()

        acertos = 0

        for palavra in palavras:

            if palavra in resposta:

                acertos += 1

        return round(
            acertos / len(palavras),
            2
        )

    # ==========================================
    # EXTRAÇÃO JSON
    # ==========================================

    elif isinstance(esperado, dict):

        acertos = 0

        total = len(esperado)

        for chave, valor in esperado.items():

            valor = str(valor).lower()

            if valor in resposta:

                acertos += 1

        return round(
            acertos / total,
            2
        )

    return 0


def testar_temperatura(client, prompt):
    """
    Executa testes de temperatura
    para medir consistência.
    """

    temperaturas = [0.1, 0.5, 1.0]

    resultados = []

    for temp in temperaturas:

        respostas = []

        for _ in range(3):

            resultado = client.chat(
                prompt=prompt,
                system="",
                temp=temp
            )

            resposta = (
                resultado["resposta"]
                .replace("```json", "")
                .replace("```", "")
                .strip()
            )

            respostas.append(resposta)

        respostas_unicas = len(set(respostas))

        consistencia = round(
            (1 / respostas_unicas) * 100,
            2
        )

        resultados.append({

            "temperatura": temp,

            "consistencia": consistencia
        })

    return resultados