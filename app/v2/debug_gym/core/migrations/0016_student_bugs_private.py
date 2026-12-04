# [Backend Dev] Students can no longer share their bugs: make the ones they already shared private.
from django.db import migrations


def make_student_bugs_private(apps, schema_editor):
    Bug = apps.get_model("core", "Bug")
    Bug.objects.filter(created_by__role="student", visibility="public").update(visibility="private")


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0015_bug_copied_from"),
    ]

    operations = [
        # Going back cannot know which bugs were public before, so it changes nothing.
        migrations.RunPython(make_student_bugs_private, migrations.RunPython.noop),
    ]
