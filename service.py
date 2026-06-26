from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_player_solves(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerSolves)

    player_solves_all = query.all()
    player_solves_all = (
        [new_data.to_dict() for new_data in player_solves_all]
        if player_solves_all
        else player_solves_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_solves_all": player_solves_all},
    }
    return res


async def get_player_solves_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerSolves)
    query = query.filter(and_(models.PlayerSolves.id == id))

    player_solves_one = query.first()

    player_solves_one = (
        (
            player_solves_one.to_dict()
            if hasattr(player_solves_one, "to_dict")
            else vars(player_solves_one)
        )
        if player_solves_one
        else player_solves_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_solves_one": player_solves_one},
    }
    return res


async def post_player_solves(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerSolves,
):
    user_id: Union[int, float] = raw_data.user_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    is_solved: Union[int, float] = raw_data.is_solved
    mistakes_made: Union[int, float] = raw_data.mistakes_made
    time_seconds: Union[int, float] = raw_data.time_seconds
    is_replay: Union[int, float] = raw_data.is_replay
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_replay": is_replay,
        "is_solved": is_solved,
        "puzzle_id": puzzle_id,
        "time_seconds": time_seconds,
        "created_at_dt": created_at_dt,
        "mistakes_made": mistakes_made,
        "completed_at_dt": completed_at_dt,
    }
    new_player_solves = models.PlayerSolves(**record_to_be_added)
    db.add(new_player_solves)
    db.commit()
    db.refresh(new_player_solves)
    player_solves_inserted_record = new_player_solves.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_solves_inserted_record": player_solves_inserted_record},
    }
    return res


async def put_player_solves_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerSolvesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    is_solved: Union[int, float] = raw_data.is_solved
    mistakes_made: Union[int, float] = raw_data.mistakes_made
    time_seconds: Union[int, float] = raw_data.time_seconds
    is_replay: Union[int, float] = raw_data.is_replay
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlayerSolves)
    query = query.filter(and_(models.PlayerSolves.id == id))
    player_solves_edited_record = query.first()

    if player_solves_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_replay": is_replay,
            "is_solved": is_solved,
            "puzzle_id": puzzle_id,
            "time_seconds": time_seconds,
            "created_at_dt": created_at_dt,
            "mistakes_made": mistakes_made,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(player_solves_edited_record, key, value)

        db.commit()

        db.refresh(player_solves_edited_record)

        player_solves_edited_record = (
            player_solves_edited_record.to_dict()
            if hasattr(player_solves_edited_record, "to_dict")
            else vars(player_solves_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_solves_edited_record": player_solves_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_player_streaks(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerStreaks)

    player_streaks_all = query.all()
    player_streaks_all = (
        [new_data.to_dict() for new_data in player_streaks_all]
        if player_streaks_all
        else player_streaks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_streaks_all": player_streaks_all},
    }
    return res


async def get_puzzles(
    request: Request,
    db: Session,
):

    query = db.query(models.Puzzles)

    puzzles_all = query.all()
    puzzles_all = (
        [new_data.to_dict() for new_data in puzzles_all] if puzzles_all else puzzles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_all": puzzles_all},
    }
    return res


async def get_puzzle_sets(
    request: Request,
    db: Session,
):

    query = db.query(models.PuzzleSets)

    puzzle_sets_all = query.all()
    puzzle_sets_all = (
        [new_data.to_dict() for new_data in puzzle_sets_all]
        if puzzle_sets_all
        else puzzle_sets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_sets_all": puzzle_sets_all},
    }
    return res


async def get_packs(
    request: Request,
    db: Session,
):

    query = db.query(models.Packs)

    packs_all = query.all()
    packs_all = (
        [new_data.to_dict() for new_data in packs_all] if packs_all else packs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"packs_all": packs_all},
    }
    return res


async def get_puzzle_tiles(
    request: Request,
    db: Session,
):

    query = db.query(models.PuzzleTiles)

    puzzle_tiles_all = query.all()
    puzzle_tiles_all = (
        [new_data.to_dict() for new_data in puzzle_tiles_all]
        if puzzle_tiles_all
        else puzzle_tiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_tiles_all": puzzle_tiles_all},
    }
    return res


async def get_puzzle_sets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PuzzleSets)
    query = query.filter(and_(models.PuzzleSets.id == id))

    puzzle_sets_one = query.first()

    puzzle_sets_one = (
        (
            puzzle_sets_one.to_dict()
            if hasattr(puzzle_sets_one, "to_dict")
            else vars(puzzle_sets_one)
        )
        if puzzle_sets_one
        else puzzle_sets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_sets_one": puzzle_sets_one},
    }
    return res


async def delete_player_solves_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerSolves)
    query = query.filter(and_(models.PlayerSolves.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_solves_deleted = record_to_delete.to_dict()
    else:
        player_solves_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_solves_deleted": player_solves_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    is_anonymous: Union[int, float] = raw_data.is_anonymous
    is_admin: Union[int, float] = raw_data.is_admin
    last_active_at_dt: str = convert_to_datetime(raw_data.last_active_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_admin": is_admin,
        "display_name": display_name,
        "is_anonymous": is_anonymous,
        "created_at_dt": created_at_dt,
        "last_active_at_dt": last_active_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def get_puzzles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Puzzles)
    query = query.filter(and_(models.Puzzles.id == id))

    puzzles_one = query.first()

    puzzles_one = (
        (
            puzzles_one.to_dict()
            if hasattr(puzzles_one, "to_dict")
            else vars(puzzles_one)
        )
        if puzzles_one
        else puzzles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_one": puzzles_one},
    }
    return res


async def post_puzzles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPuzzles,
):
    pack_id: Union[int, float] = raw_data.pack_id
    puzzle_title: str = raw_data.puzzle_title
    puzzle_slug: str = raw_data.puzzle_slug
    game_mode: str = raw_data.game_mode
    scheduled_date_dt: str = convert_to_datetime(raw_data.scheduled_date_dt)
    puzzle_status: str = raw_data.puzzle_status
    difficulty_overall: Union[int, float] = raw_data.difficulty_overall
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)

    record_to_be_added = {
        "pack_id": pack_id,
        "game_mode": game_mode,
        "puzzle_slug": puzzle_slug,
        "puzzle_title": puzzle_title,
        "created_at_dt": created_at_dt,
        "puzzle_status": puzzle_status,
        "published_at_dt": published_at_dt,
        "scheduled_date_dt": scheduled_date_dt,
        "created_by_user_id": created_by_user_id,
        "difficulty_overall": difficulty_overall,
    }
    new_puzzles = models.Puzzles(**record_to_be_added)
    db.add(new_puzzles)
    db.commit()
    db.refresh(new_puzzles)
    puzzles_inserted_record = new_puzzles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_inserted_record": puzzles_inserted_record},
    }
    return res


async def put_puzzles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPuzzlesId,
):
    id: str = raw_data.id
    pack_id: Union[int, float] = raw_data.pack_id
    puzzle_title: str = raw_data.puzzle_title
    puzzle_slug: str = raw_data.puzzle_slug
    game_mode: str = raw_data.game_mode
    scheduled_date_dt: str = convert_to_datetime(raw_data.scheduled_date_dt)
    puzzle_status: str = raw_data.puzzle_status
    difficulty_overall: Union[int, float] = raw_data.difficulty_overall
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)

    query = db.query(models.Puzzles)
    query = query.filter(and_(models.Puzzles.id == id))
    puzzles_edited_record = query.first()

    if puzzles_edited_record:
        for key, value in {
            "id": id,
            "pack_id": pack_id,
            "game_mode": game_mode,
            "puzzle_slug": puzzle_slug,
            "puzzle_title": puzzle_title,
            "created_at_dt": created_at_dt,
            "puzzle_status": puzzle_status,
            "published_at_dt": published_at_dt,
            "scheduled_date_dt": scheduled_date_dt,
            "created_by_user_id": created_by_user_id,
            "difficulty_overall": difficulty_overall,
        }.items():
            setattr(puzzles_edited_record, key, value)

        db.commit()

        db.refresh(puzzles_edited_record)

        puzzles_edited_record = (
            puzzles_edited_record.to_dict()
            if hasattr(puzzles_edited_record, "to_dict")
            else vars(puzzles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_edited_record": puzzles_edited_record},
    }
    return res


async def delete_puzzles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Puzzles)
    query = query.filter(and_(models.Puzzles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        puzzles_deleted = record_to_delete.to_dict()
    else:
        puzzles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzles_deleted": puzzles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaHNvdGk5N0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJmNzkxYTM3YmVhOGY0OWZlOThjZDUxZmMwODlmN2YyZiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBeXVzaFNvdGkiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODMwODExNjYsICJleHBpcnlfdGltZSI6IDE3ODMwODExNjZ9c0sBSWhh7p7E7rk4NAoFxXuLOLRnS280h98xUHtrXzLJSOuOBAeO-rO6tmk97t-UAWPxPqfFvuaUv0njUitdCA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_533a8c25717449c0855d75c18e97bf2b",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Vpf9I9X8v_3LPGQ6B-GjvY-_yaB71nIRhtQt2jcr-Es="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_puzzle_tiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PuzzleTiles)
    query = query.filter(and_(models.PuzzleTiles.id == id))

    puzzle_tiles_one = query.first()

    puzzle_tiles_one = (
        (
            puzzle_tiles_one.to_dict()
            if hasattr(puzzle_tiles_one, "to_dict")
            else vars(puzzle_tiles_one)
        )
        if puzzle_tiles_one
        else puzzle_tiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_tiles_one": puzzle_tiles_one},
    }
    return res


async def post_puzzle_tiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPuzzleTiles,
):
    puzzle_set_id: Union[int, float] = raw_data.puzzle_set_id
    tile_content: str = raw_data.tile_content
    is_decoy_adjacent: Union[int, float] = raw_data.is_decoy_adjacent
    tile_sort_order: Union[int, float] = raw_data.tile_sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tile_content": tile_content,
        "created_at_dt": created_at_dt,
        "puzzle_set_id": puzzle_set_id,
        "tile_sort_order": tile_sort_order,
        "is_decoy_adjacent": is_decoy_adjacent,
    }
    new_puzzle_tiles = models.PuzzleTiles(**record_to_be_added)
    db.add(new_puzzle_tiles)
    db.commit()
    db.refresh(new_puzzle_tiles)
    puzzle_tiles_inserted_record = new_puzzle_tiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_tiles_inserted_record": puzzle_tiles_inserted_record},
    }
    return res


async def put_puzzle_tiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPuzzleTilesId,
):
    id: str = raw_data.id
    puzzle_set_id: Union[int, float] = raw_data.puzzle_set_id
    tile_content: str = raw_data.tile_content
    is_decoy_adjacent: Union[int, float] = raw_data.is_decoy_adjacent
    tile_sort_order: Union[int, float] = raw_data.tile_sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PuzzleTiles)
    query = query.filter(and_(models.PuzzleTiles.id == id))
    puzzle_tiles_edited_record = query.first()

    if puzzle_tiles_edited_record:
        for key, value in {
            "id": id,
            "tile_content": tile_content,
            "created_at_dt": created_at_dt,
            "puzzle_set_id": puzzle_set_id,
            "tile_sort_order": tile_sort_order,
            "is_decoy_adjacent": is_decoy_adjacent,
        }.items():
            setattr(puzzle_tiles_edited_record, key, value)

        db.commit()

        db.refresh(puzzle_tiles_edited_record)

        puzzle_tiles_edited_record = (
            puzzle_tiles_edited_record.to_dict()
            if hasattr(puzzle_tiles_edited_record, "to_dict")
            else vars(puzzle_tiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_tiles_edited_record": puzzle_tiles_edited_record},
    }
    return res


async def delete_puzzle_tiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PuzzleTiles)
    query = query.filter(and_(models.PuzzleTiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        puzzle_tiles_deleted = record_to_delete.to_dict()
    else:
        puzzle_tiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_tiles_deleted": puzzle_tiles_deleted},
    }
    return res


async def get_player_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStreaks)
    query = query.filter(and_(models.PlayerStreaks.id == id))

    player_streaks_one = query.first()

    player_streaks_one = (
        (
            player_streaks_one.to_dict()
            if hasattr(player_streaks_one, "to_dict")
            else vars(player_streaks_one)
        )
        if player_streaks_one
        else player_streaks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_streaks_one": player_streaks_one},
    }
    return res


async def post_player_streaks(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerStreaks,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak_count: Union[int, float] = raw_data.current_streak_count
    longest_streak_count: Union[int, float] = raw_data.longest_streak_count
    last_solve_date_dt: str = convert_to_datetime(raw_data.last_solve_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "last_solve_date_dt": last_solve_date_dt,
        "current_streak_count": current_streak_count,
        "longest_streak_count": longest_streak_count,
    }
    new_player_streaks = models.PlayerStreaks(**record_to_be_added)
    db.add(new_player_streaks)
    db.commit()
    db.refresh(new_player_streaks)
    player_streaks_inserted_record = new_player_streaks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_streaks_inserted_record": player_streaks_inserted_record},
    }
    return res


async def put_player_streaks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerStreaksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak_count: Union[int, float] = raw_data.current_streak_count
    longest_streak_count: Union[int, float] = raw_data.longest_streak_count
    last_solve_date_dt: str = convert_to_datetime(raw_data.last_solve_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerStreaks)
    query = query.filter(and_(models.PlayerStreaks.id == id))
    player_streaks_edited_record = query.first()

    if player_streaks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "last_solve_date_dt": last_solve_date_dt,
            "current_streak_count": current_streak_count,
            "longest_streak_count": longest_streak_count,
        }.items():
            setattr(player_streaks_edited_record, key, value)

        db.commit()

        db.refresh(player_streaks_edited_record)

        player_streaks_edited_record = (
            player_streaks_edited_record.to_dict()
            if hasattr(player_streaks_edited_record, "to_dict")
            else vars(player_streaks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_streaks_edited_record": player_streaks_edited_record},
    }
    return res


async def delete_player_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStreaks)
    query = query.filter(and_(models.PlayerStreaks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_streaks_deleted = record_to_delete.to_dict()
    else:
        player_streaks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_streaks_deleted": player_streaks_deleted},
    }
    return res


async def post_puzzle_sets(
    request: Request,
    db: Session,
    raw_data: schemas.PostPuzzleSets,
):
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    set_category_title: str = raw_data.set_category_title
    set_difficulty_tier: str = raw_data.set_difficulty_tier
    set_color_slot: Union[int, float] = raw_data.set_color_slot
    set_answer_explanation: str = raw_data.set_answer_explanation
    set_sort_order: Union[int, float] = raw_data.set_sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "puzzle_id": puzzle_id,
        "created_at_dt": created_at_dt,
        "set_color_slot": set_color_slot,
        "set_sort_order": set_sort_order,
        "set_category_title": set_category_title,
        "set_difficulty_tier": set_difficulty_tier,
        "set_answer_explanation": set_answer_explanation,
    }
    new_puzzle_sets = models.PuzzleSets(**record_to_be_added)
    db.add(new_puzzle_sets)
    db.commit()
    db.refresh(new_puzzle_sets)
    puzzle_sets_inserted_record = new_puzzle_sets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_sets_inserted_record": puzzle_sets_inserted_record},
    }
    return res


async def put_puzzle_sets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPuzzleSetsId,
):
    id: str = raw_data.id
    puzzle_id: Union[int, float] = raw_data.puzzle_id
    set_category_title: str = raw_data.set_category_title
    set_difficulty_tier: str = raw_data.set_difficulty_tier
    set_color_slot: Union[int, float] = raw_data.set_color_slot
    set_answer_explanation: str = raw_data.set_answer_explanation
    set_sort_order: Union[int, float] = raw_data.set_sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PuzzleSets)
    query = query.filter(and_(models.PuzzleSets.id == id))
    puzzle_sets_edited_record = query.first()

    if puzzle_sets_edited_record:
        for key, value in {
            "id": id,
            "puzzle_id": puzzle_id,
            "created_at_dt": created_at_dt,
            "set_color_slot": set_color_slot,
            "set_sort_order": set_sort_order,
            "set_category_title": set_category_title,
            "set_difficulty_tier": set_difficulty_tier,
            "set_answer_explanation": set_answer_explanation,
        }.items():
            setattr(puzzle_sets_edited_record, key, value)

        db.commit()

        db.refresh(puzzle_sets_edited_record)

        puzzle_sets_edited_record = (
            puzzle_sets_edited_record.to_dict()
            if hasattr(puzzle_sets_edited_record, "to_dict")
            else vars(puzzle_sets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_sets_edited_record": puzzle_sets_edited_record},
    }
    return res


async def delete_puzzle_sets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PuzzleSets)
    query = query.filter(and_(models.PuzzleSets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        puzzle_sets_deleted = record_to_delete.to_dict()
    else:
        puzzle_sets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"puzzle_sets_deleted": puzzle_sets_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """Vpf9I9X8v_3LPGQ6B-GjvY-_yaB71nIRhtQt2jcr-Es="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_packs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Packs)
    query = query.filter(and_(models.Packs.id == id))

    packs_one = query.first()

    packs_one = (
        (packs_one.to_dict() if hasattr(packs_one, "to_dict") else vars(packs_one))
        if packs_one
        else packs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"packs_one": packs_one},
    }
    return res


async def post_packs(
    request: Request,
    db: Session,
    raw_data: schemas.PostPacks,
):
    pack_name: str = raw_data.pack_name
    pack_slug: str = raw_data.pack_slug
    pack_description: str = raw_data.pack_description
    icon_emoji: str = raw_data.icon_emoji
    difficulty_mix: str = raw_data.difficulty_mix
    sort_order: Union[int, float] = raw_data.sort_order
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "pack_name": pack_name,
        "pack_slug": pack_slug,
        "icon_emoji": icon_emoji,
        "sort_order": sort_order,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "difficulty_mix": difficulty_mix,
        "pack_description": pack_description,
    }
    new_packs = models.Packs(**record_to_be_added)
    db.add(new_packs)
    db.commit()
    db.refresh(new_packs)
    packs_inserted_record = new_packs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"packs_inserted_record": packs_inserted_record},
    }
    return res


async def put_packs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPacksId,
):
    id: str = raw_data.id
    pack_name: str = raw_data.pack_name
    pack_slug: str = raw_data.pack_slug
    pack_description: str = raw_data.pack_description
    icon_emoji: str = raw_data.icon_emoji
    difficulty_mix: str = raw_data.difficulty_mix
    sort_order: Union[int, float] = raw_data.sort_order
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Packs)
    query = query.filter(and_(models.Packs.id == id))
    packs_edited_record = query.first()

    if packs_edited_record:
        for key, value in {
            "id": id,
            "pack_name": pack_name,
            "pack_slug": pack_slug,
            "icon_emoji": icon_emoji,
            "sort_order": sort_order,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "difficulty_mix": difficulty_mix,
            "pack_description": pack_description,
        }.items():
            setattr(packs_edited_record, key, value)

        db.commit()

        db.refresh(packs_edited_record)

        packs_edited_record = (
            packs_edited_record.to_dict()
            if hasattr(packs_edited_record, "to_dict")
            else vars(packs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"packs_edited_record": packs_edited_record},
    }
    return res


async def delete_packs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Packs)
    query = query.filter(and_(models.Packs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        packs_deleted = record_to_delete.to_dict()
    else:
        packs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"packs_deleted": packs_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    is_anonymous: Union[int, float] = raw_data.is_anonymous
    is_admin: Union[int, float] = raw_data.is_admin
    last_active_at_dt: str = convert_to_datetime(raw_data.last_active_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_admin": is_admin,
            "display_name": display_name,
            "is_anonymous": is_anonymous,
            "created_at_dt": created_at_dt,
            "last_active_at_dt": last_active_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """Vpf9I9X8v_3LPGQ6B-GjvY-_yaB71nIRhtQt2jcr-Es=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
