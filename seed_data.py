import os
import django
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_lost_found.settings')
django.setup()

from django.contrib.auth.models import User
from portal.models import Item, Claim

def create_seed_data():
    print("--- Seeding Campus Lost & Found Initial Data ---")

    # 1. Superuser
    if not User.objects.filter(username='admin').exists():
        admin_user = User.objects.create_superuser('admin', 'admin@campus.edu', 'admin123')
        admin_user.first_name = "Campus"
        admin_user.last_name = "Admin"
        admin_user.save()
        print("Created Superuser: admin (password: admin123)")
    else:
        admin_user = User.objects.get(username='admin')

    # 2. Student 1 (Rohit)
    if not User.objects.filter(username='rohit').exists():
        user1 = User.objects.create_user('rohit', 'rohit@campus.edu', 'student123')
        user1.first_name = "Rohit"
        user1.last_name = "Sharma"
        user1.save()
        print("Created Student: rohit (password: student123)")
    else:
        user1 = User.objects.get(username='rohit')

    # 3. Student 2 (Priya)
    if not User.objects.filter(username='priya').exists():
        user2 = User.objects.create_user('priya', 'priya@campus.edu', 'student123')
        user2.first_name = "Priya"
        user2.last_name = "Patel"
        user2.save()
        print("Created Student: priya (password: student123)")
    else:
        user2 = User.objects.get(username='priya')

    # Clear previous items & claims to reload clean state
    Claim.objects.all().delete()
    Item.objects.all().delete()

    # Item 1: Lost by Rohit (OnePlus Nord 4 - User's exact scenario!)
    item1 = Item.objects.create(
        user=user1,
        title="OnePlus Nord 4 (Silver)",
        category="electronics",
        item_type="LOST",
        location="Cafeteria Table #4 near Juice Corner",
        item_date=date(2026, 11, 19),
        description="Silver metallic finish OnePlus Nord 4 smartphone with a dark smoke case. Left on cafeteria table after lunch. Please help if found!",
        status="ACTIVE"
    )

    # Item 2: Found by Priya (Boat Airdopes 141)
    item2 = Item.objects.create(
        user=user2,
        title="Boat Airdopes 141 (Black Case)",
        category="electronics",
        item_type="FOUND",
        location="Central Library 2nd Floor",
        item_date=date(2026, 11, 18),
        storage_location="Central Library Security Desk (Cabin 2)",
        description="Black matte wireless earbud charging case with both earbuds inside. Submitted to library security desk.",
        status="ACTIVE"
    )

    # Item 3: Lost by Priya (Casio Calculator)
    item3 = Item.objects.create(
        user=user2,
        title="Casio FX-991EX Classwiz Calculator",
        category="electronics",
        item_type="LOST",
        location="Block 3, Classroom 304",
        item_date=date(2026, 11, 19),
        description="Black scientific calculator with a small barcode sticker on the back plastic cover. Left on third row bench.",
        status="ACTIVE"
    )

    # Item 4: Found by Rohit (College ID Card)
    item4 = Item.objects.create(
        user=user1,
        title="Campus Smart ID Card - Computer Science",
        category="id_cards",
        item_type="FOUND",
        location="Auditorium Staircase Ground Floor",
        item_date=date(2026, 11, 17),
        storage_location="Academic Section Office Desk",
        description="Student smart ID card with blue campus lanyard.",
        status="ACTIVE"
    )

    # Item 5: Found by Rohit (Recovered Key)
    item5 = Item.objects.create(
        user=user1,
        title="Honda Bike Key with Marvel Keychain",
        category="keys",
        item_type="FOUND",
        location="Student Two-Wheeler Parking Lot B",
        item_date=date(2026, 11, 15),
        storage_location="Main Campus Security Gate #1",
        description="Single ignition key with Captain America round shield metal keychain.",
        status="RECOVERED"
    )

    # Sample claim on Item 2 by Rohit (Ownership Claim)
    Claim.objects.create(
        item=item2,
        claimant=user1,
        claim_type="OWNERSHIP",
        proof_description="The left earbud has a tiny white scratch near the charging contact. Inside the case lid, the model serial ends in -084.",
        contact_phone="+91 98765 11111",
        contact_email="rohit@campus.edu",
        status="PENDING"
    )

    # Sample recovered claim on Item 5
    Claim.objects.create(
        item=item5,
        claimant=user2,
        claim_type="OWNERSHIP",
        proof_description="Key fits Honda Activa 6G (DL 04 AB 1234).",
        contact_phone="+91 98765 22222",
        contact_email="priya@campus.edu",
        status="ACCEPTED"
    )

    print("Seeded 5 sample items and 2 sample claims successfully.")

if __name__ == '__main__':
    create_seed_data()
