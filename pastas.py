import os
from datetime import datetime
from config import PASTAS


def listar_arquivos_recentes(minutos=30):

    agora = datetime.now().timestamp()

    arquivos_encontrados = []

    for caixa, pasta in PASTAS.items():

        print(f"\n[{caixa}]")

        if not os.path.exists(pasta):

            print(f"Pasta não encontrada: {pasta}")
            continue

        for arquivo in os.listdir(pasta):

            caminho = os.path.join(
                pasta,
                arquivo
            )

            if not os.path.isfile(caminho):
                continue

            idade = agora - os.path.getmtime(caminho)

            if idade <= minutos * 60:

                print(
                    f"Arquivo recente: {arquivo}"
                )

                arquivos_encontrados.append(
                    {
                        "caixa": caixa,
                        "arquivo": caminho
                    }
                )

    return arquivos_encontrados