"""
${upgrades if upgrades else ""}

# Alembic command line interface
from alembic.config import Config
from alembic import command

# Load configuration
alembic_cfg = Config("${alembic_ini}")

# Run command
command.${cmd}(alembic_cfg, ${args})
"""
