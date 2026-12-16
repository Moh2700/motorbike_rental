
import os
import django
import dj_database_url

from django.conf import settings
from django.db import connections, transaction
from django.core.management.color import no_style


# --------------------------------------------------
# Configuration
# --------------------------------------------------

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "motorbikesite.settings"
)

django.setup()

from motorbike_rental.models import (
    bikeuser,
    tblmotorbike,
    Booking
)


HEROKU_DATABASE_URL = os.environ.get("HEROKU_DATABASE_URL")

if not HEROKU_DATABASE_URL:
    raise RuntimeError("HEROKU_DATABASE_URL is missing.")

# First run: preview only.
# Change to False after reviewing the dry-run results.
DRY_RUN = False

# Start with the complete local Django database configuration
heroku_database_config = settings.DATABASES["default"].copy()

# Parse the Heroku connection URL
heroku_url_config = dj_database_url.parse(
    HEROKU_DATABASE_URL,
    conn_max_age=600,
    ssl_require=True
)

# Merge the configurations
heroku_database_config.update(heroku_url_config)

# Register Heroku as a second database
connections.databases["heroku"] = heroku_database_config


# --------------------------------------------------
# Helper: copy ordinary model fields
# --------------------------------------------------

def get_field_values(instance):
    values = {}

    for field in instance._meta.concrete_fields:

        if field.primary_key or field.is_relation:
            continue

        values[field.attname] = getattr(
            instance,
            field.attname
        )

    return values


# --------------------------------------------------
# Step 1: Verify destination database
# --------------------------------------------------

print("\nHEROKU DATABASE CHECK")
print("---------------------")

remote_amina = bikeuser.objects.using(
    "heroku"
).filter(username__iexact="amina")

if remote_amina.count() != 1:
    raise RuntimeError(
        "Expected exactly one existing Heroku Amina account."
    )

if bikeuser.objects.using("heroku").exclude(
    username__iexact="amina"
).exists():

    raise RuntimeError(
        "Unexpected Heroku users found. "
        "Review destination before transferring."
    )

if tblmotorbike.objects.using("heroku").exists():
    raise RuntimeError(
        "Heroku already contains motorbikes. "
        "Stopping to protect existing records."
    )

if Booking.objects.using("heroku").exists():
    raise RuntimeError(
        "Heroku already contains bookings. "
        "Stopping to protect existing records."
    )

print("Existing Heroku Amina preserved.")
print("Destination tables verified.")


# --------------------------------------------------
# Step 2: Load local records
# --------------------------------------------------

local_users = list(
    bikeuser.objects.using("default")
    .exclude(username__iexact="amina")
    .order_by("id")
)

local_bikes = list(
    tblmotorbike.objects.using("default").all()
)

local_bookings = list(
    Booking.objects.using("default")
    .select_related("rentaluser")
    .all()
)

print("\nLOCAL RECORDS")
print("-------------")

print("Users:", len(local_users))
print("Motorbikes:", len(local_bikes))
print("Bookings:", len(local_bookings))


# --------------------------------------------------
# Step 3: Create ID mappings
# --------------------------------------------------

user_id_map = {}
motorbike_id_map = {}

transferred_users = 0
transferred_bikes = 0
transferred_bookings = 0
skipped_bookings = 0


# --------------------------------------------------
# Step 4: Transfer records in one transaction
# --------------------------------------------------

with transaction.atomic(using="heroku"):

    # ----------------------------------------------
    # Transfer users
    # ----------------------------------------------

    print("\nTRANSFERRING USERS")
    print("------------------")

    for source_user in local_users:

        # Never overwrite an existing Heroku account.
        existing_user = bikeuser.objects.using(
            "heroku"
        ).filter(
            username__iexact=source_user.username
        ).first() if source_user.username else None

        if existing_user:

            user_id_map[source_user.id] = existing_user.id

            print(
                "Existing user mapped:",
                source_user.username,
                source_user.id,
                "->",
                existing_user.id
            )

            continue

        destination_user = bikeuser(
            **get_field_values(source_user)
        )

        # Let Heroku generate a new user ID.
        destination_user.save(
            using="heroku",
            force_insert=True
        )

        user_id_map[source_user.id] = destination_user.id

        transferred_users += 1

        print(
            source_user.username,
            source_user.id,
            "->",
            destination_user.id
        )


    # ----------------------------------------------
    # Transfer motorbikes
    # ----------------------------------------------

    print("\nTRANSFERRING MOTORBIKES")
    print("-----------------------")

    for source_bike in local_bikes:

        destination_bike = tblmotorbike(
            id=source_bike.id,
            **get_field_values(source_bike)
        )

        destination_bike.save(
            using="heroku",
            force_insert=True
        )

        motorbike_id_map[source_bike.id] = destination_bike.id

        transferred_bikes += 1

        print(
            source_bike.id,
            source_bike.bike_make,
            source_bike.bike_model
        )


    # ----------------------------------------------
    # Transfer bookings
    # ----------------------------------------------

    print("\nTRANSFERRING BOOKINGS")
    print("---------------------")

    for source_booking in local_bookings:

        # Exclude bookings belonging to Amina
        # or users not included in the transfer.

        new_user_id = user_id_map.get(
            source_booking.rentaluser_id
        )

        new_bike_id = motorbike_id_map.get(
            source_booking.motorbike_id
        )

        if not new_user_id or not new_bike_id:

            skipped_bookings += 1

            print(
                "Booking excluded:",
                source_booking.id,
                source_booking.rentaluser.username
            )

            continue

        destination_booking = Booking(
            id=source_booking.id,
            **get_field_values(source_booking)
        )

        destination_booking.rentaluser_id = new_user_id
        destination_booking.motorbike_id = new_bike_id

        destination_booking.save(
            using="heroku",
            force_insert=True
        )

        transferred_bookings += 1

        print(
            "Booking:",
            source_booking.id,
            "Customer:",
            source_booking.rentaluser.username,
            "Heroku user ID:",
            new_user_id,
            "Motorbike:",
            new_bike_id
        )


    # ----------------------------------------------
    # Reset PostgreSQL sequences
    # ----------------------------------------------

    print("\nRESETTING DATABASE SEQUENCES")

    sql_statements = connections[
        "heroku"
    ].ops.sequence_reset_sql(
        no_style(),
        [bikeuser, tblmotorbike, Booking]
    )

    with connections["heroku"].cursor() as cursor:

        for sql in sql_statements:
            cursor.execute(sql)


    # ----------------------------------------------
    # Dry-run rollback
    # ----------------------------------------------

    if DRY_RUN:

        transaction.set_rollback(
            True,
            using="heroku"
        )


# --------------------------------------------------
# Step 5: Report
# --------------------------------------------------

print("\nTRANSFER REPORT")
print("---------------")

print("Users inserted:", transferred_users)
print("Motorbikes inserted:", transferred_bikes)
print("Bookings inserted:", transferred_bookings)
print("Bookings excluded:", skipped_bookings)

if DRY_RUN:

    print("\nDRY RUN COMPLETED.")
    print("No Heroku records were changed.")
    print("Review the output before enabling the transfer.")

else:

    print("\nTRANSFER COMMITTED.")

    print(
        "Heroku users:",
        bikeuser.objects.using("heroku").count()
    )

    print(
        "Heroku motorbikes:",
        tblmotorbike.objects.using("heroku").count()
    )

    print(
        "Heroku bookings:",
        Booking.objects.using("heroku").count()
    )
