import json

from dotenv import load_dotenv

from src.tasks import tarefas

from src.techniques import (
    zero_shot,
    few_shot,
    chain_of_thought,
    role_prompting
)

from src.llm_client import LLMClient

from src.evaluator import (
    medir_acuracia,
    testar_temperatura
)

from src.report import (
    gerar_tabela,
    grafico_acuracia,
    grafico_custo,
    grafico_temperatura,
    recomendar
)


# ==========================================
# Carrega variáveis de ambiente
# ==========================================

load_dotenv()


def main():

    print("=" * 70)
    print("PROMPT TOOLKIT - FIAP")
    print("=" * 70)

    # ==========================================
    # Cliente LLM
    # ==========================================

    client = LLMClient()

    # ==========================================
    # Carrega inputs
    # ==========================================

    with open(
        "data/inputs.json",
        "r",
        encoding="utf-8"
    ) as arquivo:

        inputs = json.load(arquivo)

    resultados = []

    # ==========================================
    # Percorre tarefas
    # ==========================================

    for tarefa in tarefas:

        nome_tarefa = tarefa["nome"]

        print("\n" + "=" * 70)
        print(
            f"TAREFA: "
            f"{nome_tarefa.upper()}"
        )
        print("=" * 70)

        dados_tarefa = inputs[nome_tarefa]

        # ==========================================
        # Percorre inputs
        # ==========================================

        for item in dados_tarefa:

            input_texto = item["input"]

            esperado = item["esperado"]

            print("\nINPUT:")
            print(input_texto)

            print("-" * 70)

            # ==========================================
            # Técnicas
            # ==========================================

            tecnicas = {

                "zero_shot":
                    zero_shot(
                        tarefa,
                        input_texto
                    ),

                "few_shot":
                    few_shot(
                        tarefa,
                        input_texto,
                        tarefa["exemplos_fewshot"]
                    ),

                "chain_of_thought":
                    chain_of_thought(
                        tarefa,
                        input_texto,
                        tarefa["passos_cot"]
                    )
            }

            # ==========================================
            # Role Prompting
            # ==========================================

            system_role, prompt_role = role_prompting(
                tarefa,
                input_texto,
                tarefa["persona"]
            )

            tecnicas["role_prompting"] = (
                system_role,
                prompt_role
            )

            # ==========================================
            # Executa técnicas
            # ==========================================

            for nome_tecnica, prompt in tecnicas.items():

                try:

                    titulo = (
                        nome_tecnica
                        .replace("_", " ")
                        .title()
                    )

                    print(f"\n[{titulo}]")

                    # ==========================================
                    # Role Prompting
                    # ==========================================

                    if nome_tecnica == "role_prompting":

                        system = prompt[0]

                        user_prompt = prompt[1]

                    else:

                        system = ""

                        user_prompt = prompt

                    # ==========================================
                    # Chamada LLM
                    # ==========================================

                    resultado = client.chat(
                        prompt=user_prompt,
                        system=system,
                        temp=0.5
                    )

                    # ==========================================
                    # Limpa markdown JSON
                    # ==========================================

                    resposta = (
                        resultado["resposta"]
                        .replace("```json", "")
                        .replace("```", "")
                        .strip()
                    )

                    # ==========================================
                    # Métricas
                    # ==========================================

                    acuracia = medir_acuracia(
                        resposta,
                        esperado
                    )

                    tokens_totais = (
                        resultado["tokens_prompt"] +
                        resultado["tokens_resposta"]
                    )

                    # ==========================================
                    # Exibe resultado
                    # ==========================================

                    print(f"Resposta: {resposta}")

                    print(
                        f"Tokens: {tokens_totais} "
                        f"(Prompt: "
                        f"{resultado['tokens_prompt']} | "
                        f"Resposta: "
                        f"{resultado['tokens_resposta']})"
                    )

                    print(
                        f"Tempo: "
                        f"{resultado['tempo_ms']:.2f} ms"
                    )

                    print(
                        f"Acurácia: {acuracia}"
                    )

                    # ==========================================
                    # Salva resultado
                    # ==========================================

                    resultados.append({

                        "tarefa":
                            nome_tarefa,

                        "tecnica":
                            nome_tecnica,

                        "input":
                            input_texto,

                        "esperado":
                            esperado,

                        "resposta":
                            resposta,

                        "acuracia":
                            acuracia,

                        "tokens_prompt":
                            resultado["tokens_prompt"],

                        "tokens_resposta":
                            resultado["tokens_resposta"],

                        "tokens_totais":
                            tokens_totais,

                        "tempo_ms":
                            resultado["tempo_ms"]
                    })

                except Exception as erro:

                    print(
                        f"Erro na técnica "
                        f"{nome_tecnica}:"
                    )

                    print(erro)

    # ==========================================
    # Relatórios
    # ==========================================

    print("\n" + "=" * 70)
    print("GERANDO RELATÓRIOS")
    print("=" * 70)

    df = gerar_tabela(resultados)

    grafico_acuracia(df)

    grafico_custo(df)

    # ==========================================
    # Recomendação
    # ==========================================

    recomendacao = recomendar(df)

    # ==========================================
    # Teste de temperatura
    # ==========================================

    print("\n" + "=" * 70)
    print("TESTE DE TEMPERATURA")
    print("=" * 70)

    exemplo_prompt = (
        "Classifique o sentimento: "
        "Produto excelente!"
    )

    resultados_temp = testar_temperatura(
        client,
        exemplo_prompt
    )

    grafico_temperatura(resultados_temp)

    # ==========================================
    # Finalização
    # ==========================================

    print("\n" + "=" * 70)
    print("PROCESSO FINALIZADO")
    print("=" * 70)

    print(recomendacao)


if __name__ == "__main__":
    main()