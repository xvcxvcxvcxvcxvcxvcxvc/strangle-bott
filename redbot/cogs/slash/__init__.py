from redbot.core.bot import Red

from .slash import Slash


async def setup(bot: Red) -> None:
    await bot.add_cog(Slash(bot))
