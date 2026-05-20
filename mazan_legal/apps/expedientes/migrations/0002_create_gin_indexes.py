from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('expedientes', '0001_initial'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
            CREATE INDEX IF NOT EXISTS expedientes_expediente_search_idx
            ON expedientes_expediente
            USING GIN (to_tsvector('spanish', coalesce(titulo,'') || ' ' || coalesce(descripcion,'')));

            CREATE INDEX IF NOT EXISTS expedientes_documento_search_idx
            ON expedientes_documento
            USING GIN (to_tsvector('spanish', coalesce(pages_text,'')));
            """,
            reverse_sql="""
            DROP INDEX IF EXISTS expedientes_expediente_search_idx;
            DROP INDEX IF EXISTS expedientes_documento_search_idx;
            """,
        ),
    ]
