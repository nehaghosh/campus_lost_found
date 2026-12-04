# Campus Lost & Found Portal 🎓

A full-stack campus web application built with **Python, Django, SQLite, and Bootstrap 5**. It connects college students, faculty, and campus staff to report missing items, log found belongings, submit verified ownership claims, and coordinate safe handovers.

---

## 📊 Project Workflow Flowchart

```mermaid
flowchart TD
    A["Student Visits Portal"] --> B{"Authenticated?"}
    B -- "No" --> C["Register or Login"]
    C --> D["Dashboard"]
    B -- "Yes" --> D

    D --> E["Report Lost Item"]
    D --> F["Report Found Item"]
    D --> G["Browse & Search by Item Name"]

    G --> H["View Item Details"]
    H --> I{"Item Type?"}

    I -- "FOUND Item" --> J["Owner clicks 'This is Mine'<br/>Submits Proof & Contact"]
    I -- "LOST Item" --> K["Finder clicks 'I Found This Item!'<br/>Submits Storage Location & Contact"]

    J --> L["Original Reporter Reviews in 'My Reports'"]
    K --> L

    L --> M{"Accept or Reject?"}
    M -- "Accept" --> N["Item Marked RECOVERED<br/>Other Pending Requests Auto-Rejected"]
    N --> O["Secure Handover Card Unlocked<br/>(Verified Contact Details Shared)"]
    M -- "Reject" --> P["Request Closed with Note<br/>Item Remains ACTIVE"]
```

---

## ⚙️ How the Project Works

### 1. Authentication & Access Control
- Built on Django's built-in `User` model (`django.contrib.auth`).
- Users register with username, first/last name, unique email, and a validated password (minimum 6 characters, checked via Django password validators).
- All portal views are protected with `@login_required`, login redirects validate target URLs against the allowed host, and logout requires a `POST` request with CSRF protection.

### 2. Dashboard
- Displays live campus metrics: **Active Lost Items**, **Active Found Items**, **Recovered Belongings**, and the user's own **Active Reports**.
- Shows an alert banner whenever incoming ownership claims or found-item notices need review.
- Lists the 6 most recently reported items with quick links to report or browse.

### 3. Reporting Lost & Found Items
- **Report Lost:** Captures item name, category, description, campus location, date lost (validated against future dates), and an optional photo (up to 5 MB).
- **Report Found:** Captures the same details plus **Current Storage Location** (e.g., *Central Library Security Desk* or *With Finder*).
- Owners can edit their active reports, delete them with confirmation, or mark them as **Recovered** directly if found offline.

### 4. Browse, Search & Smart Matching
- **Browse Items** displays a paginated (9 items/page) card grid of listings.
- Users can search strictly by **item name** (`title__icontains`) and filter by **Category**, **Type** (`Lost` / `Found`), and **Status** (`Active` / `Recovered`).
- Every item detail page automatically runs **opposite-type matching** (`LOST` ↔ `FOUND`) to suggest active listings with matching keywords or categories.

### 5. Two-Way Claim & Secure Handover System
- **Direction 1 — Claiming a Found Item (`OWNERSHIP`):** A student who lost an item clicks **This is Mine** on a `FOUND` listing and provides proof of ownership (distinctive marks, serial number, wallpaper, optional proof image) and a validated contact phone number.
- **Direction 2 — Reporting a Found Match on a Lost Item (`FOUND_NOTICE`):** A student who finds an item listed as `LOST` clicks **I Found This Item!** directly on that post, enters where it is stored, and sends their contact info to the owner—avoiding duplicate disconnected posts.
- **Verification & Privacy:** Phone numbers and emails are never shown publicly. Only the original reporter can accept or reject requests (protected by `@transaction.atomic` and `select_for_update()` to prevent race conditions). Accepting a request marks the item `RECOVERED`, auto-rejects competing pending requests, and unlocks the **Handover Card** for both parties.

---

## 🗄️ Database Models (`portal/models.py`)

```mermaid
erDiagram
    User ||--o{ Item : "reports"
    User ||--o{ Claim : "submits"
    Item ||--o{ Claim : "receives"

    Item {
        int id PK
        int user_id FK
        string title
        string category
        text description
        string item_type "LOST / FOUND"
        string location
        date item_date
        string storage_location
        image image
        string status "ACTIVE / RECOVERED"
        datetime created_at
        datetime updated_at
    }

    Claim {
        int id PK
        int item_id FK
        int claimant_id FK
        string claim_type "OWNERSHIP / FOUND_NOTICE"
        text proof_description
        string storage_location
        image proof_image
        string contact_phone
        string contact_email
        string status "PENDING / ACCEPTED / REJECTED"
        text rejection_reason
        datetime created_at
        datetime updated_at
    }
```

---

## 📁 Project Structure

```text
campus_lost_found/
├── campus_lost_found/      # Project settings, root URLs, WSGI/ASGI
├── portal/
│   ├── migrations/         # Database schema migrations
│   ├── static/portal/css/  # Custom stylesheet
│   ├── templates/portal/   # Bootstrap 5 HTML templates extending base.html
│   ├── admin.py            # Django Admin configuration
│   ├── forms.py            # ModelForms & input/file/phone validators
│   ├── models.py           # Item & Claim ORM models
│   ├── tests.py            # Automated unit & security tests
│   ├── urls.py             # App URL routing
│   └── views.py            # MVT view controllers & atomic claim logic
├── manage.py
├── requirements.txt
├── seed_data.py            # Optional sample data loader
└── INT253_SRS_Campus_Lost_Found.md   # IEEE Software Requirements Specification
```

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
