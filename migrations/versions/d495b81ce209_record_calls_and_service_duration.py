"""Record calls and service durations without inventing historical values."""
from alembic import op
import sqlalchemy as sa

revision = "d495b81ce209"
down_revision = "6803ca0133eb"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("tickets", sa.Column("called_at", sa.DateTime(timezone=True)))
    op.add_column("services", sa.Column("avg_minutes", sa.Integer()))
    op.create_check_constraint("ck_services_avg_minutes", "services", "avg_minutes > 0")


def downgrade():
    op.drop_constraint("ck_services_avg_minutes", "services", type_="check")
    op.drop_column("services", "avg_minutes")
    op.drop_column("tickets", "called_at")
