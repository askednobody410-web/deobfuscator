import tempfile
from pathlib import Path

import discord
from discord import app_commands

from .config import get_max_file_size
from .deobfuscator import deobfuscate
from .permissions import is_allowed


class DeobfuscateCommand(app_commands.Command):
    pass


def register_commands(bot: discord.Client, tree: app_commands.CommandTree):

    @tree.command(
        name="deobfuscate",
        description="Deobfuscate a Lua/Luau file.",
    )
    @app_commands.describe(
        file="The Lua/Luau file to deobfuscate."
    )
    async def deobfuscate_command(
        interaction: discord.Interaction,
        file: discord.Attachment,
    ):
        # Always acknowledge privately.
        await interaction.response.defer(ephemeral=True)

        # User ID allowlist.
        if not is_allowed(interaction.user.id):
            await interaction.followup.send(
                "❌ You are not authorized to use this command.",
                ephemeral=True,
            )
            return

        # Basic filename validation.
        filename = Path(file.filename).name

        if not filename.lower().endswith((".lua", ".luau")):
            await interaction.followup.send(
                "❌ Please upload a `.lua` or `.luau` file.",
                ephemeral=True,
            )
            return

        # Discord reports the attachment size.
        max_size = get_max_file_size()

        if file.size > max_size:
            max_mb = max_size // (1024 * 1024)

            await interaction.followup.send(
                f"❌ File is too large. Maximum size is {max_mb} MB.",
                ephemeral=True,
            )
            return

        temp_directory = Path(
            tempfile.mkdtemp(prefix="prometheus_bot_")
        )

        input_path = temp_directory / filename

        try:
            await file.save(input_path)

            await interaction.followup.send(
                "⏳ Deobfuscating your file...",
                ephemeral=True,
            )

            output_path = await deobfuscate(input_path)

            await interaction.followup.send(
                "✅ Deobfuscation completed.",
                file=discord.File(
                    output_path,
                    filename=output_path.name,
                ),
                ephemeral=True,
            )

        except TimeoutError:
            await interaction.followup.send(
                "❌ Deobfuscation timed out.",
                ephemeral=True,
            )

        except Exception as exc:
            print(f"[Deobfuscator Error] {exc}")

            await interaction.followup.send(
                "❌ Deobfuscation failed. Check the bot console for details.",
                ephemeral=True,
            )

        finally:
            # Remove uploaded/output files.
            for path in temp_directory.glob("*"):
                try:
                    path.unlink()
                except OSError:
                    pass

            try:
                temp_directory.rmdir()
            except OSError:
                pass