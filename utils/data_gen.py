import random
import datetime
from utils.db import db, User, Item, Orphanage, Donation, Exchange, PickupStatus

def generate_mock_data(app):
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()

        # 1. Create Mock Users
        users_data = [
            ("user1", "user1@example.com", "Frequent Donors"),
            ("user2", "user2@example.com", "Casual Wear Users"),
            ("user3", "user3@example.com", "Trend Followers"),
            ("user4", "user4@example.com", "New User"),
            ("user5", "user5@example.com", "Frequent Donors")
        ]
        
        db_users = []
        for u in users_data:
            user = User(username=u[0], email=u[1], password="password", cluster_label=u[2])
            db.session.add(user)
            db_users.append(user)
        db.session.commit()

        # 2. Add Coimbatore Orphanages Dataset
        orphanages_data = [
            {
                "name": "Sri Ramakrishna Mission Vidyalaya",
                "location": "Periyanaickenpalayam, Coimbatore",
                "children_count": 120,
                "required_items": "Uniforms, Shirts, Winter Wear",
                "urgency_level": "High"
            },
            {
                "name": "Little Drops Children's Home",
                "location": "Somayampalayam, Coimbatore",
                "children_count": 45,
                "required_items": "Casual Wear, Toys, Shoes",
                "urgency_level": "Medium"
            },
            {
                "name": "CSI Boys Home",
                "location": "Race Course, Coimbatore",
                "children_count": 80,
                "required_items": "Shirts, Pants, Books",
                "urgency_level": "High"
            },
            {
                "name": "Anbu Illam",
                "location": "Podanur, Coimbatore",
                "children_count": 60,
                "required_items": "Winter Wear, Blankets, Casuals",
                "urgency_level": "Medium"
            },
            {
                "name": "Don Bosco Anbu Illam",
                "location": "Ukkadam, Coimbatore",
                "children_count": 100,
                "required_items": "Sports Wear, Shoes, Shirts",
                "urgency_level": "Low"
            }
        ]
        
        db_orphs = []
        for o in orphanages_data:
            orph = Orphanage(**o)
            db.session.add(orph)
            db_orphs.append(orph)
        db.session.commit()

        # 3. Create Sample Items
        categories = ["Shirts", "Pants", "Winter Wear", "Casual Wear", "Uniforms", "Sports Wear", "Shoes"]
        conditions = ["New", "Good", "Fair"]
        purposes = ["donate", "exchange"]
        
        db_items = []
        for i in range(30):
            item = Item(
                user_id=random.choice(db_users).id,
                purpose=random.choice(purposes),
                category=random.choice(categories),
                description=f"Great condition {random.choice(categories)}.",
                size=random.choice(["S", "M", "L", "XL"]),
                condition=random.choice(conditions),
                status="Available"
            )
            db.session.add(item)
            db_items.append(item)
        db.session.commit()

        # 4. Create sample Donations and Statuses
        statuses = ["Requested", "Pickup Scheduled", "Picked Up", "Delivered"]
        donated_items = [i for i in db_items if i.purpose == 'donate']
        
        for i in range(min(15, len(donated_items))):
            item = donated_items[i]
            user = User.query.get(item.user_id)
            orph = random.choice(db_orphs)
            
            donation = Donation(
                user_id=user.id,
                item_id=item.id,
                orphanage_id=orph.id,
                status=random.choice(statuses)
            )
            db.session.add(donation)
            db.session.commit()
            
            # create status log
            stat_log = PickupStatus(donation_id=donation.id, status=donation.status)
            db.session.add(stat_log)
            item.status = "Donated"
        db.session.commit()

        # 5. Create Sample Exchanges
        exchange_items = [i for i in db_items if i.purpose == 'exchange']
        if len(exchange_items) >= 2:
            for i in range(0, len(exchange_items)-1, 2):
                item1 = exchange_items[i]
                item2 = exchange_items[i+1]
                if item1.user_id != item2.user_id:
                    exc = Exchange(
                        requester_id=item1.user_id,
                        requester_item_id=item1.id,
                        receiver_id=item2.user_id,
                        receiver_item_id=item2.id,
                        status="Completed"
                    )
                    db.session.add(exc)
                    item1.status = "Exchanged"
                    item2.status = "Exchanged"
            db.session.commit()

        print("Mock Database generation completed successfully!")

if __name__ == "__main__":
    from app import app
    generate_mock_data(app)
