
import os

from logger import logger

from database import (
    arquivo_ja_enviado,
    registrar_arquivo
)

from sftp import (
    conectar_sftp,
    enviar_arquivo
)


def enviar_arquivos(arquivos):

    logger.info(
        f"Iniciando envio de {len(arquivos)} arquivos"
    )

    transport, sftp = conectar_sftp()

    try:

        for item in arquivos:

            caminho = item["arquivo"]

            nome = os.path.basename(
                caminho
            )

            logger.info(
                f"Analisando arquivo: {nome}"
            )

            if arquivo_ja_enviado(caminho):

                logger.warning(
                    f"Arquivo já enviado: {caminho}"
                )

                continue

            try:

                enviar_arquivo(
                    sftp,
                    caminho,
                    "/upload"
                )

                registrar_arquivo(
                    caminho
                )

                logger.success(
                    f"Arquivo enviado com sucesso: {nome}"
                )

            except Exception as e:

                logger.error(
                    f"Erro ao enviar {nome}: {e}"
                )

        logger.success(
            "Processamento de upload finalizado"
        )

    finally:

        try:
            sftp.close()
        except:
            pass

        try:
            transport.close()
        except:
            pass
