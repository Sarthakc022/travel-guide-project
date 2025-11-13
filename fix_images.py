# fix_images.py
# -------------------------------------------------------------
# This script corrects image paths in your database so that
# local images ('static/images/...') become '/static/images/...'
# Run this once:  python fix_images.py
# -------------------------------------------------------------

from app import app, db, Destination  # model is defined in app.py

def normalize_image_urls():
    with app.app_context():
        destinations = Destination.query.all()
        updated = 0

        for dest in destinations:
            if dest.image_url and dest.image_url.startswith('static/'):
                dest.image_url = '/' + dest.image_url
                updated += 1

        if updated:
            db.session.commit()
            print(f"✅ Updated {updated} image URLs successfully.")
        else:
            print("✅ All image URLs already valid — nothing to change.")

if __name__ == "__main__":
    normalize_image_urls()
