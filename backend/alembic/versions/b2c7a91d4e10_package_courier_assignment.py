"""package courier assignment

A csomagokhoz eltároljuk, melyik futár végzi a felvételt, illetve a kiszállítást.
Korábban ez sehol nem szerepelt, így a futár nem tudta, mi az ő feladata.

Revision ID: b2c7a91d4e10
Revises: ccd251a08bb2
Create Date: 2026-10-27

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b2c7a91d4e10'
down_revision: Union[str, Sequence[str], None] = 'ccd251a08bb2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # batch_alter_table: PostgreSQL alatt sima ALTER TABLE parancsokat ad ki,
    # SQLite alatt (amely nem tud utólag idegen kulcsot hozzáadni) újraépíti a táblát.
    with op.batch_alter_table('packages') as batch_op:
        batch_op.add_column(sa.Column('pickup_courier_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('delivery_courier_id', sa.Integer(), nullable=True))
        batch_op.create_index(
            batch_op.f('ix_packages_pickup_courier_id'), ['pickup_courier_id'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_packages_delivery_courier_id'), ['delivery_courier_id'], unique=False
        )
        batch_op.create_foreign_key(
            'fk_packages_pickup_courier_id', 'couriers', ['pickup_courier_id'], ['id']
        )
        batch_op.create_foreign_key(
            'fk_packages_delivery_courier_id', 'couriers', ['delivery_courier_id'], ['id']
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('packages') as batch_op:
        batch_op.drop_constraint('fk_packages_delivery_courier_id', type_='foreignkey')
        batch_op.drop_constraint('fk_packages_pickup_courier_id', type_='foreignkey')
        batch_op.drop_index(batch_op.f('ix_packages_delivery_courier_id'))
        batch_op.drop_index(batch_op.f('ix_packages_pickup_courier_id'))
        batch_op.drop_column('delivery_courier_id')
        batch_op.drop_column('pickup_courier_id')
