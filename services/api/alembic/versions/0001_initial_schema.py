"""Initial schema: all 16 tables for Nawayah

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-11-04 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("pseudonym_id", sa.String(64), nullable=False, unique=True),
        sa.Column("preferred_language", sa.String(10), nullable=False, server_default="ar"),
        sa.Column("display_name", sa.String(128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_pseudonym_id", "users", ["pseudonym_id"])

    # 2. consents
    op.create_table(
        "consents",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("data_source", sa.String(64), nullable=False),
        sa.Column("granted", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("purpose", sa.String(256), nullable=False),
        sa.Column("version", sa.String(32), nullable=False, server_default="v1.0"),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("withdrawn_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("withdrawal_reason", sa.String(512), nullable=True),
    )
    op.create_index("ix_consents_user_id", "consents", ["user_id"])

    # 3. behavior_profiles
    op.create_table(
        "behavior_profiles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("primary_behavior", sa.String(64), nullable=False, server_default="movement"),
        sa.Column("action_size", sa.String(32), nullable=False, server_default="small"),
        sa.Column("communication_channel", sa.String(32), nullable=False, server_default="in_app"),
        sa.Column("communication_tone", sa.String(64), nullable=False, server_default="empathetic"),
        sa.Column("context_fields", sa.JSON(), nullable=False),
        sa.Column("barriers", sa.JSON(), nullable=False),
        sa.Column("constraints", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_behavior_profiles_user_id", "behavior_profiles", ["user_id"])

    # 4. goals
    op.create_table(
        "goals",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("behavior", sa.String(64), nullable=False),
        sa.Column("description_en", sa.String(256), nullable=False),
        sa.Column("description_ar", sa.String(256), nullable=False),
        sa.Column("target_metric", sa.String(64), nullable=False),
        sa.Column("target_value", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_goals_user_id", "goals", ["user_id"])

    # 5. actions
    op.create_table(
        "actions",
        sa.Column("action_id", sa.String(64), primary_key=True),
        sa.Column("behavior", sa.String(64), nullable=False),
        sa.Column("title_en", sa.String(256), nullable=False),
        sa.Column("title_ar", sa.String(256), nullable=False),
        sa.Column("description_en", sa.Text(), nullable=False),
        sa.Column("description_ar", sa.Text(), nullable=False),
        sa.Column("minimum_version", sa.JSON(), nullable=False),
        sa.Column("behavior_change_techniques", sa.JSON(), nullable=False),
        sa.Column("suitable_contexts", sa.JSON(), nullable=False),
        sa.Column("suitable_barriers", sa.JSON(), nullable=False),
        sa.Column("exclusions", sa.JSON(), nullable=False),
        sa.Column("safety_flags", sa.JSON(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("size", sa.String(32), nullable=False, server_default="small"),
    )
    op.create_index("ix_actions_behavior", "actions", ["behavior"])

    # 6. planned_actions
    op.create_table(
        "planned_actions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("action_id", sa.String(64), sa.ForeignKey("actions.action_id"), nullable=False),
        sa.Column("planned_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_planned_actions_user_id", "planned_actions", ["user_id"])
    op.create_index("ix_planned_actions_action_id", "planned_actions", ["action_id"])

    # 7. action_completions
    op.create_table(
        "action_completions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("action_id", sa.String(64), nullable=False),
        sa.Column("planned_action_id", sa.String(36), nullable=True),
        sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=True),
        sa.Column("user_feedback", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_action_completions_user_id", "action_completions", ["user_id"])
    op.create_index("ix_action_completions_action_id", "action_completions", ["action_id"])

    # 8. barrier_reports
    op.create_table(
        "barrier_reports",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("barrier_type", sa.String(64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("reported_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_barrier_reports_user_id", "barrier_reports", ["user_id"])

    # 9. behavior_events
    op.create_table(
        "behavior_events",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("event_type", sa.String(64), nullable=False),
        sa.Column("source", sa.String(64), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_behavior_events_user_id", "behavior_events", ["user_id"])
    op.create_index("ix_behavior_events_event_type", "behavior_events", ["event_type"])
    op.create_index("ix_behavior_events_occurred_at", "behavior_events", ["occurred_at"])

    # 10. recommendations
    op.create_table(
        "recommendations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("actions", sa.JSON(), nullable=False),
        sa.Column("rule_id", sa.String(64), nullable=False),
        sa.Column("rationale_en", sa.Text(), nullable=False),
        sa.Column("rationale_ar", sa.Text(), nullable=False),
        sa.Column("user_decision", sa.String(32), nullable=True),
        sa.Column("selected_action_id", sa.String(64), nullable=True),
        sa.Column("modification_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_recommendations_user_id", "recommendations", ["user_id"])
    op.create_index("ix_recommendations_rule_id", "recommendations", ["rule_id"])

    # 11. behavior_state_records
    op.create_table(
        "behavior_state_records",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("current_state", sa.String(64), nullable=False, server_default="onboarding"),
        sa.Column("previous_state", sa.String(64), nullable=True),
        sa.Column("entered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
    )
    op.create_index("ix_behavior_state_records_user_id", "behavior_state_records", ["user_id"])

    # 12. state_transitions
    op.create_table(
        "state_transitions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("from_state", sa.String(64), nullable=False),
        sa.Column("to_state", sa.String(64), nullable=False),
        sa.Column("trigger", sa.String(128), nullable=False),
        sa.Column("rule_id", sa.String(64), nullable=False),
        sa.Column("rationale_en", sa.Text(), nullable=False),
        sa.Column("rationale_ar", sa.Text(), nullable=False),
        sa.Column("inputs", sa.JSON(), nullable=False),
        sa.Column("transitioned_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_state_transitions_user_id", "state_transitions", ["user_id"])
    op.create_index("ix_state_transitions_rule_id", "state_transitions", ["rule_id"])

    # 13. coach_messages
    op.create_table(
        "coach_messages",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(32), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("language", sa.String(10), nullable=False, server_default="ar"),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_coach_messages_user_id", "coach_messages", ["user_id"])

    # 14. recovery_events
    op.create_table(
        "recovery_events",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("lapse_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("recovery_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("time_to_recovery_hours", sa.Float(), nullable=True),
        sa.Column("reason", sa.String(64), nullable=True),
        sa.Column("comeback_action_id", sa.String(64), nullable=True),
        sa.Column("comeback_completed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("repeat_lapse_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_recovery_events_user_id", "recovery_events", ["user_id"])

    # 15. outcome_snapshots
    op.create_table(
        "outcome_snapshots",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("snapshot_type", sa.String(32), nullable=False, server_default="user"),
        sa.Column("metrics", sa.JSON(), nullable=False),
        sa.Column("period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_synthetic", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_outcome_snapshots_user_id", "outcome_snapshots", ["user_id"])

    # 16. audit_logs
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), nullable=True),
        sa.Column("actor", sa.String(128), nullable=False),
        sa.Column("action", sa.String(128), nullable=False),
        sa.Column("resource", sa.String(128), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("outcome_snapshots")
    op.drop_table("recovery_events")
    op.drop_table("coach_messages")
    op.drop_table("state_transitions")
    op.drop_table("behavior_state_records")
    op.drop_table("recommendations")
    op.drop_table("behavior_events")
    op.drop_table("barrier_reports")
    op.drop_table("action_completions")
    op.drop_table("planned_actions")
    op.drop_table("actions")
    op.drop_table("goals")
    op.drop_table("behavior_profiles")
    op.drop_table("consents")
    op.drop_table("users")
