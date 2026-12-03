# Plano de Execução — *Corrida do Caldo de Cana*

> **Objetivo:** Construir o protótipo 100% jogável em **Godot 4** seguindo o modelo *Greybox First* definido no [PRD.md](../PRD.md), preparando todas as cenas modulares, `TileMapLayer 64x64`, mecânicas calibradas e blockout das 4 fases para iteração imediata de Level Design.
>
> **Pré-requisito antes da Tarefa 1:** Confirmar onde está instalado o executável da **Godot 4.3+** no Windows e configurar o `godot-mcp` (ou executar a criação direta dos arquivos `.godot`, `.tscn`, `.tres`, `.gd` validando via Godot CLI/MCP).

---

## Visão Geral das Tarefas

1. **Tarefa 1 — Fundação do Projeto, InputMap, Layers e `GameManager.gd`**
2. **Tarefa 2 — TileSet Compartilhado (`64x64`) e Sistema de Fallback Visual**
3. **Tarefa 3 — Projétil (`pastel_projectile.tscn`) e Jogador (`player.tscn`)**
4. **Tarefa 4 — Blocos Modulares de Level Design e Itens**
5. **Tarefa 5 — Inimigos (`faminto_basico`, `faminto_rapido`) e Chefe (`boss_critico`)**
6. **Tarefa 6 — UI (`main_menu`, `hud`, `victory_screen`)**
7. **Tarefa 7 — Blockout Jogável das 4 Fases (`fase_01_rua` a `fase_04_pastelaria`)**
8. **Tarefa 8 — Geração do Pacote Inicial no Google Colab & Validação Final**

---

### Tarefa 1: Fundação do Projeto, InputMap, Layers e `GameManager.gd`

**Arquivos:**
- Criar: `corrida-caldo-de-cana/project.godot`
- Criar: `corrida-caldo-de-cana/scripts/autoload/GameManager.gd`

**Passos:**
- [ ] Inicializar `project.godot` com:
  - Viewport `1280x720`, `stretch/mode="canvas_items"`, `stretch/aspect="keep"`.
  - Nomes das Physics Layers 2D (`1: World`, `2: Player`, `3: Enemies`, `4: PlayerProjectiles`, `5: EnemyProjectiles`, `6: ItemsAndTriggers`).
  - `InputMap` completo: `move_left` (`A`/Esq), `move_right` (`D`/Dir), `aim_up` (`W`/Cima), `aim_down` (`S`/Baixo), `jump` (`Space`/`C`), `shoot` (`J`/`Z`/Mouse Left), `pause` (`Escape`/`P`).
  - Autoload `GameManager="*res://scripts/autoload/GameManager.gd"`.
- [ ] Implementar `GameManager.gd` com padrão Observer (Signals):
  - Sinais: `health_changed(new_hp, max_hp)`, `score_changed(new_score)`, `powerup_changed(active, remaining_time)`, `level_started(level_index, title, clock_label)`, `player_died()`.
  - Estado: `max_hp = 5`, `hp = 5`, `score = 0`, `powerup_timer = 0.0`, `respawn_position = Vector2.ZERO`, `level_elapsed_time = 0.0`, lista ordenada de fases (`fase_01_rua` ... `fase_04_pastelaria`) e `victory_screen`.
  - Métodos: `damage_player(amount)`, `heal_player(amount)`, `activate_triple_shot(duration)`, `set_checkpoint(pos)`, `respawn_player()`, `complete_level()` (calcula bônus por rapidez e troca cena), `restart_game()`.
- [ ] **Verificação:** Abrir projeto na Godot / validar sintaxe GDScript sem erros de autoload.

---

### Tarefa 2: TileSet Compartilhado (`64x64`)

**Arquivos:**
- Criar: `corrida-caldo-de-cana/resources/tileset_cidade.tres`

**Passos:**
- [ ] Criar `TileSet` com `tile_size = Vector2i(64, 64)`.
- [ ] Configurar `physics_layer_0` na Layer `1` (`World`).
- [ ] Definir ao menos 3 tiles base (asfalto, calçada, parede urbana) com colisão retangular `64x64` e textura placeholder (ou atlas gerado) para que o `TileMapLayer` já permita pintar e editar fases no editor imediatamente.
- [ ] **Verificação:** Instanciar um `TileMapLayer` de teste com `tileset_cidade.tres` e confirmar colisão sólida alinhada ao grid `64x64`.

---

### Tarefa 3: Projétil (`pastel_projectile.tscn`) e Jogador (`player.tscn`)

**Arquivos:**
- Criar: `corrida-caldo-de-cana/scenes/player/pastel_projectile.tscn`
- Criar: `corrida-caldo-de-cana/scripts/player/pastel_projectile.gd`
- Criar: `corrida-caldo-de-cana/scenes/player/player.tscn`
- Criar: `corrida-caldo-de-cana/scripts/player/player.gd`

**Passos:**
- [ ] Implementar `pastel_projectile.gd` (`Area2D`, layer `4`, mask `1 | 3`):
  - `@export var speed := 550.0`, `@export var max_distance := 600.0`, `@export var damage := 1`, `@export var spin_speed := 12.0`.
  - Recebe `direction: Vector2` normalizado, move em linha reta, gira visual, chama `take_damage(damage)` em corpos do grupo `inimigos`, ou se destrói ao bater em parede (`World`) ou atingir `max_distance`.
- [ ] Implementar `player.gd` (`CharacterBody2D`, layer `2`, mask `1`):
  - Hitbox `RectangleShape2D(32, 64)` + `ColorRect` placeholder `64x64` + `Sprite2D` opcional (`res://assets/sprites/player_idle.png`).
  - `@export` para tuning: `move_speed = 260.0`, `slow_speed = 130.0`, `gravity = 1150.0`, `jump_velocity = -590.0`, `coyote_time = 0.12`, `jump_buffer = 0.12`, `shoot_cooldown = 0.35`, `invincibility_duration = 1.0`.
  - Suporte a descida de plataforma `one_way` (`aim_down` + `jump` desabilita colisão por `0.15s` ou `position.y += 2`).
  - Cálculo de mira em **4/8 direções** a partir de `Input.get_vector` / estado de `aim_up`, `aim_down` e `facing_dir`.
  - Disparo simples ou triplo (`-15°`, `0°`, `+15°`) quando `GameManager.is_triple_shot_active()`.
  - `Camera2D` suavizada (`position_smoothing_enabled = true`, `position_smoothing_speed = 7.0`) com limites configuráveis por fase.
  - `take_damage(amount, knockback_dir)` com *i-frames* piscando (`1.0s`) e notificação ao `GameManager`.
- [ ] **Verificação:** Testar em cena isolada: pulo atinge plataforma a `128 px` de altura, passa por baixo de plataforma a `128 px`, atravessa vão de `192 px`, atira nas 8 direções e recebe `i-frames` ao levar dano.

---

### Tarefa 4: Blocos Modulares de Level Design e Itens

**Arquivos:**
- Criar: `corrida-caldo-de-cana/scenes/environment/plataforma_oneway.tscn`
- Criar: `corrida-caldo-de-cana/scenes/environment/carro_bloco.tscn`
- Criar: `corrida-caldo-de-cana/scenes/environment/obstaculo_poca.tscn` + `scripts/environment/obstaculo_poca.gd`
- Criar: `corrida-caldo-de-cana/scenes/environment/level_exit.tscn` + `scripts/environment/level_exit.gd`
- Criar: `corrida-caldo-de-cana/scenes/items/item_guarana.tscn` + `scripts/items/item_guarana.gd`
- Criar: `corrida-caldo-de-cana/scenes/items/item_bandeja_extra.tscn` + `scripts/items/item_bandeja_extra.gd`
- Criar: `corrida-caldo-de-cana/scenes/items/checkpoint_orelhao.tscn` + `scripts/items/checkpoint_orelhao.gd`

**Passos:**
- [ ] `plataforma_oneway.tscn`: `StaticBody2D` (layer `1`), `CollisionShape2D` `192x24` com `one_way_collision = true` (toldos, pontos de ônibus, bancas).
- [ ] `carro_bloco.tscn`: `StaticBody2D` (layer `1`), `CollisionShape2D` `192x96` (carro sólido escalável).
- [ ] `obstaculo_poca.tscn`: `Area2D` (layer `6`, mask `2`), reduz velocidade do player para `130 px/s` em `body_entered` e restaura em `body_exited`.
- [ ] `item_guarana.tscn`: `Area2D` cura `+1` HP se HP < máx (ou dá pontos bônus se cheio).
- [ ] `item_bandeja_extra.tscn`: `Area2D` ativa tiro triplo por `8.0s`.
- [ ] `checkpoint_orelhao.tscn`: `Area2D` salva `global_position` no `GameManager` e muda cor do indicador para verde.
- [ ] `level_exit.tscn`: `Area2D` chama `GameManager.complete_level()` (com proteção para disparar apenas 1 vez).
- [ ] **Verificação:** Testar cada objeto interagindo com `player.tscn`.

---

### Tarefa 5: Inimigos e Boss Final

**Arquivos:**
- Criar: `corrida-caldo-de-cana/scenes/enemies/faminto_basico.tscn` + `scripts/enemies/faminto_basico.gd`
- Criar: `corrida-caldo-de-cana/scenes/enemies/faminto_rapido.tscn` + `scripts/enemies/faminto_rapido.gd`
- Criar: `corrida-caldo-de-cana/scenes/enemies/boss_critico.tscn` + `scripts/enemies/boss_critico.gd`
- Criar: `corrida-caldo-de-cana/scenes/enemies/boss_projectile.tscn` + `scripts/enemies/boss_projectile.gd` (pratos e onda de choque)

**Passos:**
- [ ] `faminto_basico.gd`: Grupo `inimigos`, layer `3`, mask `1`. Usa `VisibleOnScreenNotifier2D` (ou distância `640 px`) para ativar perseguição (`110 px/s`), vira na direção do player, aplica `1` dano em contato (`Area2D` hitbox), morre/fica satisfeito com `2` hits e soma pontos.
- [ ] `faminto_rapido.gd`: Grupo `inimigos`. Fica parado até player estar a `<= 320 px`; mostra indicador `!` por **`0.35s`** (`TELEGRAPH`); então corre a `240 px/s` (`DASH`). Morre com `1` hit.
- [ ] `boss_critico.gd`: Grupo `inimigos`, `15` HP, sinal `boss_hp_changed(hp, max_hp)` e `boss_defeated()`. Alterna estados com pausa telegrafada (`0.5s`):
  1. `CHARGE`: investida horizontal até a borda da arena (`360 px/s`).
  2. `THROW_PLATES`: arremessa 2–3 pratos (`boss_projectile`) em direção ao player.
  3. `SHOCKWAVE`: emite onda de choque rasteira para os dois lados no chão (`1280 px` arena), forçando pulo ou uso das plataformas `one_way`.
- [ ] **Verificação:** Testar morte/satisfação de cada inimigo, telegraph do Executivo e ciclo completo dos 3 ataques do Boss.

---

### Tarefa 6: Interface (`main_menu`, `hud`, `victory_screen`)

**Arquivos:**
- Criar: `corrida-caldo-de-cana/scenes/ui/main_menu.tscn` + `scripts/ui/main_menu.gd`
- Criar: `corrida-caldo-de-cana/scenes/ui/hud.tscn` + `scripts/ui/hud.gd`
- Criar: `corrida-caldo-de-cana/scenes/ui/victory_screen.tscn` + `scripts/ui/victory_screen.gd`

**Passos:**
- [ ] `hud.tscn` (`CanvasLayer`): 5 ícones de Copo de Caldo de Cana (cheio/vazio ligados a `GameManager.health_changed`), Label de Fase + Horário (`11h35`..`12h00`), Label de Pontuação, barra/timer de `Bandeja Extra` quando ativa e barra de vida do Boss (visível apenas na Fase 4 após entrar na arena).
- [ ] `main_menu.tscn`: Título, botões **Jogar** e **Sair**, resumo rápido dos controles.
- [ ] `victory_screen.tscn`: Cena da moenda de cana ligada, pontuação total, botão **Jogar Novamente** e **Menu**.
- [ ] **Verificação:** Fluxo completo Menu -> Fase 1 -> HUD atualiza vida/pontos/power-up -> Vitória -> Reiniciar.

---

### Tarefa 7: Blockout Jogável das 4 Fases (Base de Level Design)

**Arquivos:**
- Criar: `corrida-caldo-de-cana/scenes/levels/fase_01_rua.tscn`
- Criar: `corrida-caldo-de-cana/scenes/levels/fase_02_avenida.tscn`
- Criar: `corrida-caldo-de-cana/scenes/levels/fase_03_feira.tscn`
- Criar: `corrida-caldo-de-cana/scenes/levels/fase_04_pastelaria.tscn`

**Passos:**
- [ ] Estruturar cada fase com hierarquia limpa para o Level Designer:
  - `TileMapLayer_Terrain` (`64x64`, `tileset_cidade.tres`)
  - `Environment/` (carros, plataformas `one_way`, poças, `level_exit`)
  - `Checkpoints/` (`checkpoint_orelhao`)
  - `Enemies/`
  - `Items/`
  - `Player` + `HUD`
- [ ] Montar o blockout inicial seguindo os comprimentos, encontros e ritmos da Seção 5 do `PRD.md`, incluindo gatilho de travamento de câmera na Arena (`1280x720`) da Fase 4 com 2–3 plataformas `one_way`.
- [ ] **Verificação:** Jogar do início da Fase 1 até derrotar o Boss na Fase 4 sem erros no console da Godot.

---

### Tarefa 8: Pacote de Assets via Google Colab (Opcional em Paralelo / Pós-Greybox)

**Arquivos:**
- Usar: `tools/colab_asset_generator.py`

**Passos:**
- [ ] Subir/executar `tools/colab_asset_generator.py` no Google Colab (GPU T4/L4) para gerar `assets_pack.zip`.
- [ ] Descompactar em `corrida-caldo-de-cana/assets/` e reimportar na Godot.
- [ ] Conferir que nenhum sprite deslocou colisões ou ficou com fundo branco/recortado em tiles.
