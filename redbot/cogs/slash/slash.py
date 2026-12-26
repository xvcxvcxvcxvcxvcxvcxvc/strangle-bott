import asyncio
import logging
import random
from typing import Optional

import discord

from redbot.core import app_commands, commands
from redbot.core.bot import Red

log = logging.getLogger("red.slash")

EIGHT_BALL_ANSWERS = (
    "Yes.",
    "No.",
    "Definitely.",
    "Absolutely not.",
    "Probably.",
    "Unlikely.",
    "Ask again later.",
    "I can't tell right now.",
)


class Slash(commands.Cog):
    """Everyday slash commands, enabled and synced to Discord when the cog loads."""

    def __init__(self, bot: Red) -> None:
        super().__init__()
        self.bot = bot
        self._sync_task: Optional[asyncio.Task] = None

    async def cog_load(self) -> None:
        self._sync_task = asyncio.create_task(self._publish())

    async def cog_unload(self) -> None:
        if self._sync_task is not None:
            self._sync_task.cancel()

    async def red_delete_data_for_user(self, **kwargs) -> None:
        """This cog stores no user data."""

    async def _publish(self) -> None:
        # The cog's commands are only in the tree once loading has finished.
        await self.bot.wait_until_red_ready()
        try:
            for command in self.get_app_commands():
                await self.bot.enable_app_command(command.name)
            await self.bot.tree.red_check_enabled()
            synced = await self.bot.tree.sync()
        except Exception:
            log.exception("Could not publish slash commands to Discord.")
        else:
            log.info("Published %s slash commands to Discord.", len(synced))

    @app_commands.command()
    async def ping(self, interaction: discord.Interaction) -> None:
        """Check that the bot is responding."""
        await interaction.response.send_message(f"Pong. {round(self.bot.latency * 1000)} ms")

    @app_commands.command()
    async def help(self, interaction: discord.Interaction) -> None:
        """Show how to use the bot's commands."""
        prefixes = await self.bot.get_valid_prefixes(interaction.guild)
        # The mention prefix is a poor example, so prefer a typed one.
        prefix = next((p for p in prefixes if not p.startswith("<@")), prefixes[0])
        slash = ", ".join(sorted(f"/{c.name}" for c in self.get_app_commands()))
        await interaction.response.send_message(
            f"Slash commands: {slash}\n"
            f"For everything else (music, moderation, economy and more), type `{prefix}help`.",
            ephemeral=True,
        )

    @app_commands.command()
    async def flip(self, interaction: discord.Interaction) -> None:
        """Flip a coin."""
        await interaction.response.send_message(random.choice(("Heads.", "Tails.")))

    @app_commands.command()
    @app_commands.describe(sides="Number of sides on the die (default 6).")
    async def roll(
        self, interaction: discord.Interaction, sides: app_commands.Range[int, 2, 1000] = 6
    ) -> None:
        """Roll a die."""
        await interaction.response.send_message(f"You rolled {random.randint(1, sides)} (d{sides}).")

    @app_commands.command(name="8ball")
    @app_commands.describe(question="A yes or no question.")
    async def eight_ball(
        self, interaction: discord.Interaction, question: app_commands.Range[str, 1, 500]
    ) -> None:
        """Ask the magic 8-ball a question."""
        await interaction.response.send_message(
            f"> {question}\n{random.choice(EIGHT_BALL_ANSWERS)}",
            allowed_mentions=discord.AllowedMentions.none(),
        )

    @app_commands.command()
    @app_commands.describe(user="Whose avatar to show (default yours).")
    async def avatar(
        self, interaction: discord.Interaction, user: Optional[discord.User] = None
    ) -> None:
        """Show someone's avatar."""
        user = user or interaction.user
        await interaction.response.send_message(user.display_avatar.url)

    @app_commands.command()
    @app_commands.guild_only()
    async def serverinfo(self, interaction: discord.Interaction) -> None:
        """Show information about this server."""
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("Use this in a server.", ephemeral=True)
            return
        await interaction.response.send_message(
            f"{guild.name}\n"
            f"Members: {guild.member_count}\n"
            f"Created: {discord.utils.format_dt(guild.created_at, 'D')}",
            allowed_mentions=discord.AllowedMentions.none(),
        )
