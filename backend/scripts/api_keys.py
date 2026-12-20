from __future__ import annotations

import argparse
import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import generate_api_key
from app.db.session import create_engine, create_session_factory
from app.repositories.auth import ApiKeyRepository


@asynccontextmanager
async def _repository() -> AsyncIterator[tuple[ApiKeyRepository, AsyncSession]]:
    engine = create_engine(get_settings())
    try:
        async with create_session_factory(engine)() as session:
            yield ApiKeyRepository(session), session
    finally:
        await engine.dispose()


async def create(institution_id: UUID) -> None:
    generated = generate_api_key()
    async with _repository() as (repo, session):
        await repo.create(institution_id, generated.key_prefix, generated.key_hash)
        await session.commit()
    print("Guarde esta clave; no se mostrará de nuevo:")
    print(generated.token)


async def rotate(key_id: UUID) -> None:
    generated = generate_api_key()
    async with _repository() as (repo, session):
        changed = await repo.rotate(key_id, generated.key_prefix, generated.key_hash)
        await session.commit()
    if not changed:
        raise SystemExit("No existe una clave activa con ese id.")
    print("Nueva clave (la anterior quedó revocada):")
    print(generated.token)


async def revoke(key_id: UUID) -> None:
    async with _repository() as (repo, session):
        changed = await repo.revoke(key_id)
        await session.commit()
    if not changed:
        raise SystemExit("No existe una clave activa con ese id.")
    print("Clave revocada.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gestión de claves de API por institución"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    create_cmd = sub.add_parser("create")
    create_cmd.add_argument("institution_id", type=UUID)
    rotate_cmd = sub.add_parser("rotate")
    rotate_cmd.add_argument("key_id", type=UUID)
    revoke_cmd = sub.add_parser("revoke")
    revoke_cmd.add_argument("key_id", type=UUID)
    args = parser.parse_args()

    if args.command == "create":
        asyncio.run(create(args.institution_id))
    elif args.command == "rotate":
        asyncio.run(rotate(args.key_id))
    else:
        asyncio.run(revoke(args.key_id))


if __name__ == "__main__":
    main()
