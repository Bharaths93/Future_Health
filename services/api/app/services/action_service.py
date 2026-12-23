"""Action library service loading from packages/shared/action-library/actions.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.config import settings
from services.api.app.models.behavior import ActionModel
from services.api.app.schemas.action import ActionSchema


class ActionService:
    """Manages the atomic action library loaded from shared JSON specification."""

    def __init__(self, db: Optional[AsyncSession] = None):
        self.db = db
        self._action_cache: Dict[str, Dict[str, Any]] = {}
        self._load_from_json()

    def _load_from_json(self) -> None:
        """Load library of 40 actions from packages/shared/action-library/actions.json."""
        action_path = settings.ACTION_LIBRARY_PATH
        if not action_path.exists():
            # Fallback search
            fallback = Path(__file__).resolve().parents[4] / "packages" / "shared" / "action-library" / "actions.json"
            if fallback.exists():
                action_path = fallback

        if action_path.exists():
            with open(action_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                actions_list = data.get("actions", [])
                for item in actions_list:
                    self._action_cache[item["action_id"]] = item

    def get_all_cached_actions(self) -> List[Dict[str, Any]]:
        """Return all in-memory loaded actions."""
        return list(self._action_cache.values())

    def get_cached_action(self, action_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve single cached action dictionary by ID."""
        return self._action_cache.get(action_id)

    async def sync_actions_to_db(self) -> int:
        """Sync loaded JSON actions into database actions table."""
        if not self.db:
            return 0

        synced_count = 0
        for action_data in self._action_cache.values():
            action_id = action_data["action_id"]
            existing = await self.db.get(ActionModel, action_id)
            if existing is None:
                new_action = ActionModel(
                    action_id=action_id,
                    behavior=action_data.get("behavior", "movement"),
                    title_en=action_data.get("title_en", ""),
                    title_ar=action_data.get("title_ar", ""),
                    description_en=action_data.get("description_en", ""),
                    description_ar=action_data.get("description_ar", ""),
                    minimum_version=action_data.get("minimum_version", {}),
                    behavior_change_techniques=action_data.get("behavior_change_techniques", []),
                    suitable_contexts=action_data.get("suitable_contexts", []),
                    suitable_barriers=action_data.get("suitable_barriers", []),
                    exclusions=action_data.get("exclusions", []),
                    safety_flags=action_data.get("safety_flags", []),
                    duration_minutes=action_data.get("duration_minutes", 5),
                    size=action_data.get("size", "small"),
                )
                self.db.add(new_action)
                synced_count += 1
        if synced_count > 0:
            await self.db.flush()
        return synced_count

    async def get_action(self, action_id: str) -> Optional[ActionModel]:
        """Fetch action model from DB or cached library."""
        if self.db:
            db_action = await self.db.get(ActionModel, action_id)
            if db_action:
                return db_action

        cached = self.get_cached_action(action_id)
        if cached:
            return ActionModel(
                action_id=cached["action_id"],
                behavior=cached.get("behavior", "movement"),
                title_en=cached.get("title_en", ""),
                title_ar=cached.get("title_ar", ""),
                description_en=cached.get("description_en", ""),
                description_ar=cached.get("description_ar", ""),
                minimum_version=cached.get("minimum_version", {}),
                behavior_change_techniques=cached.get("behavior_change_techniques", []),
                suitable_contexts=cached.get("suitable_contexts", []),
                suitable_barriers=cached.get("suitable_barriers", []),
                exclusions=cached.get("exclusions", []),
                safety_flags=cached.get("safety_flags", []),
                duration_minutes=cached.get("duration_minutes", 5),
                size=cached.get("size", "small"),
            )
        return None

    def find_candidate_actions(
        self,
        behavior: str,
        size: Optional[str] = None,
        barriers: Optional[List[str]] = None,
        constraints: Optional[List[str]] = None,
        limit: int = 3,
    ) -> List[Dict[str, Any]]:
        """Filter actions matching behavioral domain, user constraints and barriers.

        Returns exactly up to limit candidates.
        """
        barriers = barriers or []
        constraints = constraints or []
        candidates: List[Dict[str, Any]] = []

        for action in self._action_cache.values():
            if action.get("behavior") != behavior:
                continue

            # Check exclusions against user constraints
            exclusions = action.get("exclusions", [])
            if any(c in exclusions for c in constraints):
                continue

            # Prioritize matching size if specified
            if size and action.get("size") != size:
                continue

            candidates.append(action)
            if len(candidates) >= limit:
                break

        # Fallback if size filter was too restrictive
        if len(candidates) < limit and size:
            for action in self._action_cache.values():
                if action.get("behavior") != behavior:
                    continue
                if action in candidates:
                    continue
                exclusions = action.get("exclusions", [])
                if any(c in exclusions for c in constraints):
                    continue
                candidates.append(action)
                if len(candidates) >= limit:
                    break

        return candidates
