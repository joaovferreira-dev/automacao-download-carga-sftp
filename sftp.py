import os
import paramiko
from dotenv import load_dotenv

load_dotenv()


def conectar_sftp():

    host = os.getenv("SFTP_HOST")
    port = int(os.getenv("SFTP_PORT"))
    user = os.getenv("SFTP_USER")
    password = os.getenv("SFTP_PASSWORD")

    transport = paramiko.Transport(
        (host, port)
    )

    transport.connect(
        username=user,
        password=password
    )

    sftp = paramiko.SFTPClient.from_transport(
        transport
    )

    return transport, sftp 

def enviar_arquivo(
    sftp,
    caminho_arquivo,
    pasta_remota="/"
):

    nome = os.path.basename(
        caminho_arquivo
    )

    destino = f"{pasta_remota}/{nome}"

    print(
        f"Enviando: {nome}"
    )

    sftp.put(
        caminho_arquivo,
        destino
    )

    print(
        f"Upload concluído: {nome}"
    )