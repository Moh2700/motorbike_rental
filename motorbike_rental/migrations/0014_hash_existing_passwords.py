
from django.db import migrations
from django.contrib.auth.hashers import (
    make_password,
    identify_hasher,
)


def hash_existing_passwords(apps, schema_editor):

    bikeuser = apps.get_model('motorbike_rental', 'bikeuser')

    for user in bikeuser.objects.all().iterator():

        password = user.password

        if not password:
            continue

        try:
            identify_hasher(password)

            # Already hashed; leave unchanged
            continue

        except ValueError:
            # Convert existing plain-text password
            user.password = make_password(password)
            user.save(update_fields=['password'])


class Migration(migrations.Migration):

    dependencies = [
        ('motorbike_rental', '0013_alter_bikeuser_password_alter_bikeuser_username'),
    ]

    operations = [
        migrations.RunPython(
            hash_existing_passwords,
            migrations.RunPython.noop
        ),
    ]
