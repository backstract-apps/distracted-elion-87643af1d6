from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Packs(BaseModel):
    pack_name: str
    pack_slug: str
    pack_description: Optional[str]=None
    icon_emoji: Optional[str]=None
    difficulty_mix: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPacks(BaseModel):
    pack_name: str
    pack_slug: str
    pack_description: Optional[str]=None
    icon_emoji: Optional[str]=None
    difficulty_mix: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerSolves(BaseModel):
    user_id: Optional[Union[int, float]]=None
    puzzle_id: Optional[Union[int, float]]=None
    is_solved: Optional[Union[int, float]]=None
    mistakes_made: Optional[Union[int, float]]=None
    time_seconds: Optional[Union[int, float]]=None
    is_replay: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadPlayerSolves(BaseModel):
    user_id: Optional[Union[int, float]]=None
    puzzle_id: Optional[Union[int, float]]=None
    is_solved: Optional[Union[int, float]]=None
    mistakes_made: Optional[Union[int, float]]=None
    time_seconds: Optional[Union[int, float]]=None
    is_replay: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerStreaks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak_count: Optional[Union[int, float]]=None
    longest_streak_count: Optional[Union[int, float]]=None
    last_solve_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerStreaks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak_count: Optional[Union[int, float]]=None
    longest_streak_count: Optional[Union[int, float]]=None
    last_solve_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PuzzleSets(BaseModel):
    puzzle_id: Optional[Union[int, float]]=None
    set_category_title: str
    set_difficulty_tier: str
    set_color_slot: int
    set_answer_explanation: Optional[str]=None
    set_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPuzzleSets(BaseModel):
    puzzle_id: Optional[Union[int, float]]=None
    set_category_title: str
    set_difficulty_tier: str
    set_color_slot: int
    set_answer_explanation: Optional[str]=None
    set_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PuzzleTiles(BaseModel):
    puzzle_set_id: Optional[Union[int, float]]=None
    tile_content: str
    is_decoy_adjacent: Optional[Union[int, float]]=None
    tile_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPuzzleTiles(BaseModel):
    puzzle_set_id: Optional[Union[int, float]]=None
    tile_content: str
    is_decoy_adjacent: Optional[Union[int, float]]=None
    tile_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Puzzles(BaseModel):
    pack_id: Optional[Union[int, float]]=None
    puzzle_title: str
    puzzle_slug: str
    game_mode: str
    scheduled_date_dt: Optional[Any]=None
    puzzle_status: Optional[str]=None
    difficulty_overall: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    published_at_dt: Optional[Any]=None


class ReadPuzzles(BaseModel):
    pack_id: Optional[Union[int, float]]=None
    puzzle_title: str
    puzzle_slug: str
    game_mode: str
    scheduled_date_dt: Optional[Any]=None
    puzzle_status: Optional[str]=None
    difficulty_overall: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    published_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    is_anonymous: Optional[Union[int, float]]=None
    is_admin: Optional[Union[int, float]]=None
    last_active_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    is_anonymous: Optional[Union[int, float]]=None
    is_admin: Optional[Union[int, float]]=None
    last_active_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlayerSolves(BaseModel):
    user_id: Optional[Union[int, float]]=None
    puzzle_id: Optional[Union[int, float]]=None
    is_solved: Optional[Union[int, float]]=None
    mistakes_made: Optional[Union[int, float]]=None
    time_seconds: Optional[Union[int, float]]=None
    is_replay: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerSolvesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    puzzle_id: Optional[Union[int, float]]=None
    is_solved: Optional[Union[int, float]]=None
    mistakes_made: Optional[Union[int, float]]=None
    time_seconds: Optional[Union[int, float]]=None
    is_replay: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    is_anonymous: Optional[Union[int, float]]=None
    is_admin: Optional[Union[int, float]]=None
    last_active_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPuzzles(BaseModel):
    pack_id: Optional[Union[int, float]]=None
    puzzle_title: str = Field(..., max_length=100)
    puzzle_slug: str = Field(..., max_length=100)
    game_mode: str = Field(..., max_length=20)
    scheduled_date_dt: Optional[str]=None
    puzzle_status: Optional[str]=None
    difficulty_overall: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    published_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPuzzlesId(BaseModel):
    id: str = Field(..., max_length=100)
    pack_id: Optional[Union[int, float]]=None
    puzzle_title: str = Field(..., max_length=100)
    puzzle_slug: str = Field(..., max_length=100)
    game_mode: str = Field(..., max_length=20)
    scheduled_date_dt: Optional[str]=None
    puzzle_status: Optional[str]=None
    difficulty_overall: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    published_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPuzzleTiles(BaseModel):
    puzzle_set_id: Optional[Union[int, float]]=None
    tile_content: str = Field(..., max_length=32)
    is_decoy_adjacent: Optional[Union[int, float]]=None
    tile_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPuzzleTilesId(BaseModel):
    id: str = Field(..., max_length=100)
    puzzle_set_id: Optional[Union[int, float]]=None
    tile_content: str = Field(..., max_length=32)
    is_decoy_adjacent: Optional[Union[int, float]]=None
    tile_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerStreaks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak_count: Optional[Union[int, float]]=None
    longest_streak_count: Optional[Union[int, float]]=None
    last_solve_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerStreaksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    current_streak_count: Optional[Union[int, float]]=None
    longest_streak_count: Optional[Union[int, float]]=None
    last_solve_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPuzzleSets(BaseModel):
    puzzle_id: Optional[Union[int, float]]=None
    set_category_title: str = Field(..., max_length=100)
    set_difficulty_tier: str = Field(..., max_length=20)
    set_color_slot: Union[int, float] = Field(...)
    set_answer_explanation: Optional[str]=None
    set_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPuzzleSetsId(BaseModel):
    id: str = Field(..., max_length=100)
    puzzle_id: Optional[Union[int, float]]=None
    set_category_title: str = Field(..., max_length=100)
    set_difficulty_tier: str = Field(..., max_length=20)
    set_color_slot: Union[int, float] = Field(...)
    set_answer_explanation: Optional[str]=None
    set_sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPacks(BaseModel):
    pack_name: str = Field(..., max_length=100)
    pack_slug: str = Field(..., max_length=100)
    pack_description: Optional[str]=None
    icon_emoji: Optional[str]=None
    difficulty_mix: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPacksId(BaseModel):
    id: str = Field(..., max_length=100)
    pack_name: str = Field(..., max_length=100)
    pack_slug: str = Field(..., max_length=100)
    pack_description: Optional[str]=None
    icon_emoji: Optional[str]=None
    difficulty_mix: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    display_name: Optional[str]=None
    is_anonymous: Optional[Union[int, float]]=None
    is_admin: Optional[Union[int, float]]=None
    last_active_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPlayerSolvesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_solves_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPuzzleSetsIdQueryParams(BaseModel):
    """Query parameter validation for get_puzzle_sets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerSolvesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_solves_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPuzzlesIdQueryParams(BaseModel):
    """Query parameter validation for get_puzzles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePuzzlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_puzzles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPuzzleTilesIdQueryParams(BaseModel):
    """Query parameter validation for get_puzzle_tiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePuzzleTilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_puzzle_tiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerStreaksIdQueryParams(BaseModel):
    """Query parameter validation for get_player_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerStreaksIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePuzzleSetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_puzzle_sets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPacksIdQueryParams(BaseModel):
    """Query parameter validation for get_packs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePacksIdQueryParams(BaseModel):
    """Query parameter validation for delete_packs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
