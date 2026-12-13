<div align="center">

<img src="images/hero-pt.png" alt="Smart Saver 4.0 — Economize a cota do Claude Code sem perder qualidade" width="100%">

[English](../README.md) · [Español](README.es.md) · **Português** · [繁體中文](README.zh-TW.md)

![Versão](https://img.shields.io/badge/versão-4.0-66e3c3?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-D97757?style=for-the-badge)
![Local](https://img.shields.io/badge/dados-100%25%20locais-102b3e?style=for-the-badge)
![Plataformas](https://img.shields.io/badge/Windows%20·%20Linux%20·%20WSL-compatível-0b1e2c?style=for-the-badge)
![Licença](https://img.shields.io/badge/licença-MIT-green?style=for-the-badge)

### Veja seus limites ao vivo. Gaste tokens com intenção. Mantenha a qualidade onde importa.

</div>

---

## Sumário

1. [O que é o Smart Saver?](#-o-que-é-o-smart-saver)
2. [Recursos](#-recursos)
3. [Como funciona](#-como-funciona)
4. [Instalação](#-instalação)
5. [Uso diário](#-uso-diário)
6. [Monitor de terminal](#-monitor-de-terminal)
7. [Painel web](#-painel-web)
8. [Meça a economia você mesmo](#-meça-a-economia-você-mesmo)
9. [Versões e recuperação](#-versões-e-recuperação)
10. [Configuração](#-configuração)
11. [Privacidade e limites honestos](#-privacidade-e-limites-honestos)
12. [Problemas e desinstalação](#-problemas-e-desinstalação)
13. [Perguntas frequentes](#-perguntas-frequentes)

---

## 💡 O que é o Smart Saver?

O **Smart Saver** é uma skill com hooks para o **Claude Code** que monitora em tempo real seus limites de **sessão de 5 horas** e **semana de 7 dias**, e ajusta suavemente a forma como o Claude trabalha para que a cota dure mais — sem cortar em tarefas críticas.

- 📊 Uma **barra de status** mostra cota, contexto e orçamento do dia a cada turno.
- 🤖 O **modo auto** passa por `normal → eco → intensivo → reserva` conforme o uso aumenta.
- 🛡️ **Proteção de qualidade**: se a mensagem fala de autenticação, pagamentos, migrações, segurança ou produção, todo corte é desativado.
- 🖥️ **Monitor de terminal** e **painel web privado** com histórico, exportações e recuperação.
- 🔒 **Tudo fica na sua máquina.** Sem telemetria nem servidores externos.

> A interface da ferramenta (barra, terminal e painel) está em espanhol. Este guia explica cada tela.

---

## ✨ Recursos

| | Recurso | O que faz |
|---|---|---|
| 📈 | **Barra de limites ao vivo** | `5h 38% · 7d 57% · Ctx 24%` com barras coloridas, minutos até o reinício e orçamento de 24 h |
| ⚙️ | **Modo auto** | Aumenta a economia conforme uso, ritmo (`!ritmo`) e previsão linear de esgotamento |
| 🛡️ | **Proteção de qualidade** | Detecta tarefas sensíveis por palavras-chave e pede ao Claude verificação completa |
| 🗜️ | **Compressão do Bash** | Agrupa linhas idênticas consecutivas (`[x40] linha`) quando economiza >256 caracteres e não há erros |
| 🔁 | **Avisos de releitura e loops** | Hashes SHA‑256 de arquivos de até 2 MB avisam quando o Claude relê conteúdo sem mudanças ou repete ferramentas |
| ⏸️ | **Retomar após interrupções** | Notas com `/saver save` + histórico com `/saver resume`; detecta trabalho interrompido sem evento `Stop` |
| 🗂️ | **Versões locais (opcional)** | Cópias dos arquivos antes/depois de `Edit`/`Write`, extração verificada com SHA‑256 |
| 🔐 | **Exportação criptografada** | Arquivo AES‑GCM das versões salvas para guardar fora da máquina |
| 📤 | **Exportações** | CSV, Excel e PDF imprimível pelo painel |
| 🧪 | **Testes A/B** | Compare `turbo` vs `auto` na mesma tarefa: tokens, segundos e aprovado/falhou |

---

## 🔄 Como funciona

<img src="images/flow-pt.png" alt="Como funciona o Smart Saver" width="100%">

```mermaid
flowchart LR
    A[Claude Code] -- JSON da barra --> B(saver.py status)
    B --> C[(local.db<br/>SQLite)]
    A -->|"hooks: UserPromptSubmit<br/>PreToolUse · PostToolUse · Stop"| D(saver.py hook)
    D --> C
    C --> E{Nível}
    E -->|"normal / eco / intensivo / reserva"| F[Orientação curta injetada<br/>no contexto do Claude]
    E -->|"tarefa crítica"| G[Verificação completa,<br/>sem cortes]
    C --> H["/saver · Terminal · Painel web"]
```

<img src="images/modes-pt.png" alt="Níveis do modo auto" width="100%">

| Modo | Quando usar |
|---|---|
| `auto` *(padrão)* | O Smart Saver escolhe o nível pela sua cota e ritmo |
| `eco` | Sempre respostas curtas e exploração enxuta |
| `turbo` | Suspende otimizações e avisos de repetição — para trabalho crítico |
| `off` | Pausa o registro e a barra neste diretório |

---

## 📦 Instalação

**Requisitos:** Python 3.10+ e Claude Code. No Windows: o lançador `py` e o Git Bash como shell do Claude Code. O WSL tem instalação própria.

### Windows

1. Baixe o repositório (**Code → Download ZIP**) ou o ZIP da release e **extraia tudo**.
2. Feche o Claude Code.
3. Clique duas vezes em **`SmartSaver/Instalar.cmd`**. Não precisa de administrador.
4. Reinicie o Claude Code, confira `/hooks` e execute **`Diagnostico.cmd`**: todas as linhas devem mostrar `OK`.

### Linux / WSL / macOS

```bash
git clone https://github.com/jorgevb27/claude-smart-saver.git
cd claude-smart-saver/SmartSaver
python3 install.py
python3 doctor.py      # diagnóstico
```

> **Já tem uma barra de status própria?** O instalador para, para protegê-la. Para substituí-la (com cópia): `py -3 install.py --replace-bar`.
> **Vindo da 1.0–3.0?** Execute antes o `Desinstalar.cmd` do pacote antigo; o histórico é mantido.

**Opcional** (Excel e criptografia):

```bash
python3 -m pip install -r SmartSaver/opcionales.txt
```

As configurações ficam em `~/.claude` (ou `CLAUDE_CONFIG_DIR`) e o app é copiado para `~/.claude/smart-saver/`.

---

## 🚀 Uso diário

Depois de instalar, você verá isto abaixo do prompt a cada turno:

```text
5h 38% ███░░░░░░  7d 57% █████░░░░  Ctx 24% ██░░░░░░░
Saver · eco · 135 min · 24h ≤10.8 pp
```

`5h` uso da sessão · `7d` uso semanal · `Ctx` janela de contexto · nível atual · minutos até o reinício da sessão · **orçamento**: pontos percentuais semanais que você pode gastar nas próximas 24 h mantendo 10 pontos de reserva.

### Comandos `/saver`

| Comando | Ação |
|---|---|
| `/saver` ou `/saver report` | Relatório completo: limites, reinícios, modelos, tokens e atividade diária |
| `/saver dashboard` | Painel de terminal dentro do chat |
| `/saver auto` · `eco` · `turbo` · `off` | Muda o modo **do diretório atual** |
| `/saver save "nota"` | Salva um ponto de controle (letras, números e espaços) |
| `/saver resume` | Mostra sua última nota e ações recentes após queda de energia ou fechamento |
| `/saver panel` | Gera um relatório HTML estático |

> 💡 Os comandos `/saver` passam pelo Claude e consomem um pouco de cota. Para consultar de graça, rode o script direto:
> ```powershell
> $s = "$HOME\.claude\smart-saver\saver.py"; py -3 $s report
> ```
> ```bash
> python3 ~/.claude/smart-saver/saver.py report
> ```

---

## 🖥️ Monitor de terminal

Clique duas vezes em **`Terminal.cmd`**, escolha a pasta do projeto e tenha um monitor ao vivo (atualiza a cada 2 s, precisa de ≥ 58×29).
No Linux: `python3 ~/.claude/smart-saver/saver.py tui` a partir da pasta do projeto.

<div align="center"><img src="images/terminal.png" alt="Monitor de terminal" width="640"></div>

| Tecla | Tela |
|---|---|
| `1` | Resumo — limites e tokens diários |
| `2` | Histórico e testes |
| `3` | Ajustes — `M` troca o modo, `J/K` move, `Espaço` liga/desliga |
| `4` | Cópias — `E` extrai uma cópia verificada |
| `5` | Ajuda · `Q` sair |

---

## 🌐 Painel web

Clique duas vezes em **`Panel.cmd`** e escolha a pasta onde você inicia o Claude Code. Linux/WSL: `python3 ~/.claude/smart-saver/saver.py web`.
O servidor escuta **apenas em `127.0.0.1:8787`** atrás de uma URL secreta aleatória (`SAVER_PORT` muda a porta, `Ctrl+C` para). Não compartilhe essa URL.

| Resumo | Configuração |
|---|---|
| <img src="images/panel-resumen.png" alt="Resumo"> | <img src="images/panel-config.png" alt="Configuração"> |

| Consumo e exportação | Comparar modos | Recuperar versões |
|---|---|---|
| <img src="images/panel-consumo.png" alt="Consumo"> | <img src="images/panel-comparar.png" alt="Comparar"> | <img src="images/panel-recuperar.png" alt="Recuperar"> |

Abas: **Resumen** (resumo) · **Consumo** (CSV/Excel/PDF) · **Comparar** · **Recuperar** · **Auditoría** (auditoria) · **Configuración** (chaves por projeto). Notificações de desktop em ≥ 90 % exigem permissão do navegador e o painel aberto.

---

## 🧪 Meça a economia você mesmo

O Smart Saver não promete um número mágico: ele deixa você **medir**.

```powershell
py -3 $s turbo          # 1. modo base, sessão nova, espere a primeira leitura da barra
py -3 $s bench start    # 2. inicie o teste
# 3. faça uma tarefa e seus testes no Claude Code
py -3 $s bench pass     # 4. ou: bench fail
# 5. repita com auto, mesmo modelo, arquivos e tarefa, em uma sessão nova
```

Os resultados aparecem na aba **Comparar**. Evite sessões simultâneas e trocas de modo durante o teste. Testes não provam causalidade.

---

## 🗂️ Versões e recuperação

Desligado por padrão. Ative **"Guardar versiones locales…"** por projeto em Configuração.

- Salva arquivos compatíveis ≤ 1 MiB em `Edit`/`Write` (antes e depois), máximo de 200 por projeto, retenção de 30 dias.
- Ignora pastas ocultas, dependências e nomes sensíveis; filtra padrões comuns de segredos (sem garantia).
- **Recuperar**: painel → *Recuperar* → *Extraer*, ou `py -3 $s versions` e `py -3 $s restore ID`. Uma cópia `.txt` verificada com SHA‑256 é escrita em `smart-saver/recuperados` — compare antes de usar.
- **Criptografar**: `py -3 $s encrypt` → arquivo AES‑GCM. `py -3 $s decrypt CAMINHO` extrai. Sem a chave, não há recuperação.

> ⚠️ As versões ficam em SQLite local **sem criptografia**. Não substitui o Git nem backups reais.

---

## ⚙️ Configuração

`~/.claude/smart-saver/config.json`:

```json
{"mode": "auto", "reserve": 10, "eco": 31, "intense": 71, "days": 30}
```

| Chave | Significado |
|---|---|
| `mode` | Modo padrão para diretórios novos |
| `reserve` | Pontos de reserva (o nível `reserva` começa em `100 - reserve`) |
| `eco` / `intense` | Limiares (%) — devem cumprir `0 < eco < intense < 100 - reserve` |
| `days` | Dias de histórico mantidos |

Chaves por projeto (painel ou tela 3 do terminal): proteção de qualidade, previsão, compressão do Bash, versões locais, detecção de loops, cache SHA‑256 e alertas.

---

## 🔒 Privacidade e limites honestos

- ✅ Métricas, notas, caminhos e amostras ficam **no seu computador**. Os projetos são guardados como hashes curtos.
- ✅ O painel web escuta só em localhost e exige um token secreto.
- ❌ **Não** envia WhatsApp/Telegram, não troca o modelo, não gerencia permissões nem garante restauração completa.
- ℹ️ Os totais de tokens são incrementos observados de entrada/saída, **não faturamento**. A economia é estimada como caracteres ÷ 4.
- ℹ️ A proteção de qualidade usa palavras-chave e pode falhar. Em tarefas críticas, use `turbo` e revise os testes.
- ℹ️ `s/d` significa "sem dados": ausente, expirado ou com mais de 15 minutos.

---

## 🩺 Problemas e desinstalação

| Problema | Solução |
|---|---|
| A barra mostra `Saver s/d` | Espere a primeira resposta da sessão; confira `/usage`; execute `Diagnostico.cmd` |
| `VER` no diagnóstico | Verificação pendente: a linha indica o que conferir |
| Arquivos danificados | `py -3 doctor.py --repair` repõe 5 arquivos do app a partir do pacote (com cópia dos alterados) |
| Porta 8787 ocupada | `SAVER_PORT=8790` |

**Desinstalar:** `Desinstalar.cmd` (ou `python3 install.py --uninstall`). Remove hooks, barra e skill e **mantém seus dados locais**. Para apagar o histórico, exclua `~/.claude/smart-saver` depois de salvar o que precisar.

---

## ❓ Perguntas frequentes

<details><summary><b>Reduz o que eu pago?</b></summary>
Ajuda o Claude a usar menos tokens por tarefa para que os limites do seu plano durem mais. Não muda preços, e não há equivalência fixa entre tokens economizados e cota.
</details>

<details><summary><b>O Claude vai trabalhar pior?</b></summary>
A orientação preserva erros, testes e revisões críticas. Tarefas sensíveis desativam o corte. Se quiser zero intervenção, use <code>/saver turbo</code> ou <code>off</code>.
</details>

<details><summary><b>Funciona com várias contas?</b></summary>
Use um perfil (<code>CLAUDE_CONFIG_DIR</code>) por conta.
</details>

<details><summary><b>Posso rodar os testes?</b></summary>
<code>python3 test.py</code> e <code>python3 test3.py</code> usam perfis temporários — nunca sua conta real do Claude.
</details>

---

<div align="center">

Feito com 💚 para a comunidade do Claude Code · Se ajudou, deixe uma ⭐ · [Licença MIT](../LICENSE)

</div>
