# PRD v2.0 — *Corrida do Caldo de Cana*

* **Engine Alvo:** Godot 4.3+ (GDScript — leve, multiplataforma Windows/Linux)
* **Resolução & Escala:** `1280x720` nativo (`stretch/mode = canvas_items`, `aspect = keep`), Câmera `1x`, Grid base `64x64 px` (`20 x 11.25` tiles visíveis em tela)
* **Gênero & Câmera:** 2D Plataforma Lateral / Run & Gun Arcade com câmera suavizada (*follow + look-ahead* leve)
* **Escopo & Duração:** 4 Fases progressivas + Boss Final (`~6 a 8 minutos` de gameplay)
* **Estratégia de Produção:** *Greybox First* — protótipo 100% jogável em blockout dimensionado (`TileMapLayer 64x64` + cenas modulares com `ColorRect`), permitindo iteração imediata de **Level Design** na Godot enquanto a arte e o áudio são gerados via **Google Colab** e refinados pela equipe.

---

## 1. Visão de Produto, Core Loop e Arco Narrativo

### Premissa
Seu **Zé do Pastel** acorda atrasado às **11h30** de uma sexta-feira em pleno centro urbano. O cheiro da massa fresca que ele deixou fermentando escapou pela janela e acordou a **Fome Coletiva** da cidade — transformando trabalhadores, estudantes e transeuntes em **Famintos Hipnotizados** que marcham em direção à sua pastelaria fechada. Com sua bandeja térmica cheia de pastéis crocantes e garrafas de Guaraná gelado espalhadas pelo caminho, Seu Zé precisa atravessar o bairro, chegar à loja e ligar a moenda de cana antes que a multidão derrube a porta.

### Core Loop (Ciclo de 30 Segundos)
1. **AVANÇAR E LER O TERRENO:** Correr pela rua escolhendo rotas no chão ou no alto (carros, toldos, bancas `one_way`).
2. **DESVIAR E MIRAR:** Pular obstáculos/poças e alinhar o arremesso de pastel em 4/8 direções contra famintos e executivos em dash.
3. **ACALMAR E COLETAR:** Acertar pastéis nos famintos (que recuperam a consciência), coletar Guaranás (`+1` vida) ou Bandeja Extra (tiro triplo) e ativar Orelhões (checkpoints).
4. **REPETIR COM RITMO CRESCENTE:** Cada fase adiciona um novo elemento de risco/verticalidade até o confronto final na pastelaria.

### Progressão Narrativa por Fase
* **Fase 1 — A Rua da Vizinhança (`11h35`):** Seu Zé sai de casa de avental e bandeja na mão. Os primeiros vizinhos sonolentos bloqueiam a calçada. Introdução orgânica (sem tutoriais invasivos) do pulo em 1 e 2 tiles, mira para cima/diagonal e arremesso de pastel.
* **Fase 2 — A Avenida do Meio-Dia (`11h45`):** O trânsito está parado e a multidão aumenta. Seu Zé usa carros parados (sólidos) e toldos/pontos de ônibus (`one_way`) para navegar por cima ou lidar com micro-emboscadas visíveis pelos dois lados. Introduz os primeiros **Executivos**.
* **Fase 3 — O Terminal e a Feira Livre (`11h55`):** Atalho pela feira coberta. **Poças de Caldo Melado** no chão reduzem a velocidade para `130 px/s`, criando pressão direta contra o *dash* dos **Executivos na Hora do Almoço** e valorizando a rota pelas bancas altas da feira.
* **Fase 4 — A Porta da Pastelaria & O Crítico Gastronômico (`12h00`):** Corredor curto de aquecimento (`~30s`) com um Orelhão na entrada da loja, seguido por uma **Arena Fixa (`1280x720`)** com plataformas elevadas (`one_way`: toldo e mesas) contra o **Crítico Gastronômico**, antes de ligar a moenda de cana na cena de vitória.

---

## 2. Bíblia de Métricas para Level Design (Grid `64x64 px`)

Estas medidas são o contrato fixo entre código e Level Design para garantir que todo salto, corredor e plataforma no editor da Godot seja justo e legível:

| Métrica | Valor em Pixels | Equivalência em Tiles (`64x64`) | Regra Prática de Level Design |
| --- | --- | --- | --- |
| **Hitbox do Jogador** | `32 x 64 px` | `0.5` larg. x `1.0` alt. | Passa por vãos de `1` tile (`64 px`), mas prefira `2` tiles (`128 px`) em passagens sob plataformas. |
| **Altura Máxima do Pulo** | `~150 px` | `~2.3` tiles | Altura máxima segura para plataforma alcançável: **2 tiles (`128 px`)**. |
| **Alcance Horizontal do Pulo** | `~260 px` | `~4.0` tiles | Largura máxima segura para vãos/buracos: **3 tiles (`192 px`)** (~68 px de folga). |
| **Passagem Inferior Padrão** | `128 px` | `2` tiles | Posicionar toldos/bancas `one_way` a `2` tiles acima do chão permite correr por baixo e subir por cima. |
| **Alcance do Projétil** | `~600 px` | `~9.3` tiles | Cerca de metade da largura visível da tela (`1280 px`). |
| **Velocidade Jogador vs Inimigo** | `260 px/s` | `~4.0` tiles/s | Jogador supera `faminto_basico` (`110 px/s`) e mantém leve vantagem sobre `faminto_rapido` (`240 px/s`). |

---

## 3. Controles, Física e Combate

### A. Input Map (Ações Abstratas — `project.godot`)
| Ação (`InputMap`) | Teclas / Botões Padrão | Comportamento |
| --- | --- | --- |
| `move_left` | `A` / `Seta Esquerda` | Move para a esquerda (`-260 px/s`) e atualiza direção do olhar. |
| `move_right` | `D` / `Seta Direita` | Move para a direita (`+260 px/s`) e atualiza direção do olhar. |
| `aim_up` | `W` / `Seta Cima` | Mira para cima (ou diagonal superior se combinada com `move_left`/`move_right`). |
| `aim_down` | `S` / `Seta Baixo` | Combinada com `jump` desce de plataforma `one_way`; no ar permite mirar diagonal inferior. |
| `jump` | `Espaço` / `C` | Pulo único variável com Coyote Time e Jump Buffer. |
| `shoot` | `J` / `Z` / `Botão Esq. Mouse` | Arremessa pastel na direção atual de mira (4/8 direções). |
| `pause` | `Esc` / `P` | Pausa o jogo (opcional no MVP, recomendado para menu rápido). |

### B. Física do Jogador (`scenes/player/player.tscn`)
* **State Machine:** `IDLE`, `RUN`, `JUMP`, `FALL`, `HURT`.
* **Velocidade Horizontal:** `260 px/s` (reduzida para `130 px/s` enquanto pisa em `obstaculo_poca.tscn`).
* **Pulo Calibrado (`~150 px` de altura):**
  * `gravity = 1150.0` px/s²
  * `jump_velocity = -590.0` px/s (`h = v² / 2g ≈ 151.3 px`)
  * **Pulo Variável:** Ao soltar `jump` durante a subida (`velocity.y < -150`), multiplica `velocity.y` por `0.5`.
  * **Coyote Time:** `0.12s` após sair da borda de uma plataforma.
  * **Jump Buffer:** `0.12s` antes de tocar o chão.
* **Ataque (`pastel_projectile.tscn`):**
  * Velocidade `550 px/s`, rotação visual contínua, linha reta na direção mirada (4/8 direções), destrói após percorrer `600 px` ou colidir com terreno/inimigo.
  * Munição infinita; cadência (`cooldown`) de `0.35s`.
  * **Power-up `Bandeja Extra`:** Por `8.0s`, cada disparo lança **3 pastéis** em leque (`-15°`, `0°`, `+15°` ao redor do vetor de mira).
* **Vida, Dano e Respawn:**
  * `5` pontos de vida (exibidos como 5 copos de caldo de cana no HUD).
  * Ao receber dano: perde `1` vida, ganha **`1.0s` de invencibilidade (*i-frames* piscando)** + pequeno knockback (`180 px/s` contrário ao impacto, `-220 px/s` em Y).
  * Ao zerar os `5` copos: respawna no último `checkpoint_orelhao` ativado com vida cheia (sem Game Over punitivo que apague a fase).
  * Queda em buraco (se usado no level design): perde `1` vida e retorna ao último ponto seguro / checkpoint.
* **Horários & Pontuação:** Os horários (`11h35` a `12h00`) compõem o clima narrativo. O relógio conta o tempo da fase para calcular **bônus de pontuação por rapidez** ao final de cada nível, sem derrota por tempo esgotado.

---

## 4. Entidades, Inimigos e Camadas de Colisão

### A. Collision Layers (Godot Physics 2D)
Padronizar as layers evita bugs de projétil atravessando parede ou inimigo bloqueando item:

| Layer | Nome | Quem Pertence |
| --- | --- | --- |
| `1` | `World` | `TileMapLayer` sólido, `carro_bloco`, `plataforma_oneway` |
| `2` | `Player` | `player.tscn` |
| `3` | `Enemies` | `faminto_basico`, `faminto_rapido`, `boss_critico` |
| `4` | `PlayerProjectiles` | `pastel_projectile.tscn` |
| `5` | `EnemyProjectiles` | Pratos e ondas de choque do `boss_critico` |
| `6` | `ItemsAndTriggers` | `item_guarana`, `item_bandeja_extra`, `obstaculo_poca`, `checkpoint_orelhao`, `level_exit` |

### B. Tabela de Cenas Modulares
| Cena (`.tscn`) | Nó Raiz | Comportamento & Parâmetros (`@export`) |
| --- | --- | --- |
| `faminto_basico.tscn` | `CharacterBody2D` | Grupo `inimigos`. State Machine (`IDLE`, `CHASE`, `SATISFIED`). Ao entrar na visão/alcance (`~640 px`), anda em direção ao player a `110 px/s`. **HP:** `2` hits. **Dano:** `1`. |
| `faminto_rapido.tscn` | `CharacterBody2D` | Grupo `inimigos`. State Machine (`WAIT`, `TELEGRAPH`, `DASH`, `SATISFIED`). Detecta player a `320 px`, exibe ícone/aviso `!` por **`0.35s`** e corre em direção ao player a `240 px/s`. **HP:** `1` hit. **Dano:** `1`. |
| `boss_critico.tscn` | `CharacterBody2D` | Grupo `inimigos`. **HP:** `15` hits. State Machine cíclica com telegrafação (`0.5s`): **(1) Investida (`charge`)** cruzando a arena a `360 px/s`; **(2) Arremesso de Pratos Vazios** (2–3 pratos em altura média/alta); **(3) Onda de Choque de Fome** (pulso rasteiro no chão que obriga o player a pular ou subir nas plataformas `one_way`). |
| `item_guarana.tscn` | `Area2D` | Recupera `+1` de vida (máx `5`). Destrói ao coletar + toca SFX. |
| `item_bandeja_extra.tscn` | `Area2D` | Ativa `bandeja_extra` por `8.0s` no `GameManager`. Destrói ao coletar. |
| `obstaculo_poca.tscn` | `Area2D` | **Poça de Caldo Melado:** Ao entrar, aplica multiplicador de velocidade (`130 px/s`) no player; ao sair, restaura `260 px/s`. |
| `checkpoint_orelhao.tscn` | `Area2D` | Salva `respawn_position` da fase atual e muda cor/luz para verde. |
| `plataforma_oneway.tscn` | `StaticBody2D` | `CollisionShape2D` com `one_way_collision = true` (toldos, pontos de ônibus, bancas de feira, mesas). |
| `carro_bloco.tscn` | `StaticBody2D` | Bloco sólido (`192x96` ou `128x64`) para veículos parados na Avenida. |
| `level_exit.tscn` | `Area2D` | Dispara transição para próxima fase (ou `victory_screen` após o Boss). |

---

## 5. Orçamento de Level Design por Fase (Guia do Designer)

Cada fase usa `TileMapLayer` (`64x64 px`) organizado em camadas (`Background`, `Terrain`, `Props`, `Foreground`) + instâncias modulares:

| Fase | Comprimento Alvo | Layout & Ritmo (Pacing) | Orçamento Base |
| --- | --- | --- | --- |
| **Fase 1 (`fase_01_rua.tscn`)** | `~5.500 px` (`~85` tiles, `~1 min`) | **Onboarding sem texto:** (1) Rua reta com 1º `faminto_basico`; (2) Degrau de `1` tile (`64 px`) + plataforma `one_way` de `2` tiles (`128 px`) com `Guaraná` em cima; (3) Orelhão no meio; (4) Inimigo em cima de toldo ensinando mira para cima/diagonal; (5) Pequena sequência final com `Bandeja Extra`. | `1` Orelhão, `6–8` Famintos Básicos, `2` Guaranás, `1` Bandeja Extra. |
| **Fase 2 (`fase_02_avenida.tscn`)** | `~7.000 px` (`~110` tiles, `~1.5 min`) | **Verticalidade e Flanco Justo:** Carros sólidos (`1–2` tiles de altura) intercalados com pontos de ônibus e toldos `one_way`. **2 pontos de micro-emboscada visível** (famintos já visíveis atrás em toldos/carros e à frente na pista, sem spawn surpresa colado às costas). Introdução controlada de `2–3` **Executivos**. | `2` Orelhões, `10–12` Famintos Básicos, `2–3` Executivos, `2` Guaranás, `2` Bandejas Extra. |
| **Fase 3 (`fase_03_feira.tscn`)** | `~7.500 px` (`~118` tiles, `~1.5–2 min`) | **Risco vs. Recompensa:** Piso da feira com **Poças de Caldo Melado** (`130 px/s`) combinadas com **Executivos** (`dash` após `0.35s` de aviso). Bancas da feira (`one_way` a `128 px` do chão) criam uma rota superior mais segura e veloz para quem domina os saltos. | `2` Orelhões, `8` Famintos Básicos, `6–8` Executivos, `5–6` Poças, `3` Guaranás, `2` Bandejas Extra. |
| **Fase 4 (`fase_04_pastelaria.tscn`)** | `~2.200 px` corredor + **Arena `1280x720`** (`~2 min`) | **Clímax:** Corredor de aproximação curto (`~25–30s`) com `1` Orelhão e `1` Guaraná + `1` Bandeja Extra antes da fachada. Ao entrar na área da pastelaria, câmera trava na **Arena (`1280x720`)** equipada com **2–3 plataformas `one_way`** (toldo central + 2 mesas laterais) para enfrentar o **Crítico Gastronômico** e ligar a moenda de cana. | `1` Orelhão pré-boss, `3–4` inimigos no corredor, `1` Guaraná + `1` Bandeja na arena, `1` Boss (`15` hits). |

---

## 6. Arquitetura de Pastas do Projeto Godot 4

```text
corrida-caldo-de-cana/
├── project.godot
├── assets/
│   ├── sprites/               # Placeholders no Greybox -> sobrescritos por Colab / Raphael
│   └── audio/                 # SFX sintetizados no Colab -> sobrescritos por Nichollas
├── resources/
│   └── tileset_cidade.tres    # TileSet 64x64 com colisão sólida na layer World
├── scenes/
│   ├── player/                # player.tscn, pastel_projectile.tscn
│   ├── enemies/               # faminto_basico.tscn, faminto_rapido.tscn, boss_critico.tscn
│   ├── items/                 # item_guarana.tscn, item_bandeja_extra.tscn, checkpoint_orelhao.tscn
│   ├── environment/           # plataforma_oneway.tscn, carro_bloco.tscn, obstaculo_poca.tscn, level_exit.tscn
│   ├── levels/                # fase_01_rua.tscn, fase_02_avenida.tscn, fase_03_feira.tscn, fase_04_pastelaria.tscn
│   └── ui/                    # hud.tscn, main_menu.tscn, victory_screen.tscn
└── scripts/
    ├── autoload/
    │   └── GameManager.gd     # Estado global, signals (Observer), vida, respawn, score, timer e troca de cenas
    ├── player/
    ├── enemies/
    ├── items/
    └── ui/
```

---

## 7. Configuração do Ambiente, `godot-mcp` e Google Colab

### A. Configuração Local (`godot-mcp` no Antigravity)
No ambiente atual (Windows), `node` (`C:\Program Files\nodejs\node.exe`), `npx` e `python` (`C:\Python314\python.exe`) já estão disponíveis, mas o executável do **Godot 4** ainda não foi detectado no `PATH`. Antes de iniciar a execução via `godot-mcp`:
1. Instale o **Godot 4.3+ (Standard GDScript)** e anote o caminho do `.exe`.
2. Configure o servidor MCP no `mcp_config.json` do Antigravity:

**Windows:**
```json
{
  "mcpServers": {
    "godot": {
      "command": "npx",
      "args": ["-y", "@coding-solo/godot-mcp"],
      "env": {
        "GODOT_PATH": "C:\\Caminho\\Para\\Godot_v4.3-stable_win64.exe"
      }
    }
  }
}
```
*(Em Linux Mint, basta trocar `GODOT_PATH` para `"/usr/local/bin/godot"`).*

### B. Pipeline do Google Colab (Sprites e SFX em Lote na Nuvem)
Para gerar o pacote inicial de arte e áudio sem pesar seu notebook, use o script pronto em [`tools/colab_asset_generator.py`](tools/colab_asset_generator.py) dentro de um notebook no **Google Colab** com Runtime **Python 3 + GPU T4/L4**.

**Contrato de Geração e Recorte (`rembg` Seletivo):**
1. **Grupo A — Personagens & Itens (COM `rembg`, fundo transparente `RGBA`):**
   * `player_idle.png` (`64x64`), `faminto_basico.png` (`64x64`), `faminto_rapido.png` (`64x64`), `boss_critico.png` (`128x128`)
   * `pastel.png` (`32x32`), `guarana.png` (`32x32`), `bandeja_extra.png` (`48x48`)
2. **Grupo B — Objetos Modulares (COM `rembg`, proporcionais ao grid `64x64`):**
   * `carro.png` (`192x96`), `toldo.png` (`192x64`), `banca_feira.png` (`192x64`), `orelhao.png` (`64x128`), `poca_caldo.png` (`128x32`), `pastelaria.png` (`320x256`)
3. **Grupo C — Tiles do `TileMapLayer` (SEM `rembg`, opacos `64x64`):**
   * `tile_asfalto.png` (`64x64`), `tile_calcada.png` (`64x64`), `tile_parede_urbana.png` (`64x64`)
4. **Grupo D — SFX Arcade Sintetizados (`.wav` via NumPy/SciPy até o Nichollas entregar o áudio final):**
   * `sfx_jump.wav`, `sfx_throw.wav`, `sfx_hit.wav`, `sfx_guarana.wav`, `sfx_powerup.wav`, `sfx_checkpoint.wav`, `sfx_damage.wav`, `sfx_boss_charge.wav`

**Integração automática na Godot:** Todas as cenas *Greybox* já nascem com um nó `Sprite2D` apontando para `res://assets/sprites/<nome>.png` + um `ColorRect` de fallback caso a textura ainda não exista. Basta extrair o `assets_pack.zip` gerado pelo Colab dentro de `corrida-caldo-de-cana/` para substituir os placeholders sem deslocar hitboxes.

### C. Direção de Arte e Leitura (Para o Raphael)
* **Contraste Jogabilidade vs. Cenário:** Fundos e tiles de rua em saturação média-baixa; Seu Zé (avental claro/vermelho), pastéis (dourado quente), Guaraná (verde vibrante) e olhos/aura dos famintos em alto contraste para leitura instantânea a `260 px/s`.
* **Consistência de Escala:** Respeitar exatamente as dimensões da Seção 7B ao sobrescrever qualquer PNG.

### D. Balanceamento e Áudio (Para Ryan e Nichollas)
* **Ryan:** Ajustar parâmetros diretamente no Inspector via variáveis `@export` (`move_speed`, `jump_velocity`, `gravity`, `coyote_time`, `shoot_cooldown`, `hp`, `dash_telegraph_time`).
* **Nichollas:** Substituir os `.wav`/`.ogg` em `assets/audio/` mantendo os nomes de arquivo, ou trocar os streams nos nós `AudioStreamPlayer`.
