import random
import copy
import time
import sys
import csv
import os
from datetime import datetime

# --- Configuração: atraso/tempo total de "pensar" do computador (em segundos) ---
DELAY_COMPUTADOR = 0.8  # 0.6 ~ 1.0 dá uma sensação boa sem ficar lento
ANIM_FRAME = 0.2        # duração de cada frame da animação

# --- Arquivo CSV (apenas vitórias) ---
VITORIAS_CSV = "connect4_vitorias.csv"
CSV_HEADERS = ["datahora", "modo", "nivel", "vencedor", "movimentos", "duracao"]

# --- Cores ANSI (via colorama) com fallback seguro ---
try:
    from colorama import init as colorama_init, Fore, Style
    colorama_init(autoreset=True)
    COLORAMA_OK = True
except Exception:
    COLORAMA_OK = False
    class _No:
        def __getattr__(self, name): return ''
    Fore = Style = _No()

LINHAS = 6
COLUNAS = 7
VAZIO = " "  # armazenado no tabuleiro

# Símbolos visuais (um caractere de largura) + cores ANSI
# Usamos "●" para largura fixa; cores só são aplicadas no print.
PECA_X = f"{Fore.LIGHTYELLOW_EX}●{Style.RESET_ALL}" if COLORAMA_OK else "X"  # laranja/amarelo
PECA_O = f"{Fore.MAGENTA}●{Style.RESET_ALL}" if COLORAMA_OK else "O"         # roxo
VAZIO_RENDER = "·"  # o que aparece nas casas vazias (pode trocar para " ")

# Mapeia o conteúdo lógico do tabuleiro ("X","O"," ") para o símbolo impresso
def render(c):
    if c == "X": return PECA_X
    if c == "O": return PECA_O
    return VAZIO_RENDER

# Largura visual fixa por célula (em colunas do terminal)
CELL_W = 3

def cell(s):
    """
    Retorna a célula com padding fixo. Como o símbolo visível é 1 coluna
    (● ou X/O), garantimos " espaço + símbolo + espaço " (3 colunas).
    ANSI (cores) não consome colunas, então o alinhamento se mantém.
    """
    return " " + str(s) + " "

def criar_tabuleiro():
    return [[VAZIO for _ in range(COLUNAS)] for _ in range(LINHAS)]

def mostrar_tabuleiro(tabuleiro):
    print()
    # borda superior
    print("  +" + "+".join(["-" * CELL_W for _ in range(COLUNAS)]) + "+")
    for linha in tabuleiro:
        print("  |" + "|".join(cell(render(x)) for x in linha) + "|")
        print("  +" + "+".join(["-" * CELL_W for _ in range(COLUNAS)]) + "+")
    # índices das colunas
    print("   " + " ".join(f"{i:^{CELL_W}}" for i in range(COLUNAS)))
    print()

def coluna_valida(tabuleiro, coluna):
    return 0 <= coluna < COLUNAS and tabuleiro[0][coluna] == VAZIO

def jogar(tabuleiro, coluna, simbolo):
    """Tenta colocar simbolo na coluna. Retorna True se conseguiu."""
    if not coluna_valida(tabuleiro, coluna):
        return False
    for linha in range(LINHAS - 1, -1, -1):
        if tabuleiro[linha][coluna] == VAZIO:
            tabuleiro[linha][coluna] = simbolo
            return True
    return False

def jogar_com_linha(tabuleiro, coluna, simbolo):
    """
    Igual ao 'jogar', mas retorna (sucesso: bool, linha: int|None).
    """
    if not coluna_valida(tabuleiro, coluna):
        return False, None
    for linha in range(LINHAS - 1, -1, -1):
        if tabuleiro[linha][coluna] == VAZIO:
            tabuleiro[linha][coluna] = simbolo
            return True, linha
    return False, None

def verificar_vitoria(tabuleiro, simbolo):
    # horizontal
    for r in range(LINHAS):
        for c in range(COLUNAS - 3):
            if all(tabuleiro[r][c + i] == simbolo for i in range(4)):
                return True
    # vertical
    for c in range(COLUNAS):
        for r in range(LINHAS - 3):
            if all(tabuleiro[r + i][c] == simbolo for i in range(4)):
                return True
    # diagonal direita-baixo (↘)
    for r in range(LINHAS - 3):
        for c in range(COLUNAS - 3):
            if all(tabuleiro[r + i][c + i] == simbolo for i in range(4)):
                return True
    # diagonal esquerda-baixo (↙)
    for r in range(LINHAS - 3):
        for c in range(3, COLUNAS):
            if all(tabuleiro[r + i][c - i] == simbolo for i in range(4)):
                return True
    return False

def verificar_empate(tabuleiro):
    return all(tabuleiro[0][c] != VAZIO for c in range(COLUNAS))

def alternar_jogador(simbolo_atual):
    return "O" if simbolo_atual == "X" else "X"

# --- Menu inicial ---

def menu_principal():
    while True:
        print("\n==== CONNECT 4 ====")
        print("1 - Jogar")
        print("2 - Ver ranking")
        print("0 - Sair")
        op = input("Escolha uma opção: ").strip()
        if op in ("0", "1", "2"):
            return op
        print("Entrada inválida. Tente novamente.")

def escolher_modo():
    while True:
        print("\n-- Escolha o modo de jogo --")
        print("1 - Jogador vs Jogador (PVP)")
        print("2 - Jogador vs Computador (PVC)")
        escolha = input("Escolha o modo (1 ou 2): ").strip()
        if escolha == "1":
            return "PVP", None
        elif escolha == "2":
            while True:
                print("\nNíveis para o computador:")
                print("1 - Fácil (aleatório)")
                print("2 - Médio (tenta vencer / bloqueia)")
                nivel = input("Escolha o nível (1 ou 2): ").strip()
                if nivel == "1":
                    return "PVC", "FACIL"
                elif nivel == "2":
                    return "PVC", "MEDIO"
                else:
                    print("Entrada inválida. Tente novamente.")
        else:
            print("Entrada inválida. Tente novamente.")

# --- IA ---

def jogadas_validas(tabuleiro):
    return [c for c in range(COLUNAS) if coluna_valida(tabuleiro, c)]

def jogada_computador_facil(tabuleiro):
    colunas = jogadas_validas(tabuleiro)
    if not colunas:
        return None
    return random.choice(colunas)

def jogada_computador_medio(tabuleiro, simbolo_computador, simbolo_jogador):
    colunas = jogadas_validas(tabuleiro)
    if not colunas:
        return None

    # 1) tenta vencer
    for col in colunas:
        copia = copy.deepcopy(tabuleiro)
        jogar(copia, col, simbolo_computador)
        if verificar_vitoria(copia, simbolo_computador):
            return col

    # 2) tenta bloquear vitória do jogador
    for col in colunas:
        copia = copy.deepcopy(tabuleiro)
        jogar(copia, col, simbolo_jogador)
        if verificar_vitoria(copia, simbolo_jogador):
            return col

    # 3) prefere colunas centrais
    centro = COLUNAS // 2
    ordenadas = sorted(colunas, key=lambda c: abs(c - centro))
    return random.choice(ordenadas[:3]) if ordenadas else random.choice(colunas)

# --- Entrada de nomes ---

def pedir_nome(prompt):
    while True:
        nome = input(prompt).strip()
        if nome:
            return nome
        print("Por favor, digite um nome.")

def coletar_nomes(modo):
    if modo == "PVP":
        nome_x = pedir_nome("Nome do jogador que será X (começa): ")
        nome_o = pedir_nome("Nome do jogador que será O: ")
        return nome_x, nome_o
    else:
        nome_humano = pedir_nome("Seu nome: ")
        return nome_humano, "Computador"

# --- CSV: apenas vitórias dos jogadores ---

def _ensure_csv(file_path, headers):
    """Garante que o CSV existe com cabeçalho."""
    create_header = not os.path.exists(file_path) or os.path.getsize(file_path) == 0
    if create_header:
        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

def log_vitoria(datahora, modo, nivel, vencedor, movimentos, duracao):
    """
    Grava apenas as vitórias dos jogadores (nunca do computador).
    Campos: datahora, modo, nivel, vencedor, movimentos, duracao
    """
    _ensure_csv(VITORIAS_CSV, CSV_HEADERS)
    with open(VITORIAS_CSV, mode="a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([datahora, modo, (nivel or ""), vencedor, movimentos, f"{duracao:.2f}"])

def show_ranking():
    """
    Lê o CSV de vitórias e exibe ranking acumulado por nome do vencedor.
    """
    if not os.path.exists(VITORIAS_CSV) or os.path.getsize(VITORIAS_CSV) == 0:
        print("\nNenhum histórico de vitórias encontrado para montar o ranking.")
        return

    vitorias = {}
    total = 0
    try:
        with open(VITORIAS_CSV, mode="r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                vencedor = (row.get("vencedor") or "").strip()
                if not vencedor:
                    continue
                vitorias[vencedor] = vitorias.get(vencedor, 0) + 1
                total += 1
    except Exception as e:
        print(f"\n[!] Falha ao ler ranking: {e}")
        return

    print("\n==== RANKING DE VITÓRIAS ====")
    if total == 0:
        print("Sem vitórias registradas.")
        return

    ordered = sorted(vitorias.items(), key=lambda kv: kv[1], reverse=True)
    for pos, (nome, count) in enumerate(ordered, start=1):
        print(f"{pos:>2}º - {nome}: {count} vitória(s)")
    print(f"Total de vitórias registradas: {total}")

# --- Animação de "Computador pensando..." ---
SPINNER = ["   ", ".  ", ".. ", "..."]

def think_anim(duracao: float):
    """
    Mostra 'Computador pensando...' com pontinhos animados na mesma linha.
    Usa carriage return para reescrever sem empurrar a tela, e flush para
    atualização imediata.
    """
    if duracao <= 0:
        return
    inicio = time.perf_counter()
    i = 0
    while True:
        decorrido = time.perf_counter() - inicio
        if decorrido >= duracao:
            break
        texto = f"\r🕒 Computador pensando{SPINNER[i % len(SPINNER)]}"
        sys.stdout.write(texto)
        sys.stdout.flush()
        time.sleep(ANIM_FRAME)
        i += 1
    # Limpa a linha de animação e vai para a próxima linha
    sys.stdout.write("\r" + " " * 50 + "\r")
    sys.stdout.flush()

# --- Loop de uma partida ---

def jogar_partida(modo, nivel, nome_x, nome_o):
    tabuleiro = criar_tabuleiro()
    jogador_atual = "X"  # X sempre começa
    simbolo_humano = "X"            # no PVC humano é X
    simbolo_computador = "O"        # no PVC computador é O

    move_no = 0
    start_time = time.perf_counter()
    inicio_iso = datetime.now().isoformat(timespec="seconds")

    print(f"\nPeças: {nome_x} = {render('X')}  |  {nome_o} = {render('O')}")
    mostrar_tabuleiro(tabuleiro)

    while True:
        # Nome de quem joga agora (para prompts)
        nome_atual = nome_x if jogador_atual == "X" else nome_o

        if modo == "PVP":
            try:
                s = input(f"{nome_atual} ({render(jogador_atual)}), escolha a coluna (0-{COLUNAS-1}): ").strip()
                coluna = int(s)
            except ValueError:
                print("Entrada inválida. Digite um número de coluna.")
                continue

            if not coluna_valida(tabuleiro, coluna):
                print("Coluna inválida ou cheia. Tente outra.")
                continue

        else:
            # PVC
            if jogador_atual == simbolo_humano:
                try:
                    s = input(f"{nome_x} ({render(simbolo_humano)}), escolha a coluna (0-{COLUNAS-1}): ").strip()
                    coluna = int(s)
                except ValueError:
                    print("Entrada inválida. Digite um número de coluna.")
                    continue

                if not coluna_valida(tabuleiro, coluna):
                    print("Coluna inválida ou cheia. Tente outra.")
                    continue
            else:
                # --- Animação de "pensando" ---
                think_anim(DELAY_COMPUTADOR)

                if nivel == "FACIL":
                    coluna = jogada_computador_facil(tabuleiro)
                elif nivel == "MEDIO":
                    coluna = jogada_computador_medio(tabuleiro, simbolo_computador, simbolo_humano)
                else:
                    coluna = jogada_computador_facil(tabuleiro)

                if coluna is None:
                    print("Nenhuma jogada possível para o computador.")
                    break
                print(f"{nome_o} ({render(simbolo_computador)}) escolheu a coluna {coluna}")

        # realiza a jogada
        sucesso, _ = jogar_com_linha(tabuleiro, coluna, jogador_atual)
        if not sucesso:
            print("Erro ao jogar nessa coluna (talvez cheia). Tente novamente.")
            continue

        move_no += 1
        mostrar_tabuleiro(tabuleiro)

        # checar vitória
        if verificar_vitoria(tabuleiro, jogador_atual):
            duration = time.perf_counter() - start_time

            # Determina nome do vencedor
            vencedor_nome = nome_x if jogador_atual == "X" else nome_o

            if modo == "PVC" and vencedor_nome == "Computador":
                # Não salvar vitórias do computador
                print("Computador venceu! 😞")
            else:
                # Salvar apenas vitórias dos jogadores
                print(f"{vencedor_nome} venceu! 🎉")
                log_vitoria(
                    datahora=inicio_iso,
                    modo=modo,
                    nivel=nivel,
                    vencedor=vencedor_nome,
                    movimentos=move_no,
                    duracao=duration
                )

            # Ranking acumulado
            show_ranking()
            break

        # checar empate (não salva no CSV)
        if verificar_empate(tabuleiro):
            print("Empate! O tabuleiro está cheio.")
            show_ranking()
            break

        # alternar jogador
        jogador_atual = alternar_jogador(jogador_atual)

    print("Fim de jogo.")

# --- Ponto de entrada com menu persistente ---

def main():
    while True:
        opcao = menu_principal()
        if opcao == "0":
            print("Até a próxima! 👋")
            break
        elif opcao == "2":
            # Ver ranking
            show_ranking()
            continue
        elif opcao == "1":
            # Jogar
            modo, nivel = escolher_modo()
            nome_x, nome_o = coletar_nomes(modo)  # no PVC: (humano, "Computador")
            jogar_partida(modo, nivel, nome_x, nome_o)

if __name__ == "__main__":
    main()