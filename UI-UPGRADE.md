# Class Assignment Help — Week 1 frontend upgrade

This is an **overlay of presentation files**, not a fresh Django project. It is designed for the previously delivered Week 1 starter. It leaves your existing `.env`, SQLite database, superuser, migrations, Python code, dependency versions and virtual environment untouched.

## Installation (Windows PowerShell)

1. Stop Django with Ctrl+C. Make sure your current directory contains the existing `manage.py`.
2. Download the upgrade ZIP. Optional: copy your existing template and static directories to a safe folder outside the project if you have modified them.
3. From the existing project directory run:

```powershell
Expand-Archive -Path "$HOME\Downloads\class_assignment_help_ui_upgrade.zip" -DestinationPath . -Force
python manage.py check
python manage.py test
python manage.py runserver
```

Use the real download location if you saved the file elsewhere. The 29 original tests should pass. Visit http://127.0.0.1:8000/ and refresh the browser with Ctrl+F5.

## What's changed

- Responsive public website with an original educational brand treatment, study photo, proposed service overview, learning-request journey and expandable FAQs.
- More consistent login, account overview, orders, payments, contact, and restricted management dashboard design.
- Sticky responsive navigation, smooth section scrolling, native links, button hover states, subtle progressive page transitions and reduced-motion support.
- Accessible show/hide password control. Existing Django session authentication, server-validated `next` redirects, CSRF-protected POST login/logout, permission checks and security defaults are unchanged.
- All visual assets are local. Photo credit and source are in `static/images/PHOTO_CREDIT.txt`.

This is still Week 1: final services/pricing, contact forms, public registration, file uploads, orders and payment processing are not implemented. The listed support areas and proposed workflow are illustrative, subject to the company's confirmation. No fake testimonials, success metrics, prices or real transaction data were added.

The custom dashboard was restyled; Django's built-in admin retains its original interface. Full-page cross-document transitions are progressive enhancement for supporting browsers; other browsers use normal reliable navigation and the CSS entry transition. There are no timer-based redirects.

## Verification

The upgrade was checked in the original starter using the exact dependency versions. The original 29 automated tests passed, Django checks found no issues, migration drift check returned no changes, and static collection succeeded. The UI was tested in Chromium at 1440, 390 and 320 px viewport widths. The tested workflows include login returning to a requested protected page, password visibility, sign-out, mobile navigation, expandable FAQs, support image loading, no-JavaScript login and reduced-motion preferences.

Before committing, re-run these checks in your Windows environment. No GitHub remote action has been performed.
