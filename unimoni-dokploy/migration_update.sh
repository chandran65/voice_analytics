#!/bin/bash
echo "#######running migration_updates "
/app/.venv/bin/python3 -m alembic upgrade head