# Campus Lost & Found Portal 🎓

A full-stack campus web application built with **Python, Django, SQLite, and Bootstrap 5**. It connects college students, faculty, and campus staff to report missing items, log found belongings, submit verified ownership claims, and coordinate safe handovers.

---

## 🌟 Key Features

1. **Two-Way Matching System**
   - **Lost-First Flow:** Report a missing item. Any student who finds it can click **"I Found This Item!"** directly on that listing to notify the owner with the storage location and contact details.
   - **Found-First Flow:** Report a found item with its current storage location. The rightful owner can click **"This is Mine"** and submit proof of ownership (distinctive marks, serial number, or supporting photo).
   - **Smart Matching Suggestions:** Automatically suggests active opposite-type (`LOST` ↔ `FOUND`) listings matching item keywords or category.

2. **Authentication & Access Control**
   - User registration, login, and POST-only logout using Django's built-in authentication system.
   - Route protection (`@login_required`), CSRF protection, open-redirect validation, and server-side ownership checks on all edit/delete/claim actions.

3. **Dashboard & Browse**
   - Live counters for Active Lost, Active Found, Recovered items, and pending incoming requests.
   - Paginated card-based **Browse Items** view with search by item name and filters for category, type, and status.

4. **Privacy-Preserving Handover**
   - Phone numbers and emails are hidden on public listings and unlocked only between the verified owner and finder once a request is accepted.

---

## 🛠️ Tech Stack

- **Backend:** Python, Django (MVT Architecture)
- **Database:** SQLite 3 (Django ORM)
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons
- **Media Handling:** Pillow

---

## 🚀 Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/nehaghosh/campus_lost_found.git
   cd campus_lost_found
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

4. **(Optional) Load sample seed data**
   ```bash
   python seed_data.py
   ```

5. **Run the development server**
   ```bash
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.

---

## 🧪 Running Tests

```bash
python manage.py test
```
