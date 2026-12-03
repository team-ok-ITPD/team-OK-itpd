# [Backend Dev] Keep verification tests separate from all student-visible project files

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0013_studygroup_is_active"),
    ]

    operations = [
        migrations.AddField(
            model_name="bug",
            name="hidden_tests",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
