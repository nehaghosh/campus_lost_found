# Software Requirements Specification (SRS)

**Project Name:** Campus Lost & Found Portal  
**Course Code:** INT253  
**Course Name:** Django  
**Student Name:** NEHA GHOSH  
**Student Registration Number:** 12321763  
**Prepared for:** Continuous Assessment 3  
**Semester / Term:** Spring 2025  

---

## Revision History

| Version | Date | Author | Description |
| :--- | :--- | :--- | :--- |
| 1.0 | 2025-04-01 | NEHA GHOSH | Initial SRS draft for Campus Lost & Found Portal (INT253 CA3) |
| 1.1 | 2026-12-04 | NEHA GHOSH | Updated with two-way matching, security hardening, and DFD models |

---

## Table of Contents

1. **Introduction**
   - 1.1 Purpose
   - 1.2 Scope
   - 1.3 Definitions, Acronyms, and Abbreviations
   - 1.4 References
   - 1.5 Overview
2. **General Description**
   - 2.1 Product Perspective
   - 2.2 Product Functions
   - 2.3 User Characteristics
   - 2.4 General Constraints
   - 2.5 Assumptions and Dependencies
3. **Specific Requirements**
   - 3.1 External Interface Requirements
   - 3.2 Functional Requirements
   - 3.5 Non-Functional Requirements
   - 3.7 Design Constraints
   - 3.9 Other Requirements
4. **Analysis Models**
   - 4.1 Data Flow Diagrams (DFD)
5. **GitHub Link**
6. **Deployed Link**
7. **Client Approval Proof**
8. **Client Location Proof**
9. **Transaction ID Proof**
10. **Email Acknowledgement**
11. **GST No.**
- **A. Appendices**

---

## 1. Introduction

### 1.1 Purpose
The purpose of this Software Requirements Specification (SRS) is to define the functional, non-functional, interface, and architectural requirements for the **Campus Lost & Found Portal**, a web-based application built with Python and Django. This document is prepared for **Continuous Assessment 3 (INT253 – Django)** and serves as a complete reference for evaluators, instructors, and developers to understand, verify, and test the system.

### 1.2 Scope
The **Campus Lost & Found Portal** is a centralized web application designed for college students, faculty, and campus staff to report lost and found belongings, search active listings, submit verified ownership claims or found-item notices, and coordinate safe item recovery.

- **What the system will do:**
  - Authenticate users via registration, login, and logout using Django's built-in authentication system.
  - Allow users to report **Lost** items and **Found** items (with category, date, campus location, storage location, description, and optional photo up to 5 MB).
  - Provide a paginated card-based **Browse Items** page with search by item name and filters for category, type (Lost/Found), and status (Active/Recovered).
  - Support **two-way matching**: owners can claim `FOUND` items ("This is Mine"), finders can notify owners on `LOST` items ("I Found This Item!"), and the system suggests matching opposite-type listings.
  - Protect user privacy by unlocking contact details (Handover Card) only after the item reporter accepts a request.
  - Provide **My Reports** (edit active reports, delete reports, mark as recovered, review incoming requests) and **My Claims** (track Pending/Accepted/Rejected requests).
- **What the system will not do:**
  - It does not process financial payments, courier shipping, or external SMS/email gateway notifications.
  - It does not expose user phone numbers or emails publicly on browse listings.

### 1.3 Definitions, Acronyms, and Abbreviations
- **SRS:** Software Requirements Specification
- **MVT:** Model-View-Template (Django architectural pattern)
- **ORM:** Object-Relational Mapping
- **CSRF:** Cross-Site Request Forgery
- **DFD:** Data Flow Diagram
- **CRUD:** Create, Read, Update, Delete
- **Active Item:** A lost or found listing that has not yet been recovered.
- **Recovered Item:** A listing whose ownership/return has been confirmed and closed.
- **Ownership Claim:** A request submitted by a student claiming a `FOUND` item with proof of ownership.
- **Found Notice:** A notification submitted by a finder on an existing `LOST` item report.

### 1.4 References
1. *IEEE Std 830-1998 — IEEE Recommended Practice for Software Requirements Specifications*, IEEE Computer Society.
2. *Django Documentation (Authentication, ORM, Forms, Security)* — Django Software Foundation ([https://docs.djangoproject.com/](https://docs.djangoproject.com/)).
3. *Bootstrap 5.3 Documentation* — Bootstrap Team ([https://getbootstrap.com/](https://getbootstrap.com/)).
4. *SQLite Documentation* — SQLite Consortium ([https://www.sqlite.org/docs.html](https://www.sqlite.org/docs.html)).

### 1.5 Overview
The remainder of this SRS is organized as follows:
- **Section 2** presents the general product perspective, core functions, user roles, constraints, and assumptions.
- **Section 3** specifies external interfaces, detailed functional requirements (with inputs, processing, outputs, and error handling), non-functional requirements, and design constraints.
- **Section 4** provides Data Flow Diagrams (Level 0 and Level 1) illustrating system data movement.
- **Sections 5–11 & Appendices** contain project links, verification placeholders, database schema summary, and URL endpoints.

---

## 2. General Description

### 2.1 Product Perspective
In most colleges, lost and found items are managed informally through notice boards, WhatsApp groups, or isolated security desks, leading to low recovery rates and privacy risks when students post personal phone numbers publicly. The **Campus Lost & Found Portal** replaces these scattered channels with a structured, searchable, and privacy-preserving Django web application backed by SQLite.

### 2.2 Product Functions
1. **User Authentication & Session Management:** Student registration, login, and POST-only logout.
2. **Dashboard Overview:** Live counts of active lost items, active found items, recovered items, user active reports, pending incoming request alerts, and recent listings.
3. **Lost & Found Reporting:** Separate forms for reporting missing items and found items (including current storage location).
4. **Browse, Search & Filtering:** Paginated listings with keyword search by item name and filters by category, type, and status.
5. **Two-Way Claim & Handover System:** Ownership claims on found items, found-item notices on lost items, similar-item suggestions, and accept/reject verification workflow.
6. **Personal Management:** "My Reports" (edit, delete, mark recovered, review requests) and "My Claims" (track status and view unlocked handover contacts).

### 2.3 User Characteristics
- **Primary Users (Students & Staff):** College students and campus personnel with basic web browsing skills. They use the portal to report lost items, log found items, and submit/review claims.
- **System Administrator (Evaluator / Staff):** Uses Django's built-in `/admin/` interface to inspect, filter, and moderate `Item` and `Claim` records if needed.

### 2.4 General Constraints
- Built strictly with Python, Django, SQLite, HTML, CSS, Bootstrap 5, and vanilla JavaScript (no React, Node.js, or external REST API services).
- Image uploads are limited to 5 MB per file and validated using Pillow.
- Media files are stored locally on the server filesystem under `media/`.

### 2.5 Assumptions and Dependencies
- Users have a modern web browser with JavaScript and cookies enabled for session authentication and CSRF protection.
- Python 3.x, Django, and Pillow are installed in the hosting/development environment.
- Bootstrap 5.3 CSS/JS and Bootstrap Icons load from CDN (with internet access) or local static fallbacks.

---

## 3. Specific Requirements

### 3.1 External Interface Requirements

#### 3.1.1 User Interfaces
- Responsive web interface styled with Bootstrap 5.3 and custom university-themed CSS (`portal/static/portal/css/style.css`).
- Consistent top navigation bar with links to Dashboard, Browse Items, Report Lost, Report Found, My Reports, My Claims, and User Dropdown (with POST Logout).
- Card-based item grid on Dashboard and Browse pages with status badges (`Lost`, `Found`, `Recovered`) and fallback placeholders when no image is uploaded.
- Django flash message alerts (`success`, `danger`, `warning`, `info`) for immediate user feedback.

#### 3.1.2 Hardware Interfaces
- Client-side: Any desktop, laptop, tablet, or smartphone capable of running a standard web browser.
- Server-side: Standard x86/ARM machine running Python/Django with local disk storage for SQLite (`db.sqlite3`) and uploaded media files.

#### 3.1.3 Software Interfaces
- **Backend Framework:** Django (Python) using MVT architecture.
- **Database:** SQLite 3 via Django ORM.
- **Image Processing:** Pillow library for `ImageField` validation.
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons 1.11.

#### 3.1.4 Communications Interfaces
- Standard HTTP/HTTPS protocol over TCP/IP.
- Form submissions use HTTP `POST` with Django CSRF tokens; browsing/filtering uses HTTP `GET` query parameters.

---

### 3.2 Functional Requirements

#### 3.2.1 User Authentication (Registration, Login, Logout)
- **3.2.1.1 Introduction:** Restricts portal features to authenticated users and manages user sessions using Django's built-in `User` model.
- **3.2.1.2 Inputs:** Username, First Name, Last Name, Email, Password, Confirm Password (Registration); Username and Password (Login).
- **3.2.1.3 Processing:**
  - Registration validates unique email, password strength (`min_length=6` + `validate_password`), and password confirmation, hashes the password via `set_password()`, and logs the user in.
  - Login authenticates credentials via `UserLoginForm`, validates `next` redirect URLs with `url_has_allowed_host_and_scheme()` to prevent open redirects, and redirects to the Dashboard.
  - Logout accepts only `POST` requests (`@require_POST`) and clears the session.
- **3.2.1.4 Outputs:** Authenticated session, redirect to `dashboard` (or `login` on logout), and flash confirmation message.
- **3.2.1.5 Error Handling:** Displays field-level errors for duplicate emails, weak/mismatched passwords, or invalid login credentials.

#### 3.2.2 Dashboard Overview
- **3.2.2.1 Introduction:** Provides logged-in users with a real-time summary of campus lost/found activity and quick navigation.
- **3.2.2.2 Inputs:** Authenticated user session (`request.user`).
- **3.2.2.3 Processing:** Queries counts of active lost items, active found items, recovered items, user's active reports, user's submitted claims, pending incoming requests, and the 6 most recent items.
- **3.2.2.4 Outputs:** Rendered `dashboard.html` with metric cards, pending request alert banner (if `incoming_pending_claims > 0`), quick-action buttons, and recent item cards.
- **3.2.2.5 Error Handling:** Unauthenticated users are redirected to `/login/`.

#### 3.2.3 Report Lost & Found Items
- **3.2.3.1 Introduction:** Enables users to submit missing or found belongings into the portal.
- **3.2.3.2 Inputs:** Item Name (`title`), Category, Description, Location, Date (`item_date`), Current Storage Location (required for Found items), and optional Image (`<= 5 MB`).
- **3.2.3.3 Processing:** Validates non-future `item_date` and image size; assigns `item.user = request.user`, sets `item_type` (`LOST` or `FOUND`) and `status = 'ACTIVE'`, and saves to SQLite.
- **3.2.3.4 Outputs:** New `Item` record in database, success message, and redirect to the item's detail page.
- **3.2.3.5 Error Handling:** Re-renders the form with validation errors if required fields are blank, date is in the future, or image exceeds 5 MB.

#### 3.2.4 Browse, Search, and Filter Items
- **3.2.4.1 Introduction:** Allows users to discover and filter reported items.
- **3.2.4.2 Inputs:** `GET` parameters: `q` (item name keyword), `category`, `type` (`ALL`/`LOST`/`FOUND`), `status` (`ACTIVE`/`RECOVERED`/`ALL`), and `page`.
- **3.2.4.3 Processing:** Applies `title__icontains` for search, filters by category/type/status using Django ORM, and paginates results at 9 items per page (`Paginator`).
- **3.2.4.4 Outputs:** Paginated card grid showing image/placeholder, badge, title, category, location, date, and "View Details" button.
- **3.2.4.5 Error Handling:** Displays a friendly "No items found matching your filters" state with a Reset Filters button when result count is 0.

#### 3.2.5 Item Details & Two-Way Claim / Found Notice Workflow
- **3.2.5.1 Introduction:** Displays full item details, suggests matching opposite-type items, and handles both Ownership Claims (on `FOUND` items) and Found Notices (on `LOST` items).
- **3.2.5.2 Inputs:** `proof_description`, `storage_location` (required for Found Notices), optional `proof_image` (`<= 5 MB`), `contact_phone` (7–15 digits), and optional `contact_email`.
- **3.2.5.3 Processing:**
  - `can_be_claimed_by(user)` blocks self-claims (`item.user == user`), requests on `RECOVERED` items, and duplicate `PENDING` requests by the same user.
  - Saves `Claim` with `claim_type='OWNERSHIP'` or `'FOUND_NOTICE'` and `status='PENDING'`.
- **3.2.5.4 Outputs:** Saved `Claim` record and status banner on the item detail page.
- **3.2.5.5 Error Handling:** Invalid submissions re-render `item_detail.html` with bound form data and inline field errors so user input is not lost.

#### 3.2.6 Claim Review, Approval, Rejection & Handover
- **3.2.6.1 Introduction:** Allows the original item reporter to verify incoming claims/found notices and coordinate secure handover.
- **3.2.6.2 Inputs:** `POST` action to `/claim/<claim_id>/accept/` or `/claim/<claim_id>/reject/` (with optional `rejection_reason`).
- **3.2.6.3 Processing:**
  - Verifies `item.user == request.user`.
  - Uses `transaction.atomic()` and `select_for_update()` to prevent race conditions.
  - On **Accept** (only when `item` is `ACTIVE` and `claim` is `PENDING`): sets `claim.status = 'ACCEPTED'`, sets `item.status = 'RECOVERED'`, and auto-rejects all other `PENDING` claims on that item.
  - On **Reject** (only when `claim` is `PENDING`): sets `claim.status = 'REJECTED'` and saves `rejection_reason`.
- **3.2.6.4 Outputs:** Unlocks the **Handover Contact Card** exclusively for the item reporter and accepted claimant; displays status updates in **My Reports** and **My Claims**.
- **3.2.6.5 Error Handling:** Unauthorized users are redirected with an error message; attempts to accept on recovered items or reject already-accepted claims are blocked with warnings.

#### 3.2.7 My Reports & My Claims Management
- **3.2.7.1 Introduction:** Gives users full control over their own reports and submitted claims.
- **3.2.7.2 Inputs:** Filter tabs (`ALL`, `ACTIVE`, `RECOVERED`, `LOST`, `FOUND`) and `POST` actions for Edit, Delete, or Mark as Recovered.
- **3.2.7.3 Processing:** Enforces `item.user == request.user`; prevents editing `RECOVERED` items; `mark_recovered_view` sets `status='RECOVERED'` and closes pending requests atomically.
- **3.2.7.4 Outputs:** Updated report list/table or claim status cards.
- **3.2.7.5 Error Handling:** Unauthorized access redirects with an authorization error message.

---

### 3.5 Non-Functional Requirements

#### 3.5.1 Performance
- Page responses for dashboard, browse, and item details shall render within **1 second** under normal campus load using `select_related('user')` to avoid N+1 queries and `Paginator` (9 items/page) to bound DOM size.

#### 3.5.2 Reliability
- Atomic database transactions (`transaction.atomic()` + `select_for_update()`) guarantee that two claims cannot be accepted concurrently on the same item.
- Verified by **12 automated unit tests** (`python manage.py test`) covering auth, validation, permissions, and claim state transitions.

#### 3.5.3 Availability
- Designed for continuous availability during college hours when hosted on a cloud WSGI server or local campus server.

#### 3.5.4 Security
- All application routes (except `/login/`, `/register/`, and `/admin/`) require authentication (`@login_required`).
- All `POST` forms include Django CSRF protection (`{% csrf_token %}`).
- Passwords are salted and hashed using Django's PBKDF2 password hasher.
- Open redirects on login are blocked via `url_has_allowed_host_and_scheme()`.
- Personal contact details (phone/email) remain hidden until a claim is explicitly accepted.

#### 3.5.5 Maintainability
- Modular Django MVT structure separating `models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, and template inheritance via `base.html`.

#### 3.5.6 Portability
- Cross-platform Python/Django codebase using SQLite (`db.sqlite3`), runnable on Windows, macOS, and Linux without external database servers.

---

### 3.7 Design Constraints
- Must use Django's built-in `User` model rather than a custom user model.
- Must use SQLite as the database engine.
- Must not depend on external JavaScript frameworks (React/Angular/Vue) or paid external APIs.

### 3.9 Other Requirements
- Uploaded images must not exceed 5 MB and must be valid image formats supported by Pillow.
- Future incident dates are disallowed on all item reports.

---

## 4. Analysis Models

### 4.1 Data Flow Diagrams (DFD)

#### Level 0 DFD (Context Diagram)
```mermaid
flowchart LR
    Student["Student / Staff (User)"] -->|"Register / Login, Report Lost or Found, Search, Submit Claim / Found Notice"| System(("Campus Lost & Found Portal"))
    System -->|"Listings, Match Suggestions, Claim Status, Unlocked Handover Contacts"| Student
    Admin["Campus Admin"] -->|"Moderate Items & Claims"| System
    System -->|"Reports & Audit Logs"| Admin
```

#### Level 1 DFD (Core Processes & Data Stores)
```mermaid
flowchart TD
    User["Authenticated User"] -->|"1. Credentials"| P1(("1.0 Auth & Session"))
    P1 <-->|"Read/Write User"| D1[("D1: auth_user")]

    User -->|"2. Lost/Found Details + Photo"| P2(("2.0 Report Management"))
    P2 <-->|"Create/Edit/Delete Item"| D2[("D2: portal_item")]

    User -->|"3. Search Name & Filters"| P3(("3.0 Browse & Matching"))
    D2 -->|"Active Items & Opposite Matches"| P3
    P3 -->|"Paginated Results"| User

    User -->|"4. Proof / Found Notice"| P4(("4.0 Claim & Handover"))
    P4 <-->|"Create/Update Claim"| D3[("D3: portal_claim")]
    P4 -->|"Update Status to RECOVERED"| D2
    P4 -->|"Unlocked Handover Contact Card"| User
```

---

## 5. GitHub Link
`[Insert your GitHub Repository URL here — e.g., https://github.com/<username>/campus_lost_found]`

## 6. Deployed Link
`[Insert your Live Deployed URL here — e.g., Render / PythonAnywhere / Cloudflare Tunnel URL]`

## 7. Client Approval Proof
`[Attach screenshot or signed approval from faculty/client if applicable, or mark N/A for academic CA project]`

## 8. Client Location Proof
`[Attach proof of campus/client location if required by course rubric, or mark N/A]`

## 9. Transaction ID Proof
`[N/A — Free & Open-Source Academic Project / No Monetary Transaction]`

## 10. Email Acknowledgement
`[Attach confirmation email screenshot if applicable]`

## 11. GST No.
`[N/A — Academic Student Project]`

---

## A. Appendices

### A.1 Appendix 1: Database Schema Summary
- **`Item` (`portal_item`):** `id`, `user_id (FK)`, `title`, `category`, `description`, `item_type (LOST/FOUND)`, `location`, `item_date`, `storage_location`, `image`, `status (ACTIVE/RECOVERED)`, `created_at`, `updated_at`.
- **`Claim` (`portal_claim`):** `id`, `item_id (FK)`, `claimant_id (FK)`, `claim_type (OWNERSHIP/FOUND_NOTICE)`, `proof_description`, `storage_location`, `proof_image`, `contact_phone`, `contact_email`, `status (PENDING/ACCEPTED/REJECTED)`, `rejection_reason`, `created_at`, `updated_at`.

### A.2 Appendix 2: URL Endpoints & Test Verification
- **Main URLs:** `/`, `/register/`, `/login/`, `/logout/`, `/browse/`, `/report-lost/`, `/report-found/`, `/item/<pk>/`, `/item/<pk>/claim/`, `/item/<pk>/edit/`, `/item/<pk>/delete/`, `/item/<pk>/recover/`, `/item/<pk>/claims/`, `/claim/<claim_id>/accept/`, `/claim/<claim_id>/reject/`, `/my-reports/`, `/my-claims/`, `/admin/`.
- **Automated Test Verification:** `python manage.py test` — **12 unit tests passing**.
