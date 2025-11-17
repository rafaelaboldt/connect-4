
# 🎮 Connect 4 — Projeto de Algoritmos e Estrutura de Dados

Este projeto foi desenvolvido por **Rafaela Boldt** como parte da disciplina **Algoritmos e Estrutura de Dados**, durante o 3° semestre em **Análise e Desenvolvimento de Sistemas** na faculdade de Tecnologia UniSenac. O objetivo é aplicar conceitos fundamentais da programação em Python por meio da implementação do clássico jogo **Connect 4**.

## 🧠 Conceitos aplicados

- Estruturas de dados (listas bidimensionais)
- Modularização e funções
- Controle de fluxo e lógica condicional
- Manipulação de arquivos `.csv`
- Interação com o usuário via terminal
- Inteligência artificial simples (nível fácil e médio)
- Animação e formatação com cores no terminal

## 🎮 Sobre o jogo

**Connect 4** é um jogo de estratégia para dois jogadores. Cada jogador insere uma peça em uma coluna do tabuleiro, e o objetivo é formar uma linha com **quatro peças consecutivas** — na horizontal, vertical ou diagonal.

### ⚙️ Funcionalidades

- Menu inicial com opções: **Jogar**, **Ver ranking** e **Sair**
- Modo **Jogador vs Jogador (PVP)**
- Modo **Jogador vs Computador (PVC)** com dois níveis:
  - **Fácil**: jogadas aleatórias
  - **Médio**: tenta vencer ou bloquear o adversário
- Tabuleiro com **peças coloridas** (ANSI) e **alinhamento visual estável**
- Animação de "Computador pensando…"
- Registro de **vitórias dos jogadores** em arquivo `connect4_vitorias.csv`
- Sistema de **ranking** com contagem de vitórias por nome

## 📦 Requisitos

- Python 3.10 ou superior
- Biblioteca `colorama` (para cores no terminal)

Instale com:

```bash
pip install colorama
```

> **Observação**: No macOS e em distribuições Linux, terminais costumam suportar ANSI nativamente. No Windows, a biblioteca `colorama` garante compatibilidade.

## ▶️ Como executar

1. Clone este repositório:
   ```bash
   git clone https://github.com/rafaelaboldt/connect-4.git
   cd connect-4
   ```

2. Instale dependência:
   ```bash
   pip install colorama
   ```
3. Execute o jogo:
   ```bash
   python connect4.py
   ```

Ao iniciar, você verá um **menu principal** com opções para **Jogar** ou **Ver ranking**. No modo **Jogar**, escolha entre **PVP** ou **PVC**, informe os nomes dos jogadores e comece a partida.

## 🏆 Ranking

As vitórias **apenas de jogadores humanos** são registradas automaticamente em `connect4_vitorias.csv`. O ranking é exibido ao final de cada partida e também pode ser acessado diretamente pelo menu inicial.

## 📁 Estrutura do CSV de vitórias

Arquivo: `connect4_vitorias.csv`

Campos:

- `datahora`: data e hora da partida
- `modo`: PVP ou PVC
- `nivel`: nível do computador (se aplicável)
- `vencedor`: nome do jogador vencedor
- `movimentos`: número total de jogadas
- `duracao`: tempo total da partida (em segundos)

> Vitórias do **Computador** **não** são registradas.

## 🗂️ Estrutura do projeto (sugerida)

```
.
├── connect4.py               # Código-fonte principal (ANSI, ranking e CSV)
├── connect4_vitorias.csv     # (gerado em tempo de execução)
└── README.md                 # Este arquivo
```

## 🧪 Testes manuais

- Validar vitória horizontal, vertical e diagonal
- Tentar jogar em colunas cheias (deve bloquear)
- Conferir registro no CSV quando um **jogador humano** vence
- Conferir que **vitórias do Computador** não são salvas
- Ver ranking sem partidas salvas (mensagem amigável)

## 🛠️ Melhorias futuras

- Nível **Difícil**
- Interface gráfica
- Testes automatizados
- Opção de **resetar ranking** pelo menu (com confirmação)

## 🙌 Créditos

- **Autoria**: Rafaela Boldt
- **Disciplina**: Algoritmos e Estrutura de Dados

## 📜 Licença

Este projeto está licenciado sob a **MIT License**. Sinta-se à vontade para usar e adaptar para fins educacionais. Se publicar melhorias, dê os devidos créditos. :)
