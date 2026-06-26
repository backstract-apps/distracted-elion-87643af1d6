from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Packs(Base):
    __tablename__ = "packs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pack_name = Column(String)
    pack_slug = Column(String)
    pack_description = Column(String, nullable=True)
    icon_emoji = Column(String, nullable=True)
    difficulty_mix = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)
    is_published = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerSolves(Base):
    __tablename__ = "player_solves"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    puzzle_id = Column(Integer, nullable=True)
    is_solved = Column(Integer, nullable=True)
    mistakes_made = Column(Integer, nullable=True)
    time_seconds = Column(Integer, nullable=True)
    is_replay = Column(Integer, nullable=True)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerStreaks(Base):
    __tablename__ = "player_streaks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    current_streak_count = Column(Integer, nullable=True)
    longest_streak_count = Column(Integer, nullable=True)
    last_solve_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PuzzleSets(Base):
    __tablename__ = "puzzle_sets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    puzzle_id = Column(Integer, nullable=True)
    set_category_title = Column(String)
    set_difficulty_tier = Column(String)
    set_color_slot = Column(Integer)
    set_answer_explanation = Column(String, nullable=True)
    set_sort_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PuzzleTiles(Base):
    __tablename__ = "puzzle_tiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    puzzle_set_id = Column(Integer, nullable=True)
    tile_content = Column(String)
    is_decoy_adjacent = Column(Integer, nullable=True)
    tile_sort_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Puzzles(Base):
    __tablename__ = "puzzles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pack_id = Column(Integer, nullable=True)
    puzzle_title = Column(String)
    puzzle_slug = Column(String)
    game_mode = Column(String)
    scheduled_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    puzzle_status = Column(String, nullable=True)
    difficulty_overall = Column(Integer, nullable=True)
    created_by_user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    published_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    display_name = Column(String, nullable=True)
    is_anonymous = Column(Integer, nullable=True)
    is_admin = Column(Integer, nullable=True)
    last_active_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


