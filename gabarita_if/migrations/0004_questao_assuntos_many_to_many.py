from django.db import migrations, models
from django.db.migrations.exceptions import IrreversibleError
import django.db.models.deletion


def copiar_assuntos_existentes(apps, schema_editor):
    Questao = apps.get_model("gabarita_if", "Questao")
    QuestaoAssunto = apps.get_model("gabarita_if", "QuestaoAssunto")
    database = schema_editor.connection.alias

    QuestaoAssunto.objects.using(database).bulk_create(
        (
            QuestaoAssunto(questao_id=questao.pk, assunto_id=questao.assunto_id)
            for questao in Questao.objects.using(database)
            .exclude(assunto_id__isnull=True)
            .iterator()
        ),
        batch_size=500,
    )


def restaurar_assunto_original(apps, schema_editor):
    Questao = apps.get_model("gabarita_if", "Questao")
    QuestaoAssunto = apps.get_model("gabarita_if", "QuestaoAssunto")
    database = schema_editor.connection.alias

    assuntos_por_questao = {}
    for questao_id, assunto_id in (
        QuestaoAssunto.objects.using(database)
        .order_by("questao_id", "assunto_id")
        .values_list("questao_id", "assunto_id")
    ):
        assuntos_por_questao.setdefault(questao_id, []).append(assunto_id)

    questoes_sem_assunto = set(
        Questao.objects.using(database)
        .exclude(pk__in=assuntos_por_questao)
        .values_list("pk", flat=True)
    )
    if questoes_sem_assunto or any(
        len(assuntos) != 1 for assuntos in assuntos_por_questao.values()
    ):
        raise IrreversibleError(
            "Questões com zero ou vários assuntos não podem ser convertidas "
            "de volta para o relacionamento antigo."
        )

    for questao_id, (assunto_id,) in assuntos_por_questao.items():
        Questao.objects.using(database).filter(pk=questao_id).update(
            assunto_id=assunto_id
        )


class Migration(migrations.Migration):
    dependencies = [
        ("gabarita_if", "0003_alter_comentario_options_alter_comentario_questao"),
    ]

    operations = [
        migrations.AlterField(
            model_name="questao",
            name="assunto",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                to="gabarita_if.assunto",
            ),
        ),
        migrations.CreateModel(
            name="QuestaoAssunto",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "assunto",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="questao_relacoes",
                        to="gabarita_if.assunto",
                    ),
                ),
                (
                    "questao",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="assunto_relacoes",
                        to="gabarita_if.questao",
                    ),
                ),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(
                        fields=("questao", "assunto"),
                        name="uq_questao_assunto",
                    )
                ],
            },
        ),
        migrations.RunPython(
            copiar_assuntos_existentes,
            restaurar_assunto_original,
        ),
        migrations.RemoveField(
            model_name="questao",
            name="assunto",
        ),
        migrations.AddField(
            model_name="questao",
            name="assunto",
            field=models.ManyToManyField(
                through="gabarita_if.QuestaoAssunto",
                to="gabarita_if.assunto",
                verbose_name="Assuntos",
            ),
        ),
    ]
