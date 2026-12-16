# Automação de Download de Carga + SFTP

Robô em Python que baixa arquivos de carga de um sistema local de caixas
usando automação de navegador (Playwright) e envia os arquivos novos para
um servidor SFTP, sem nunca enviar o mesmo arquivo duas vezes.

> Versão demonstrativa para portfólio: nomes de caixas, caminhos e dados
> de acesso são exemplos genéricos. Nenhum dado real acompanha este
> repositório.

## Como funciona

1. **Prepara o banco de controle** (SQLite), que registra cada arquivo já
   enviado.
2. **Inicia o sistema local** (opcional, pelo executável configurado no
   `.env`) e abre o navegador com Playwright.
3. **Processa cada caixa**: verifica se há arquivos, fecha popups e
   dispara o download da carga, com tempos de espera configuráveis.
4. **Varre as pastas de download** e seleciona só os arquivos recentes
   (últimos 30 minutos).
5. **Envia via SFTP** apenas os arquivos que ainda não constam no banco
   de controle, registrando cada envio.
6. **Encerra** navegador e sistema local, com logs de toda a execução
   (rotação de 10 MB e retenção de 90 dias).

## Estrutura

- `app.py` — fluxo principal e automação do navegador
- `config.py` — caixas e pastas de download (ajuste para o seu ambiente)
- `pastas.py` — seleção dos arquivos recentes
- `database.py` — controle de arquivos já enviados (SQLite)
- `sftp.py` — conexão e upload SFTP
- `upload.py` — envio com verificação de duplicidade
- `logger.py` — logs com rotação e retenção

## Tecnologias

- Python 3
- Playwright (automação de navegador)
- Paramiko (SFTP)
- SQLite (controle de envios)
- Loguru (logs)

## Como rodar

1. Instale as dependências e o navegador do Playwright:

   ```bash
   pip install -r requirements.txt
   playwright install
   ```

2. Copie o arquivo de exemplo e preencha com seus dados:

   ```bash
   cp .env.example .env
   ```

3. Ajuste as caixas e pastas no `config.py` e execute:

   ```bash
   python app.py
   ```

## Segurança

- Credenciais e endereços ficam só no arquivo `.env`, nunca no código
- O `.gitignore` bloqueia `.env`, logs e o banco de controle
