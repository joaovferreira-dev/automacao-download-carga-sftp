import os
import subprocess

# Cores simples para o console
VERDE = "\033[92m"
VERMELHO = "\033[91m"
RESET = "\033[0m"
import time

from playwright.sync_api import sync_playwright

from config import CAIXAS
from pastas import listar_arquivos_recentes
from upload import enviar_arquivos
from database import criar_banco
from logger import logger


# ============================================================
# CONFIGURAÇÃO DE TEMPOS
# ============================================================

TEMPO_INICIAR_SISTEMA = 30

TEMPO_ABRIR_PAGINA = 10

TEMPO_ANTES_DE_CADA_CAIXA = 15

TEMPO_APOS_CLICAR_CAIXA = 15

TEMPO_APOS_RESULTADO = 15

TEMPO_DOWNLOAD = 20

TEMPO_APOS_DOWNLOAD = 10

TEMPO_ANTES_DE_PROCURAR_ARQUIVOS = 10

TEMPO_ANTES_UPLOAD = 10

TEMPO_APOS_UPLOAD = 10


# ============================================================
# FUNÇÃO DE PAUSA
# ============================================================

def aguardar(segundos, mensagem=None):

    if mensagem:
        print(f"{mensagem} ({segundos}s)")

    time.sleep(segundos)


# ============================================================
# VERIFICAR CAIXA
# ============================================================

def verificar_caixa(page, caixa):

    print("\n" + "=" * 60)
    print(f"VERIFICANDO CAIXA: {caixa}")
    print("=" * 60)

    aguardar(
        TEMPO_ANTES_DE_CADA_CAIXA,
        "Aguardando antes de acessar a caixa..."
    )

    try:

        print(f"Clicando na caixa {caixa}...")

        # O sistema local pode manter a navegação aberta.
        # Não esperamos a navegação terminar no clique.
        page.locator(
            f'a[href*="op=test&mailbox={caixa}"]'
        ).click(
            no_wait_after=True
        )

        print(
            f"Clique realizado em {caixa}."
        )

        aguardar(
            TEMPO_APOS_CLICAR_CAIXA,
            "Aguardando resposta do sistema..."
        )

        print("Aguardando mensagem de resultado...")

        page.locator(
            ".alert-success"
        ).wait_for(
            state="visible",
            timeout=15000
        )

        aguardar(
            2,
            "Resultado encontrado. Aguardando..."
        )

        texto = page.locator(
            ".alert-success"
        ).inner_text()

        print("\nResultado:")
        print(texto)

        logger.info(
            f"Resultado da caixa {caixa}: {texto}"
        )

        aguardar(
            TEMPO_APOS_RESULTADO,
            "Aguardando antes de continuar..."
        )

        return texto

    except Exception as erro:

        logger.error(
            f"Erro ao verificar a caixa {caixa}: {erro}"
        )

        print(
            f"ERRO ao verificar {caixa}: {erro}"
        )

        return ""


# ============================================================
# FECHAR POPUP
# ============================================================

def fechar_popup(page):

    try:

        popup = page.locator("button.close")

        if popup.is_visible(timeout=2000):

            print("Fechando popup...")

            popup.click()

            aguardar(
                2,
                "Aguardando fechamento do popup..."
            )

            return True

    except Exception:

        pass

    print("Popup não encontrado.")

    return False


# ============================================================
# BAIXAR ARQUIVOS
# ============================================================

def baixar_arquivos(page, caixa):

    print("\n" + "-" * 60)
    print(f"INICIANDO DOWNLOAD: {caixa}")
    print("-" * 60)

    fechar_popup(page)

    aguardar(
        3,
        "Aguardando antes de iniciar o download..."
    )

    try:

        print(
            f"Clicando para receber arquivos da caixa {caixa}..."
        )

        page.locator(
            f'a[href*="op=sendreceive&mailbox={caixa}"]'
        ).click(force=True)

        print(
            f"Download iniciado para {caixa}."
        )

        aguardar(
            TEMPO_DOWNLOAD,
            "Aguardando processamento/download..."
        )

        aguardar(
            TEMPO_APOS_DOWNLOAD,
            "Dando tempo adicional para o arquivo terminar..."
        )

        print(
            f"Download finalizado para {caixa}."
        )

        return True

    except Exception as erro:

        logger.error(
            f"Erro no download da caixa {caixa}: {erro}"
        )

        print(
            f"ERRO no download de {caixa}: {erro}"
        )

        return False


# ============================================================
# PROCESSAMENTO PRINCIPAL
# ============================================================

def main():

    sistema_process = None
    browser = None

    try:


        print("\n")
        print("=" * 70)
        print("ROBÔ DE DOWNLOAD DE CARGA + SFTP")
        print("=" * 70)

        # --------------------------------------------------------
        # BANCO
        # --------------------------------------------------------

        print("\n[1/7] Preparando banco de dados...")

        criar_banco()

        aguardar(
            2,
            "Banco preparado. Aguardando..."
        )

        # --------------------------------------------------------
        # INICIAR SISTEMA LOCAL
        # --------------------------------------------------------

        print("\n[2/7] Iniciando sistema local...")

        logger.info("Iniciando sistema local...")

        sistema_exe = os.getenv("SISTEMA_EXE")
        if sistema_exe:
            sistema_process = subprocess.Popen(sistema_exe)

        print(
            f"Sistema local iniciado. Aguardando {TEMPO_INICIAR_SISTEMA} segundos..."
        )

        aguardar(
            TEMPO_INICIAR_SISTEMA
        )

        print("Tempo de espera do sistema local concluído.")

        # --------------------------------------------------------
        # PLAYWRIGHT
        # --------------------------------------------------------

        with sync_playwright() as p:

            print("\n[3/7] Abrindo Microsoft Edge...")

            browser = p.chromium.launch(
                channel="msedge",
                headless=False
            )

            aguardar(
                3,
                "Navegador iniciado. Aguardando..."
            )

            page = browser.new_page()

            # ----------------------------------------------------
            # ABRIR MAILBOX
            # ----------------------------------------------------

            print("\n[4/7] Abrindo Mailbox...")

            page.goto(
                os.getenv("SISTEMA_URL", "http://localhost:9010")
            )

            aguardar(
                TEMPO_ABRIR_PAGINA,
                "Aguardando carregamento da página..."
            )

            print(
                "Mailbox carregado."
            )

            # ----------------------------------------------------
            # PROCESSAR CAIXAS
            # ----------------------------------------------------

            print("\n")
            print("=" * 70)
            print("INICIANDO PROCESSAMENTO DAS CAIXAS")
            print("=" * 70)

            for numero, caixa in enumerate(CAIXAS, start=1):

                print("\n")
                print("#" * 70)

                print(
                    f"CAIXA {numero} DE {len(CAIXAS)}: {caixa}"
                )

                print("#" * 70)

                logger.info(
                    f"Processando caixa {caixa}"
                )

                # -----------------------------------------------
                # VERIFICAR
                # -----------------------------------------------

                texto = verificar_caixa(
                    page,
                    caixa
                )

                # -----------------------------------------------
                # VERIFICAR SE EXISTEM ARQUIVOS
                # -----------------------------------------------

                if "Total de arquivos para receber" in texto:

                    logger.success(
                        f"Arquivos encontrados em {caixa}"
                    )

                    print(
                        f"\nArquivos encontrados em {caixa}."
                    )

                    aguardar(
                        3,
                        "Aguardando antes de iniciar download..."
                    )

                    # -------------------------------------------
                    # DOWNLOAD
                    # -------------------------------------------

                    sucesso = baixar_arquivos(
                        page,
                        caixa
                    )

                    if sucesso:

                        print(
                            f"Download da caixa {caixa} concluído."
                        )

                    else:

                        print(
                            f"Falha no download da caixa {caixa}."
                        )

                else:

                    logger.warning(
                        f"Nenhum arquivo encontrado em {caixa}"
                    )

                    print(
                        f"\nNenhum arquivo encontrado em {caixa}."
                    )

                    fechar_popup(page)

                # -----------------------------------------------
                # PAUSA ANTES DA PRÓXIMA CAIXA
                # -----------------------------------------------

                print(
                    f"\nFinalizando processamento de {caixa}."
                )

                aguardar(
                    5,
                    "Aguardando antes de passar para a próxima caixa..."
                )

            # ----------------------------------------------------
            # TODAS AS CAIXAS CONCLUÍDAS
            # ----------------------------------------------------

            print("\n")
            print("=" * 70)
            print("TODAS AS CAIXAS FORAM PROCESSADAS")
            print("=" * 70)

            aguardar(
                TEMPO_ANTES_DE_PROCURAR_ARQUIVOS,
                "Aguardando antes de procurar os arquivos..."
            )

            # ----------------------------------------------------
            # LOCALIZAR ARQUIVOS
            # ----------------------------------------------------

            print("\n[5/7] Localizando arquivos recentes...")

            arquivos = listar_arquivos_recentes(
                minutos=30
            )

            print(
                f"\nArquivos encontrados: {len(arquivos)}"
            )

            logger.info(
                f"Total de arquivos recentes: {len(arquivos)}"
            )

            # ----------------------------------------------------
            # MOSTRAR ARQUIVOS
            # ----------------------------------------------------

            if arquivos:

                print("\nArquivos encontrados:")

                print("-" * 70)

                for item in arquivos:

                    print(
                        f"Caixa: {item['caixa']}"
                    )

                    print(
                        f"Arquivo: {item['arquivo']}"
                    )

                    print("-" * 70)

            else:

                print(
                    "\nNenhum arquivo recente encontrado."
                )

            # ----------------------------------------------------
            # SFTP
            # ----------------------------------------------------

            if arquivos:

                aguardar(
                    TEMPO_ANTES_UPLOAD,
                    "Aguardando antes de iniciar o SFTP..."
                )

                print("\n[6/7] Iniciando upload SFTP...")

                enviar_arquivos(
                    arquivos
                )

                aguardar(
                    TEMPO_APOS_UPLOAD,
                    "Aguardando finalização do SFTP..."
                )

                print(
                    "\nUpload SFTP concluído."
                )

            else:

                print(
                    "\nNenhum arquivo novo para enviar."
                )

            # ----------------------------------------------------

    except Exception as erro:

        logger.exception(
            f"ERRO FATAL DURANTE A EXECUÇÃO: {erro}"
        )

        print(
            f"ERRO FATAL DURANTE A EXECUÇÃO: {erro}"
        )

        raise

    finally:

        # ----------------------------------------------------
        # FECHAR EDGE
        # ----------------------------------------------------

        if browser:

            try:

                browser.close()

                logger.info(
                    "Microsoft Edge fechado."
                )

                print(
                    "Microsoft Edge fechado."
                )

            except Exception as erro:

                logger.warning(
                    f"Não foi possível fechar o Microsoft Edge: {erro}"
                )

                print(
                    f"Não foi possível fechar o Microsoft Edge: {erro}"
                )

        # ----------------------------------------------------
        # FECHAR SISTEMA LOCAL E PROCESSOS FILHOS
        # ----------------------------------------------------

        if sistema_process:

            try:

                logger.info(
                    "Encerrando sistema local e processos relacionados..."
                )

                subprocess.run(
                    [
                        "taskkill",
                        "/PID",
                        str(sistema_process.pid),
                        "/T",
                        "/F"
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False
                )

                logger.info(
                    "Sistema local e processos relacionados encerrados."
                )

                print(
                    "Sistema local e processos relacionados encerrados."
                )

            except Exception as erro:

                logger.warning(
                    f"Não foi possível encerrar o sistema local: {erro}"
                )

                print(
                    f"Não foi possível encerrar o sistema local: {erro}"
                )

        logger.info(
            "Limpeza final da execução concluída."
        )

        print(
            "Limpeza final da execução concluída."
        )

        print("\n")
        print("=" * 70)
        print("ROBÔ FINALIZADO")
        print("=" * 70)
        print()


# ============================================================
# EXECUÇÃO
# ============================================================

if __name__ == "__main__":

    main()
