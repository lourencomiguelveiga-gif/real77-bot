import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import asyncio
import discord
from discord import app_commands
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont

# COLOCA O TEU TOKEN AQUI DENTRO DAS ASPAS:
DISCORD_TOKEN = "766769034364059700"

COR_PRETO = 0x0B0B0F

# ==========================================================
# 1. GERADOR DE BANNERS HD PRETO & PRATA
# ==========================================================
def _carregar_fontes():
    try:
        return (
            ImageFont.truetype("segoeuib.ttf", 22),
            ImageFont.truetype("segoeuib.ttf", 40),
            ImageFont.truetype("segoeui.ttf", 22),
        )
    except Exception:
        f = ImageFont.load_default()
        return f, f, f

async def criar_banner_membro(member: discord.Member, tipo: str = "entrada") -> discord.File:
    W, H = 900, 300
    cor_borda = (225, 228, 235) if tipo == "entrada" else (130, 135, 145)
    cor_destaque = (22, 22, 28) if tipo == "entrada" else (28, 18, 22)
    titulo = "BEM-VINDO AO 7 DOUBLE SEVEN 7" if tipo == "entrada" else "SAIU DO 7 DOUBLE SEVEN 7"
    subtitulo = f"Membro #{member.guild.member_count} • Liga das Tropas PvP" if tipo == "entrada" else f"Restam {member.guild.member_count} guerreiros no clã"

    img = Image.new("RGBA", (W, H), (8, 8, 11, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, H], fill=(10, 10, 14))
    draw.polygon([(0, 0), (350, 0), (230, H), (0, H)], fill=cor_destaque)
    draw.rectangle([10, 10, W - 10, H - 10], outline=cor_borda, width=3)
    draw.rectangle([20, 20, W - 20, H - 20], outline=(255, 255, 255, 35), width=1)

    try:
        avatar_bytes = await member.display_avatar.replace(size=256).read()
        avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA").resize((170, 170))
    except Exception:
        avatar = Image.new("RGBA", (170, 170), (35, 35, 42, 255))

    mask = Image.new("L", (170, 170), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 170, 170), fill=255)
    draw.ellipse((58, 58, 242, 242), fill=cor_borda)
    img.paste(avatar, (65, 65), mask)

    font_tag, font_nome, font_sub = _carregar_fontes()
    draw.text((285, 68), titulo, font=font_tag, fill=(190, 195, 210))
    draw.text((285, 112), member.display_name[:20], font=font_nome, fill=(255, 255, 255))
    draw.line([(285, 172), (840, 172)], fill=(90, 95, 110), width=2)
    draw.text((285, 190), subtitulo, font=font_sub, fill=(210, 215, 225))
    draw.text((285, 228), "7 DOUBLE SEVEN 7 • REAL 77 SYSTEM", font=font_tag, fill=(130, 135, 150))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return discord.File(fp=buf, filename=f"{tipo}_{member.id}.png")

def criar_banner_painel(titulo_principal: str, subtitulo: str, tag_topo: str, nome_ficheiro: str) -> discord.File:
    W, H = 900, 250
    img = Image.new("RGBA", (W, H), (8, 8, 11, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, H], fill=(10, 10, 14))
    draw.polygon([(0, 0), (260, 0), (140, H), (0, H)], fill=(22, 22, 28))
    draw.polygon([(W - 220, 0), (W, 0), (W, H), (W - 110, H)], fill=(18, 18, 24))
    draw.rectangle([8, 8, W - 8, H - 8], outline=(210, 215, 225), width=2)
    draw.rectangle([18, 18, W - 18, H - 18], outline=(255, 255, 255, 30), width=1)

    font_tag, font_titulo, font_sub = _carregar_fontes()
    draw.text((60, 48), tag_topo, font=font_tag, fill=(170, 175, 190))
    draw.text((60, 92), titulo_principal, font=font_titulo, fill=(255, 255, 255))
    draw.line([(60, 152), (840, 152)], fill=(80, 85, 100), width=2)
    draw.text((60, 172), subtitulo, font=font_sub, fill=(200, 205, 215))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return discord.File(fp=buf, filename=nome_ficheiro)

# ==========================================================
# 2. CARGOS HIERÁRQUICOS (DO MAIS ALTO PARA O MAIS BAIXO)
# ==========================================================
CARGOS_77 = [
    ("👑・Fundador 77", 0xFFFFFF, True),
    ("real double7 🍁", 0xE74C3C, True),
    ("🔱・Dono / CEO 77", 0xF1C40F, True),
    ("⚔️・Líder Supremo 77", 0xE5E7EB, True),
    ("🛡️・Vice-Líder 77", 0xD1D5DB, True),
    ("🔥・Marechal de Guerra", 0xE74C3C, True),
    ("⚖️・Conselho 77", 0x9CA3AF, True),
    ("💎・Comandante Elite 77", 0xA855F7, True),
    ("⚡・Tropa Elite 77", 0x8B5CF6, True),
    ("🔮・Guardião da Elite", 0x7C3AED, True),
    ("🩸・Ceifador Elite", 0x9333EA, False),
    ("🏆・Campeão Liga Lendária", 0xFBBF24, True),
    ("🥇・Campeão Liga Ouro", 0xF59E0B, False),
    ("🥈・Guerreiro Liga Prata", 0xCBD5E1, False),
    ("🥉・Combatente Liga Bronze", 0xD97706, False),
    ("💥・MVP de Guerra", 0xF43F5E, False),
    ("💀・Exterminador PvP", 0xEF4444, False),
    ("🗡️・Duelista Mestre X1", 0xFB7185, False),
    ("🎯・Estrategista 77", 0x0284C7, False),
    ("🏹・Atirador de Elite", 0x10B981, False),
    ("🪓・Linha da Frente", 0x6B7280, False),
    ("🧪・Suporte Tático", 0x14B8A6, False),
    ("💣・Demolidor", 0xB91C1C, False),
    ("🦅・Batedor / Flanco", 0x06B6D4, False),
    ("🛠️・Administrador 77", 0x3B82F6, True),
    ("🔰・Moderador 77", 0x2563EB, False),
    ("📢・Chefe de Recrutamento", 0x6366F1, False),
    ("📋・Recrutador 77", 0x818CF8, False),
    ("🎥・Criador / Streamer 77", 0x9146FF, False),
    ("💠・Booster 77", 0xF472B6, False),
    ("🎖️・Veterano 77", 0x16A085, False),
    ("⭐・Membro Ativo", 0x27AE60, False),
    ("✅・Membro Verificado", 0x34495E, False),
    ("🤝・Aliado / Parceiro", 0x0EA5E9, False),
    ("gg/double7 🍁", 0x2ECC71, True),
    ("🌱・Recruta em Teste", 0x95A5A6, False),
    ("⚠️・Advertência", 0x4B5563, False),
]

TAGS_CARGO_SET = {
    "real double7 🍁": "[REAL.77]",
    "gg/double7 🍁": "[77]",
    "🌱・Recruta em Teste": "[REC.77]",
    "✅・Membro Verificado": "[77]",
    "⭐・Membro Ativo": "[77.ATV]",
    "🏹・Atirador de Elite": "[77.SNIPER]",
    "🪓・Linha da Frente": "[77.FRENTE]",
    "🧪・Suporte Tático": "[77.SUP]",
    "⚡・Tropa Elite 77": "[ELITE.77]",
    "💎・Comandante Elite 77": "[CMD.77]",
    "🤝・Aliado / Parceiro": "[ALIADO]",
}
# ==========================================================
# 3. SISTEMA DE PEDIR SET (NICK: [TAG] Nome • ID)
# ==========================================================
class ModalNomeID77(discord.ui.Modal, title="📋 Registro — 7 Double Seven 7"):
    nome_input = discord.ui.TextInput(label="Teu Nome / Nick na Liga das Tropas", placeholder="Ex: Tio Rico", required=True, max_length=20)
    id_input = discord.ui.TextInput(label="Teu ID no Jogo", placeholder="Ex: 3086", required=True, max_length=10)

    def __init__(self, recrutador_id: int, cargo_nome: str):
        super().__init__()
        self.recrutador_id = recrutador_id
        self.cargo_nome = cargo_nome

    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        recrutador = guild.get_member(self.recrutador_id)
        nome_jogador = self.nome_input.value.strip()
        id_jogador = self.id_input.value.strip()
        tag = TAGS_CARGO_SET.get(self.cargo_nome, "[77]")
        nick_preview = f"{tag} {nome_jogador} • {id_jogador}"[:32]

        canal_aprovacao = discord.utils.get(guild.text_channels, name="⚫・aprovar-set")
        if not canal_aprovacao:
            canal_aprovacao = await guild.create_text_channel(name="⚫・aprovar-set")

        embed = discord.Embed(
            title="📥 NOVA SOLICITAÇÃO DE SET • 7 DOUBLE SEVEN 7",
            description=(
                f"> 👤 **Jogador:** {interaction.user.mention} (`{interaction.user.id}`)\n"
                f"> 🏷️ **Nome:** `{nome_jogador}`\n"
                f"> 🆔 **ID:** `{id_jogador}`\n"
                f"> ✨ **Novo Nick:** `{nick_preview}`\n"
                f"> 🎖️ **Cargo:** `{self.cargo_nome}`\n"
                f"> 📋 **Recrutador:** {recrutador.mention if recrutador else 'Liderança 77'}"
            ),
            color=COR_PRETO
        )
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        embed.set_footer(text="7 Double Seven 7 • Aprovação de Set")

        view_aprov = ViewAprovarSet77(interaction.user.id, nome_jogador, id_jogador, self.cargo_nome)
        await canal_aprovacao.send(embed=embed, view=view_aprov)
        await interaction.response.send_message(
            f"✅ **Solicitação enviada!** Assim que for aprovada, o teu nick ficará **`{nick_preview}`**.",
            ephemeral=True
        )

cclass ViewAprovarSet77(discord.ui.View):
    def __init__(self, user_id: int = 0, nome: str = "", id_jogo: str = "", cargo_nome: str = ""):
        super().__init__(timeout=None)
        self.user_id = user_id
        self.nome = nome
        self.id_jogo = id_jogo
        self.cargo_nome = cargo_nome

    def _extrair_dados(self, message: discord.Message):
        if self.user_id and self.cargo_nome:
            return self.user_id, self.nome, self.id_jogo, self.cargo_nome
        desc = message.embeds[0].description if message.embeds else ""
        uid, nome, id_j, cargo = 0, "", "", ""
        for linha in desc.splitlines():
            if "Jogador:" in linha and "`" in linha:
                uid = int(linha.split("`")[1])
            elif "Nome:" in linha and "`" in linha:
                nome = linha.split("`")[1]
            elif "ID:" in linha and "`" in linha:
                id_j = linha.split("`")[1]
            elif "Cargo:" in linha and "`" in linha:
                cargo = linha.split("`")[1]
        return uid, nome, id_j, cargo

    @discord.ui.button(label="✅ Aprovar Set", style=discord.ButtonStyle.success, custom_id="r77_aprovar_set")
    async def aprovar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        uid, nome, id_jogo, cargo_nome = self._extrair_dados(interaction.message)
        membro = interaction.guild.get_member(uid)
        if not membro:
            await interaction.followup.send("❌ Membro não encontrado (ativa o **SERVER MEMBERS INTENT** no portal do bot).", ephemeral=True)
            return

        role = discord.utils.get(interaction.guild.roles, name=cargo_nome)
        if role:
            try:
                await membro.add_roles(role)
            except Exception:
                pass

        cargo_recruta = discord.utils.get(interaction.guild.roles, name="🌱・Recruta em Teste")
        if cargo_recruta and cargo_nome != "🌱・Recruta em Teste" and cargo_recruta in membro.roles:
            try:
                await membro.remove_roles(cargo_recruta)
            except Exception:
                pass

        tag = TAGS_CARGO_SET.get(cargo_nome, "[77]")
        novo_nick = f"{tag} {nome} • {id_jogo}"[:32]
        aviso_nick = f"Nick alterado para **`{novo_nick}`**"

        try:
            await membro.edit(nick=novo_nick)
        except discord.Forbidden:
            aviso_nick = f"⚠️ Cargo do jogador acima do bot — copia o nick manualmente: `{novo_nick}`"
        except Exception:
            aviso_nick = f"⚠️ Não foi possível alterar o nick automaticamente (`{novo_nick}`)."

        embed_ok = interaction.message.embeds[0]
        embed_ok.color = 0x2ECC71
        embed_ok.title = "✅ SET APROVADO • 7 DOUBLE SEVEN 7"
        embed_ok.add_field(name="Aprovado por", value=interaction.user.mention, inline=False)
        await interaction.message.edit(embed=embed_ok, view=None)
        await interaction.followup.send(f"✅ Set aprovado para {membro.mention}!\n{aviso_nick}", ephemeral=True)

    @discord.ui.button(label="❌ Recusar Set", style=discord.ButtonStyle.danger, custom_id="r77_recusar_set")
    async def recusar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        embed_no = interaction.message.embeds[0]
        embed_no.color = 0xE74C3C
        embed_no.title = "❌ SET RECUSADO • 7 DOUBLE SEVEN 7"
        embed_no.add_field(name="Recusado por", value=interaction.user.mention, inline=False)
        await interaction.message.edit(embed=embed_no, view=None)
        await interaction.followup.send("❌ Solicitação recusada.", ephemeral=True)
class SelectRecrutador(discord.ui.Select):
    def __init__(self, recrutadores: list[discord.Member]):
        options = [
            discord.SelectOption(label=m.display_name[:50], value=str(m.id), description=f"Recrutador • {m.name}")
            for m in recrutadores[:25]
        ]
        if not options:
            options = [discord.SelectOption(label="Liderança 77 (Padrão)", value="0", description="Aprovação pela liderança")]
        super().__init__(placeholder="Selecione o recrutador", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        self.view.recrutador_id = int(self.values[0])
        await self.view.atualizar_embed(interaction)

class SelectCargoSet(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label=cargo, value=cargo, description=f"Tag no nome: {tag}")
            for cargo, tag in TAGS_CARGO_SET.items()
        ]
        super().__init__(placeholder="Selecione o cargo", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        self.view.cargo_nome = self.values[0]
        await self.view.atualizar_embed(interaction)

class ViewConfigurarSet77(discord.ui.View):
    def __init__(self, recrutadores: list[discord.Member]):
        super().__init__(timeout=300)
        self.recrutador_id = None
        self.cargo_nome = None
        self.add_item(SelectRecrutador(recrutadores))
        self.add_item(SelectCargoSet())

    async def atualizar_embed(self, interaction: discord.Interaction):
        rec_txt = f"<@{self.recrutador_id}>" if self.recrutador_id else "Não selecionado"
        if self.recrutador_id == 0:
            rec_txt = "Liderança 77"
        tag_preview = TAGS_CARGO_SET.get(self.cargo_nome, "[77]") if self.cargo_nome else "[77]"
        cargo_txt = f"`{self.cargo_nome}` → `{tag_preview} Nome • ID`" if self.cargo_nome else "Não selecionado"

        embed = discord.Embed(
            title="📋 NOVO REGISTRO — 7 DOUBLE SEVEN 7",
            description=(
                "Complete as etapas abaixo:\n\n"
                f"> 👤 **Recrutador:** {rec_txt}\n"
                f"> 🎖️ **Cargo:** {cargo_txt}\n\n"
                "Depois de preencher as duas opções, clique em **Preencher Nome e ID**."
            ),
            color=COR_PRETO
        )
        embed.set_footer(text="7 Double Seven 7 • Sistema de Registro")
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="✍️ Preencher Nome e ID", style=discord.ButtonStyle.secondary, row=2)
    async def abrir_modal(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.recrutador_id is None or not self.cargo_nome:
            await interaction.response.send_message("⚠️ Seleciona primeiro o **Recrutador** e o **Cargo** nos menus acima!", ephemeral=True)
            return
        await interaction.response.send_modal(ModalNomeID77(self.recrutador_id, self.cargo_nome))

class ViewPainelSet77(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    def obter_recrutadores(self, guild: discord.Guild) -> list[discord.Member]:
        cargos_rec = {
            "real double7 🍁", "📋・Recrutador 77", "📢・Chefe de Recrutamento",
            "👑・Fundador 77", "🔱・Dono / CEO 77", "⚔️・Líder Supremo 77",
            "🛡️・Vice-Líder 77", "💎・Comandante Elite 77"
        }
        return [m for m in guild.members if not m.bot and any(r.name in cargos_rec for r in m.roles)]

    @discord.ui.button(label="📝 Solicitar Set", style=discord.ButtonStyle.secondary, custom_id="r77_solicitar_set")
    async def solicitar_set(self, interaction: discord.Interaction, button: discord.ui.Button):
        recs = self.obter_recrutadores(interaction.guild)
        embed = discord.Embed(
            title="📋 NOVO REGISTRO — 7 DOUBLE SEVEN 7",
            description=(
                "Complete as etapas abaixo:\n\n"
                "> 👤 **Recrutador:** Não selecionado\n"
                "> 🎖️ **Cargo:** Não selecionado\n\n"
                "Depois de preencher as duas opções, clique em **Preencher Nome e ID**."
            ),
            color=COR_PRETO
        )
        embed.set_footer(text="7 Double Seven 7 • Sistema de Registro")
        await interaction.response.send_message(embed=embed, view=ViewConfigurarSet77(recs), ephemeral=True)

    @discord.ui.button(label="🛠️ Corrigir Set", style=discord.ButtonStyle.secondary, custom_id="r77_corrigir_set")
    async def corrigir_set(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.solicitar_set.callback(interaction, button)
# ==========================================================
# 4. SISTEMA DE TICKETS COMPLETO (CLÃ & PVP + STAFF)
# ==========================================================
class ModalTrocarNomeTicket(discord.ui.Modal, title="📝 Trocar Nome do Canal"):
    novo_nome = discord.ui.TextInput(label="Novo nome do ticket", placeholder="Ex: guerra-cla-3086", required=True, max_length=30)

    async def on_submit(self, interaction: discord.Interaction):
        nome_limpo = self.novo_nome.value.strip().lower().replace(" ", "-")
        await interaction.channel.edit(name=f"⚫・{nome_limpo}")
        await interaction.response.send_message(f"✅ Nome do canal alterado para **⚫・{nome_limpo}**!", ephemeral=True)

class ModalObsInternaTicket(discord.ui.Modal, title="📋 Observação Interna (Staff)"):
    obs_texto = discord.ui.TextInput(label="Observação da Staff", style=discord.TextStyle.paragraph, placeholder="Escreve a nota interna...", required=True, max_length=500)

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📋 OBSERVAÇÃO INTERNA • STAFF 77",
            description=f"```\n{self.obs_texto.value}\n```\nRegistrado por {interaction.user.mention}",
            color=COR_PRETO
        )
        await interaction.response.send_message(embed=embed)

class ModalMembroTicket(discord.ui.Modal):
    user_id_input = discord.ui.TextInput(label="ID do Membro no Discord", placeholder="Ex: 766769034364059700", required=True, max_length=25)

    def __init__(self, adicionar: bool = True):
        super().__init__(title="➕ Adicionar Membro" if adicionar else "➖ Remover Membro")
        self.adicionar = adicionar

    async def on_submit(self, interaction: discord.Interaction):
        try:
            membro = interaction.guild.get_member(int(self.user_id_input.value.strip()))
        except Exception:
            membro = None
        if not membro:
            await interaction.response.send_message("❌ Membro não encontrado com esse ID.", ephemeral=True)
            return
        if self.adicionar:
            await interaction.channel.set_permissions(membro, read_messages=True, send_messages=True)
            await interaction.response.send_message(f"✅ {membro.mention} foi adicionado ao ticket!")
        else:
            await interaction.channel.set_permissions(membro, overwrite=None)
            await interaction.response.send_message(f"🚫 {membro.mention} foi removido do ticket!")

class ViewTicketUsuario(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🚪 Desejo sair ou cancelar esse ticket", style=discord.ButtonStyle.danger, custom_id="r77_tk_cancelar")
    async def cancelar_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("🔒 Ticket cancelado. A fechar canal...")
        await interaction.channel.delete()

    @discord.ui.button(label="❓ Como libero minha DM?", style=discord.ButtonStyle.secondary, custom_id="r77_tk_dm")
    async def ajuda_dm(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(
            "📩 **Como ativar mensagens diretas (DM):**\n"
            "1. Clica no nome do servidor **7 Double Seven 7** no topo esquerdo.\n"
            "2. Vai a **Definições de Privacidade**.\n"
            "3. Ativa **Mensagens Diretas** para receberes a cópia do atendimento.",
            ephemeral=True
        )

class ViewTicketStaff(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    def _eh_staff(self, member: discord.Member) -> bool:
        return member.guild_permissions.manage_channels or member.guild_permissions.administrator

    @discord.ui.button(label="🔔 Chamar Membro", style=discord.ButtonStyle.secondary, row=0, custom_id="r77_st_chamar_membro")
    async def chamar_membro(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_message("🔔 @here A equipa **7 Double Seven 7** solicita a tua resposta neste ticket!")

    @discord.ui.button(label="📣 Chamar Staff", style=discord.ButtonStyle.secondary, row=0, custom_id="r77_st_chamar_staff")
    async def chamar_staff(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("📣 Atenção liderança **7 Double Seven 7**, um atendimento aguarda verificação!")

    @discord.ui.button(label="➕ Adicionar Membro", style=discord.ButtonStyle.secondary, row=0, custom_id="r77_st_add_membro")
    async def add_membro(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_modal(ModalMembroTicket(adicionar=True))

    @discord.ui.button(label="➖ Remover Membro", style=discord.ButtonStyle.secondary, row=1, custom_id="r77_st_rem_membro")
    async def rem_membro(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_modal(ModalMembroTicket(adicionar=False))

    @discord.ui.button(label="🔄 Mover Ticket", style=discord.ButtonStyle.secondary, row=1, custom_id="r77_st_mover")
    async def mover_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        cat_admin = discord.utils.get(interaction.guild.categories, name="⸻ Administração 77 ⸻")
        if cat_admin:
            await interaction.channel.edit(category=cat_admin)
            await interaction.response.send_message("🔄 Ticket movido para **⸻ Administração 77 ⸻**!", ephemeral=True)
        else:
            await interaction.response.send_message("⚠️ Categoria de Administração não encontrada.", ephemeral=True)

    @discord.ui.button(label="📝 Trocar Nome do Canal", style=discord.ButtonStyle.secondary, row=2, custom_id="r77_st_renomear")
    async def renomear(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_modal(ModalTrocarNomeTicket())

    @discord.ui.button(label="📋 Adicionar Observação Interna", style=discord.ButtonStyle.secondary, row=2, custom_id="r77_st_obs")
    async def obs_interna(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_modal(ModalObsInternaTicket())

    @discord.ui.button(label="🎙️ Criar Call de Atendimento", style=discord.ButtonStyle.secondary, row=3, custom_id="r77_st_call")
    async def criar_call(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        call = await interaction.guild.create_voice_channel(
            name=f"⚫・Call-{interaction.channel.name[-5:]}",
            category=interaction.channel.category,
            overwrites=interaction.channel.overwrites
        )
        await interaction.response.send_message(f"🎙️ Call de atendimento criada: {call.mention}")

    @discord.ui.button(label="😊 Assumir Atendimento", style=discord.ButtonStyle.secondary, row=3, custom_id="r77_st_assumir")
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_message(f"😊 Atendimento assumido por {interaction.user.mention}!")

    @discord.ui.button(label="👋 Saudar Atendimento", style=discord.ButtonStyle.secondary, row=4, custom_id="r77_st_saudar")
    async def saudar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_message(
            f"👋 Olá! Sou **{interaction.user.display_name}** da liderança **7 Double Seven 7**. Como posso ajudar hoje?"
        )

    @discord.ui.button(label="✅ Finalizar Ticket", style=discord.ButtonStyle.success, row=4, custom_id="r77_st_finalizar")
    async def finalizar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self._eh_staff(interaction.user):
            return await interaction.response.send_message("❌ Apenas a Staff pode usar este botão.", ephemeral=True)
        await interaction.response.send_message("✅ Atendimento finalizado! A apagar canal...")
        await interaction.channel.delete()

class ViewPainelTickets(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def abrir_novo_ticket(self, interaction: discord.Interaction, prefixo: str, categoria_nome: str):
        guild = interaction.guild
        nome_canal = f"⚫・{prefixo}-{str(interaction.user.id)[-5:]}"
        existente = discord.utils.get(guild.text_channels, name=nome_canal)
        if existente:
            await interaction.response.send_message(f"⚠️ Já tens um ticket aberto em {existente.mention}!", ephemeral=True)
            return

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False, connect=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=True),
        }
        for cargo_nome in [
            "👑・Fundador 77", "real double7 🍁", "🔱・Dono / CEO 77",
            "⚔️・Líder Supremo 77", "🛡️・Vice-Líder 77", "🛠️・Administrador 77", "🔰・Moderador 77"
        ]:
            r = discord.utils.get(guild.roles, name=cargo_nome)
            if r:
                overwrites[r] = discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=True)

        cat = discord.utils.get(guild.categories, name="⸻ Suporte & Recrutamento ⸻")
        canal = await guild.create_text_channel(
            name=nome_canal,
            category=cat,
            topic=f"Ticket criado para o usuário: {interaction.user.name}",
            overwrites=overwrites
        )

        embed_topo = discord.Embed(
            title="Ticket Criado com Sucesso! 📌",
            description=(
                "**Todos os responsáveis pelo ticket já estão cientes da abertura**\n"
                f"{interaction.user.mention}, Evite chamar alguém via DM, basta aguardar alguém já irá lhe atender...\n\n"
                "**Categoria Escolhida:**\n"
                f"```text\n⚫ {categoria_nome}\n```\n"
                "Lembrando que os botões são exclusivos para staffs!\n\n"
                "`DESCREVA O MOTIVO DO CONTATO COM O MÁXIMO DE DETALHES POSSÍVEIS QUE ALGUM RESPONSÁVEL JÁ IRÁ LHE ATENDER!`"
            ),
            color=COR_PRETO
        )
        embed_topo.set_thumbnail(url=interaction.user.display_avatar.url)

        embed_dm = discord.Embed(
            description=(
                "```\n"
                "OBS: Procure manter sua DM aberta para receber uma\n"
                "cópia deste ticket e a opção de avaliar seu\n"
                "atendimento.\n"
                "```"
            ),
            color=COR_PRETO
        )

        await canal.send(embeds=[embed_topo, embed_dm], view=ViewTicketUsuario())
        await canal.send(content="-# Opções do atendimento", view=ViewTicketStaff())
        await interaction.response.send_message(f"✅ Ticket criado com sucesso: {canal.mention}", ephemeral=True)

    @discord.ui.button(label="💎 Recrutamento Elite 77", style=discord.ButtonStyle.secondary, custom_id="r77_tk_elite")
    async def btn_elite(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.abrir_novo_ticket(interaction, "recrutamento", "Recrutamento Elite 77")

    @discord.ui.button(label="⚔️ Guerra / X1 entre Clãs", style=discord.ButtonStyle.secondary, custom_id="r77_tk_guerra")
    async def btn_guerra(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.abrir_novo_ticket(interaction, "guerra-x1", "Guerra / X1 entre Clãs")

    @discord.ui.button(label="🛡️ Suporte & Denúncias", style=discord.ButtonStyle.secondary, custom_id="r77_tk_suporte")
    async def btn_suporte(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.abrir_novo_ticket(interaction, "suporte", "Suporte & Denúncias")
# ==========================================================
# 5. PAINÉIS COM BANNERS PRETOS (REGRAS, HIERARQUIA, SET E TICKETS)
# ==========================================================
def gerar_painel_regras():
    banner = criar_banner_painel(
        "REGRAS DO SERVIDOR",
        "Leia atentamente para evitar punições • 7 Double Seven 7",
        "MODERAÇÃO OFICIAL • 7 DOUBLE SEVEN 7",
        "banner_regras.png"
    )
    descricao = (
        "**REGRAS**\n"
        "Estas são as regras do servidor: ao entrar no mesmo e participar da comunidade, você concorda com todas.\n\n"
        "**1. Arquivos**\n"
        "Não nos responsabilizamos por arquivos de terceiros.\n\n"
        "**2. Comportamento**\n"
        "É do dever de todos manter o respeito com qualquer membro desta comunidade. "
        "Sendo proibido qualquer tipo de crime como: racismo, gordofobia, pedofilia e etc.\n\n"
        "**3. Arquivos maliciosos**\n"
        "É proibido qualquer tipo de arquivo contendo: pedofilia, gore, fotos ou dados de terceiros e etc.\n\n"
        "**4. Divulgação de serviços**\n"
        "É proibida a divulgação de qualquer serviço no servidor, sem o consentimento da staff.\n\n"
        "**5. Uso dos canais**\n"
        "É o dever de todos o uso correto de todos os canais, sem bagunçar ou algo do gênero.\n\n"
        "**6. Hack ou apologia**\n"
        "É estritamente proibido o uso ou apologia a hack, cheat e etc, dentro deste servidor.\n\n"
        "**7. Regra do bom senso**\n"
        "Exigimos total respeito a todos os membros e regras (mesmo que não estejam aqui citadas, regras para uma boa convivência "
        "enquadram-se nas regras de bom senso) todas cabíveis a punição, ou até ao banimento sem volta ao servidor."
    )
    embed = discord.Embed(description=descricao, color=COR_PRETO)
    embed.set_image(url="attachment://banner_regras.png")
    embed.set_footer(text="7 Double Seven 7 • Moderação Oficial")
    return embed, banner

def gerar_painel_hierarquia(guild: discord.Guild, anexar_banner: bool = True):
    banner = None
    if anexar_banner:
        banner = criar_banner_painel(
            "HIERARQUIA OFICIAL",
            "Estrutura de Comando e Membros • 7 Double Seven 7",
            "ALTO COMANDO • 7 DOUBLE SEVEN 7",
            "banner_hierarquia.png"
        )

    linhas = []
    for nome_cargo, _, _ in CARGOS_77:
        if nome_cargo == "⚠️・Advertência":
            continue
        role = discord.utils.get(guild.roles, name=nome_cargo)
        if not role:
            continue
        membros = [m.mention for m in role.members if not m.bot]
        lista_membros = ", ".join(membros) if membros else "`Vago`"
        linhas.append(f"{role.mention} **({len(membros)})**\n> {lista_membros}")

    descricao = "\n\n".join(linhas)
    if len(descricao) > 3950:
        descricao = descricao[:3940] + "\n..."

    embed = discord.Embed(
        title="👑 HIERARQUIA OFICIAL • 7 DOUBLE SEVEN 7",
        description=descricao or "Nenhum cargo configurado ainda.",
        color=COR_PRETO,
        timestamp=discord.utils.utcnow()
    )
    if anexar_banner:
        embed.set_image(url="attachment://banner_hierarquia.png")
    embed.set_footer(text="7 Double Seven 7 • Clica no botão abaixo para atualizar")
    return embed, banner

class ViewHierarquia77(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔄 Atualizar Hierarquia", style=discord.ButtonStyle.secondary, custom_id="r77_atualizar_hierarquia")
    async def atualizar_hierarquia(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed, _ = gerar_painel_hierarquia(interaction.guild, anexar_banner=False)
        if interaction.message.embeds and interaction.message.embeds[0].image:
            embed.set_image(url=interaction.message.embeds[0].image.url)
        await interaction.response.edit_message(embed=embed, view=self)
        await interaction.followup.send("✅ **Hierarquia atualizada com sucesso!**", ephemeral=True)

def gerar_painel_set():
    banner = criar_banner_painel(
        "REGISTRO • PEDIR SET",
        "Receba a sua tag oficial e cargo na Liga das Tropas",
        "SISTEMA DE IDENTIFICAÇÃO • 7 DOUBLE SEVEN 7",
        "banner_set.png"
    )
    embed = discord.Embed(
        title="👑 REGISTRO — 7 DOUBLE SEVEN 7",
        description=(
            "Bem-vindo(a) ao **Sistema Oficial de Registro** do clã **7 Double Seven 7**.\n"
            "Siga os passos abaixo para liberar o seu acesso completo:\n\u200b"
        ),
        color=COR_PRETO
    )
    embed.add_field(
        name="📋 COMO FUNCIONA",
        value=(
            "> 1️⃣ Clique em **📝 Solicitar Set** abaixo\n"
            "> 2️⃣ Selecione o **Recrutador** responsável\n"
            "> 3️⃣ Escolha o **Cargo** correspondente\n"
            "> 4️⃣ Preencha o seu **Nome** e **ID** do jogo\n\u200b"
        ),
        inline=False
    )
    embed.add_field(
        name="⚠️ ATENÇÃO",
        value="> Confira os seus dados antes de enviar. Informações falsas resultarão na recusa imediata do registro.",
        inline=False
    )
    embed.set_image(url="attachment://banner_set.png")
    embed.set_footer(text="7 DOUBLE SEVEN 7 — Disciplina • Responsabilidade • Compromisso")
    return embed, banner

def gerar_painel_tickets():
    banner = criar_banner_painel(
        "CENTRAL DE ATENDIMENTO",
        "Recrutamento Elite 77, Guerras PvP e Suporte Oficial",
        "ATENDIMENTO OFICIAL • 7 DOUBLE SEVEN 7",
        "banner_suporte.png"
    )
    embed = discord.Embed(
        title="🎫 CENTRAL DE ATENDIMENTO • 7 DOUBLE SEVEN 7",
        description=(
            "Selecione abaixo a categoria do seu atendimento:\n\n"
            "> 💎 **Recrutamento Elite 77:** Faça o seu teste para integrar a divisão Elite do clã.\n"
            "> ⚔️ **Guerra / X1 entre Clãs:** Marque confrontos, scrims ou desafios oficiais.\n"
            "> 🛡️ **Suporte & Denúncias:** Tire dúvidas, reporte infrações ou fale com a liderança."
        ),
        color=COR_PRETO
    )
    embed.set_image(url="attachment://banner_suporte.png")
    embed.set_footer(text="7 Double Seven 7 • Atendimento Oficial")
    return embed, banner
# ==========================================================
# 6. INICIALIZAÇÃO DO BOT REAL 77 + AUDITORIA & LOGS
# ==========================================================
class Real77Bot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(ViewPainelTickets())
        self.add_view(ViewTicketUsuario())
        self.add_view(ViewTicketStaff())
        self.add_view(ViewPainelSet77())
        self.add_view(ViewAprovarSet77())
        self.add_view(ViewHierarquia77())
        await self.tree.sync()


bot = Real77Bot()

async def enviar_log(guild: discord.Guild, canal_destino: str, titulo: str, descricao: str, user: discord.abc.User | None = None):
    if not guild:
        return
    canal_logs = discord.utils.get(guild.text_channels, name=canal_destino)
    if not canal_logs:
        return
    embed = discord.Embed(title=titulo, description=descricao, color=COR_PRETO, timestamp=discord.utils.utcnow())
    if user:
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.set_footer(text=f"ID: {user.id} • Real 77 Auditoria")
    else:
        embed.set_footer(text="7 Double Seven 7 • Real 77 Auditoria")
    try:
        await canal_logs.send(embed=embed)
    except Exception:
        pass

@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Game(name="7 Double Seven 7 • Liga das Tropas PvP"))
    print(f"✅ Real 77 online como {bot.user} | Pronto para o 7 Double Seven 7!")

@bot.event
async def on_member_join(member: discord.Member):
    cargo_entrada = discord.utils.get(member.guild.roles, name="gg/double7 🍁")
    if cargo_entrada:
        try:
            await member.add_roles(cargo_entrada)
        except Exception:
            pass

    canal = discord.utils.get(member.guild.text_channels, name="⚫・boas-vindas")
    if canal:
        ficheiro = await criar_banner_membro(member, "entrada")
        embed = discord.Embed(
            title="⚔️ UM NOVO GUERREIRO ENTROU NO 7 DOUBLE SEVEN 7!",
            description=(
                f"Seja muito bem-vindo(a), {member.mention}!\n\n"
                "> 📌 Leia as regras em **⚫・regras**\n"
                "> 👑 Veja o comando em **⚫・hierarquia**\n"
                "> 📝 Peça o seu Set em **⚫・pedir-set**"
            ),
            color=COR_PRETO
        )
        embed.set_image(url=f"attachment://entrada_{member.id}.png")
        embed.set_footer(text=f"Real 77 • Total de membros: {member.guild.member_count}")
        await canal.send(content=member.mention, embed=embed, file=ficheiro)

    await enviar_log(member.guild, "⚫・logs-membros", "📥 MEMBRO ENTROU", f"> 👤 **Membro:** {member.mention} (`{member.name}`)", member)

@bot.event
async def on_member_remove(member: discord.Member):
    canal = discord.utils.get(member.guild.text_channels, name="⚫・saídas")
    if canal:
        ficheiro = await criar_banner_membro(member, "saida")
        embed = discord.Embed(
            title="🚪 UM MEMBRO ABANDONOU O 7 DOUBLE SEVEN 7",
            description=f"**{member.display_name}** (`{member.name}`) saiu do servidor.",
            color=COR_PRETO
        )
        embed.set_image(url=f"attachment://saida_{member.id}.png")
        embed.set_footer(text=f"Real 77 • Membros restantes: {member.guild.member_count}")
        await canal.send(embed=embed, file=ficheiro)

    await enviar_log(member.guild, "⚫・logs-membros", "📤 MEMBRO SAIU", f"> 👤 **Membro:** **{member.display_name}** (`{member.name}`)", member)

@bot.event
async def on_message_delete(message: discord.Message):
    if not message.guild or message.author.bot:
        return
    conteudo = message.content[:900] if message.content else "[Sem texto / Apenas anexo]"
    await enviar_log(
        message.guild, "⚫・logs-mensagens", "🗑️ MENSAGEM APAGADA",
        f"> 👤 **Autor:** {message.author.mention}\n> 📍 **Canal:** {message.channel.mention}\n> 💬 **Conteúdo:**\n```text\n{conteudo}\n```",
        message.author
    )

@bot.event
async def on_message_edit(before: discord.Message, after: discord.Message):
    if not before.guild or before.author.bot or before.content == after.content:
        return
    await enviar_log(
        before.guild, "⚫・logs-mensagens", "✏️ MENSAGEM EDITADA",
        f"> 👤 **Autor:** {before.author.mention}\n> 📍 **Canal:** {before.channel.mention}\n"
        f"> 🔴 **Antes:**\n```text\n{before.content[:400]}\n```\n> 🟢 **Depois:**\n```text\n{after.content[:400]}\n```",
        before.author
    )

@bot.event
async def on_voice_state_update(member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
    if member.bot:
        return
    if not before.channel and after.channel:
        await enviar_log(member.guild, "⚫・logs-voz", "🔊 ENTROU NA CALL", f"> 👤 **Membro:** {member.mention}\n> 🎙️ **Call:** {after.channel.mention}", member)
    elif before.channel and not after.channel:
        await enviar_log(member.guild, "⚫・logs-voz", "🔇 SAIU DA CALL", f"> 👤 **Membro:** {member.mention}\n> 🎙️ **Call:** `{before.channel.name}`", member)
    elif before.channel != after.channel:
        await enviar_log(member.guild, "⚫・logs-voz", "🔄 MUDOU DE CALL", f"> 👤 **Membro:** {member.mention}\n> 📤 **De:** `{before.channel.name}`\n> 📥 **Para:** {after.channel.mention}", member)

@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    if before.nick != after.nick:
        await enviar_log(
            after.guild, "⚫・logs-membros", "🏷️ NICK ALTERADO",
            f"> 👤 **Membro:** {after.mention}\n> 🔴 **Antes:** `{before.nick or before.name}`\n> 🟢 **Depois:** `{after.nick or after.name}`",
            after
        )
    cargos_add = [r.mention for r in after.roles if r not in before.roles]
    cargos_rem = [r.mention for r in before.roles if r not in after.roles]
    if cargos_add or cargos_rem:
        det = f"> 👤 **Membro:** {after.mention}\n"
        if cargos_add:
            det += f"> ➕ **Adicionado(s):** {', '.join(cargos_add)}\n"
        if cargos_rem:
            det += f"> ➖ **Removido(s):** {', '.join(cargos_rem)}\n"
        await enviar_log(after.guild, "⚫・logs-membros", "🎖️ CARGOS ATUALIZADOS", det, after)

@bot.event
async def on_member_ban(guild: discord.Guild, user: discord.User):
    await enviar_log(guild, "⚫・logs-moderação", "🔨 MEMBRO BANIDO", f"> 👤 **Utilizador:** {user.mention} (`{user.name}`)", user)

@bot.event
async def on_member_unban(guild: discord.Guild, user: discord.User):
    await enviar_log(guild, "⚫・logs-moderação", "🔓 MEMBRO DESBANIDO", f"> 👤 **Utilizador:** {user.mention} (`{user.name}`)", user)

@bot.event
async def on_guild_channel_create(channel: discord.abc.GuildChannel):
    dest = "⚫・logs-tickets" if "ticket" in (getattr(channel, "topic", "") or "").lower() else "⚫・logs-servidor"
    await enviar_log(channel.guild, dest, "📁 CANAL CRIADO", f"> 📌 **Canal:** {channel.mention} (`{channel.name}`)")

@bot.event
async def on_guild_channel_delete(channel: discord.abc.GuildChannel):
    dest = "⚫・logs-tickets" if "ticket" in (getattr(channel, "topic", "") or "").lower() else "⚫・logs-servidor"
    await enviar_log(channel.guild, dest, "🗑️ CANAL APAGADO", f"> 📌 **Nome:** `{channel.name}`")
# ==========================================================
# 7. COMANDOS: /limpar_tudo, /configurar_tudo E /hierarquia
# ==========================================================
@bot.tree.command(name="limpar_tudo", description="Apaga todos os canais, categorias e cargos antigos antes de recriar")
@app_commands.checks.has_permissions(administrator=True)
async def limpar_tudo(interaction: discord.Interaction):
    await interaction.response.send_message("🧹 A limpar canais e cargos antigos...", ephemeral=True)
    for ch in list(interaction.guild.channels):
        if ch.id != interaction.channel.id:
            try:
                await ch.delete()
            except Exception:
                pass
    nomes_77 = {nome for nome, _, _ in CARGOS_77}
    for role in list(interaction.guild.roles):
        if role.name in nomes_77 and not role.managed:
            try:
                await role.delete()
                await asyncio.sleep(0.2)
            except Exception:
                pass
    await interaction.followup.send("✅ Limpeza concluída! Agora corre **`/configurar_tudo`**.", ephemeral=True)

@bot.tree.command(name="configurar_tudo", description="Configura TODO o servidor 7 Double Seven 7 (Cargos no topo, Canais pretos, Hierarquia e Logs)")
@app_commands.checks.has_permissions(administrator=True)
async def configurar_tudo(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild

    cargos_criados = {}
    for nome, cor, destaque in reversed(CARGOS_77):
        role = discord.utils.get(guild.roles, name=nome)
        if not role:
            role = await guild.create_role(name=nome, color=discord.Color(cor), hoist=destaque)
            await asyncio.sleep(0.25)
        cargos_criados[nome] = role

    elite_overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False, connect=False),
        guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True),
    }
    for c_elite in [
        "👑・Fundador 77", "real double7 🍁", "🔱・Dono / CEO 77", "⚔️・Líder Supremo 77",
        "🛡️・Vice-Líder 77", "🔥・Marechal de Guerra", "⚖️・Conselho 77",
        "💎・Comandante Elite 77", "⚡・Tropa Elite 77", "🔮・Guardião da Elite", "🩸・Ceifador Elite"
    ]:
        if c_elite in cargos_criados:
            elite_overwrites[cargos_criados[c_elite]] = discord.PermissionOverwrite(read_messages=True, send_messages=True, connect=True, speak=True)

    staff_overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True),
    }
    for c_staff in [
        "👑・Fundador 77", "real double7 🍁", "🔱・Dono / CEO 77", "⚔️・Líder Supremo 77",
        "🛡️・Vice-Líder 77", "🔥・Marechal de Guerra", "⚖️・Conselho 77",
        "💎・Comandante Elite 77", "🛠️・Administrador 77", "🔰・Moderador 77",
        "📢・Chefe de Recrutamento", "📋・Recrutador 77"
    ]:
        if c_staff in cargos_criados:
            staff_overwrites[cargos_criados[c_staff]] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

    estrutura = [
        ("⸻ Aeroporto ⸻", None, ["⚫・boas-vindas", "⚫・saídas"]),
        ("⸻ Informativos ⸻", None, ["⚫・avisos", "⚫・regras", "⚫・hierarquia", "⚫・pedir-set", "⚫・divulgação", "⚫・convite-ldt"]),
        ("⸻ Zona Elite 77 ⸻", elite_overwrites, ["⚫・chat-elite", "⚫・estratégias-guerra", "⚫・convocatória-elite"]),
        ("⸻ Arena PvP • LDT ⸻", None, ["⚫・procurar-x1", "⚫・formação-equipas", "⚫・ranking-e-vitórias", "⚫・clips-pvp"]),
        ("⸻ Comunidade 77 ⸻", None, ["⚫・chat-geral", "⚫・memes-e-media", "⚫・comandos-real77"]),
        ("⸻ Suporte & Recrutamento ⸻", None, ["⚫・abrir-ticket"]),
        ("⸻ Administração 77 ⸻", staff_overwrites, ["⚫・aprovar-set"]),
        ("⸻ Auditoria & Logs ⸻", staff_overwrites, [
            "⚫・logs-tickets", "⚫・logs-mensagens", "⚫・logs-voz",
            "⚫・logs-membros", "⚫・logs-moderação", "⚫・logs-servidor"
        ]),
    ]

    canais_texto = {}
    total_canais = 0
    for cat_nome, perms, canais in estrutura:
        cat = discord.utils.get(guild.categories, name=cat_nome)
        if not cat:
            cat = await guild.create_category(name=cat_nome, overwrites=perms) if perms else await guild.create_category(name=cat_nome)
        for ch_nome in canais:
            ch = discord.utils.get(guild.text_channels, name=ch_nome)
            if not ch:
                ch = await guild.create_text_channel(name=ch_nome, category=cat)
                total_canais += 1
            canais_texto[ch_nome] = ch

    cat_elite = discord.utils.get(guild.categories, name="⸻ Zona Elite 77 ⸻")
    for v_elite in ["⚫・Call Elite I", "⚫・Call Guerra Elite", "⚫・Sala dos Líderes 77"]:
        if not discord.utils.get(guild.voice_channels, name=v_elite):
            await guild.create_voice_channel(name=v_elite, category=cat_elite)
            total_canais += 1

    cat_pvp = discord.utils.get(guild.categories, name="⸻ Arena PvP • LDT ⸻")
    for v_pvp in ["⚫・Arena X1 [01]", "⚫・Arena X1 [02]", "⚫・Esquadrão 77 [A]", "⚫・Esquadrão 77 [B]"]:
        if not discord.utils.get(guild.voice_channels, name=v_pvp):
            await guild.create_voice_channel(name=v_pvp, category=cat_pvp)
            total_canais += 1

    if "⚫・regras" in canais_texto:
        emb_r, img_r = gerar_painel_regras()
        await canais_texto["⚫・regras"].send(embed=emb_r, file=img_r)

    if "⚫・hierarquia" in canais_texto:
        emb_h, img_h = gerar_painel_hierarquia(guild, anexar_banner=True)
        await canais_texto["⚫・hierarquia"].send(embed=emb_h, file=img_h, view=ViewHierarquia77())

    if "⚫・pedir-set" in canais_texto:
        emb_s, img_s = gerar_painel_set()
        await canais_texto["⚫・pedir-set"].send(embed=emb_s, file=img_s, view=ViewPainelSet77())

    if "⚫・abrir-ticket" in canais_texto:
        emb_t, img_t = gerar_painel_tickets()
        await canais_texto["⚫・abrir-ticket"].send(embed=emb_t, file=img_t, view=ViewPainelTickets())

    await interaction.followup.send(
        f"🎉 **SERVIDOR 7 DOUBLE SEVEN 7 CONFIGURADO COM SUCESSO!**\n\n"
        f"✅ **Cargos no topo** (`👑・Fundador 77` no topo e `⚠️・Advertência` no fundo)\n"
        f"✅ **{total_canais} Canais** com bolinha preta (`⚫・canal`)\n"
        f"✅ **Hierarquia oficial com botão de atualizar** + **Tickets PvP** + **Logs separadas**!",
        ephemeral=True
    )

@bot.tree.command(name="hierarquia", description="Envia ou recria o painel oficial da Hierarquia 77")
@app_commands.checks.has_permissions(administrator=True)
async def cmd_hierarquia(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild
    canal = discord.utils.get(guild.text_channels, name="⚫・hierarquia")
    if not canal:
        cat = discord.utils.get(guild.categories, name="⸻ Informativos ⸻")
        canal = await guild.create_text_channel(name="⚫・hierarquia", category=cat)
    emb_h, img_h = gerar_painel_hierarquia(guild, anexar_banner=True)
    await canal.send(embed=emb_h, file=img_h, view=ViewHierarquia77())
    await interaction.followup.send(f"✅ Painel da Hierarquia enviado em {canal.mention}!", ephemeral=True)

@bot.tree.command(name="testar_imagem", description="Testa a imagem preta de chegada e saída aqui no canal")
@app_commands.checks.has_permissions(administrator=True)
async def testar_imagem(interaction: discord.Interaction):
    await interaction.response.defer(ephemeral=True)
    f_in = await criar_banner_membro(interaction.user, "entrada")
    f_out = await criar_banner_membro(interaction.user, "saida")
    await interaction.channel.send("🧪 **Pré-visualização de Chegada e Saída (Tema Preto):**", files=[f_in, f_out])
    await interaction.followup.send("✅ Imagens geradas acima!", ephemeral=True)
@bot.command(name="organizar")
@commands.has_permissions(administrator=True)
async def msg_organizar_cargos(ctx: commands.Context):
    guild = ctx.guild
    topo_bot = guild.me.top_role.position
    if topo_bot <= 1:
        await ctx.send("⚠️ Arrasta o cargo **Real 77** para o **topo da lista de cargos** e corre `!organizar` de novo.")
        return

    mapa_77 = {nome: i for i, (nome, _, _) in enumerate(CARGOS_77)}
    cargos_geriveis = [r for r in guild.roles if not r.is_default() and r.position < topo_bot]

    cargos_77_ordenados = sorted(
        [r for r in cargos_geriveis if r.name in mapa_77],
        key=lambda r: mapa_77[r.name]
    )
    outros_cargos = sorted(
        [r for r in cargos_geriveis if r.name not in mapa_77],
        key=lambda r: r.position,
        reverse=True
    )

    lista_final = cargos_77_ordenados + outros_cargos
    posicoes = {}
    pos = topo_bot - 1
    for r in lista_final:
        posicoes[r] = max(1, pos)
        pos -= 1

    try:
        await guild.edit_role_positions(positions=posicoes)
        await ctx.send(f"✅ **TODOS OS {len(cargos_77_ordenados)} CARGOS 77 ORGANIZADOS!** (`👑・Fundador 77` no topo e `⚠️・Advertência` no fundo)")
    except Exception as e:
        await ctx.send(f"❌ Erro ao organizar cargos: `{e}`")

class _HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Real 77 Online")

    def log_message(self, format, *args):
        pass

def _manter_porta_render():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), _HealthHandler).serve_forever()

if __name__ == "__main__":
    threading.Thread(target=_manter_porta_render, daemon=True).start()
    bot.run(os.getenv("DISCORD_TOKEN"))
