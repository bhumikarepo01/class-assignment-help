# Class Assignment Help Redesign

A modular Django web application for academic guidance and educational project support. The platform provides a responsive public website, service and pricing information, customer accounts, a customer workspace, contact enquiries, customer enquiry tracking, and an administration dashboard.

**Current milestone:** Week 2 — common website layout and home page redesign, building on the Week 1 Django foundation.

**GitHub repository:** [bhumikarepo01/class-assignment-help](https://github.com/bhumikarepo01/class-assignment-help)

**Week 1 submission:** Completed and reviewed by the company. The Week 1 source was pushed to GitHub on `main` (commit `b292120`, `Complete Week 1 Django foundation and enquiry tracking`). A separate clean-clone setup also passed all 68 tests. The company review confirmed the six apps, routing, SQLite, shared templates, authentication, permissions, dependency pins, ignore rules, and test documentation. Its requested README submission-status correction is incorporated here.

**Week 2 milestone:** This source revision includes the Week 2 implementation and automated tests. The repository's branch and commit history provide the evidence of publication; verify that the Week 2 revision is present on the company's submission branch.

**Development status:** This is a development release. The public pricing page explains how to request pricing information; fixed prices, a managed service catalogue, assignment ordering, secure assignment uploads, and payment processing are planned for future milestones. The project is not yet configured or audited for public production deployment.

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3.14.3 |
| Backend | Django 5.2.20 LTS |
| API foundation | Django REST Framework 3.18.3 |
| Environment configuration | django-environ 0.14.0 |
| Database | SQLite (development and testing) |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5.3.8 (locally bundled) |
| Authentication | Django sessions and a custom email-based user model |
| Version control | Git and GitHub |

The versions above reflect the documented Windows development environment. Install the pinned dependencies in `requirements.txt` rather than choosing package versions independently.

## Implemented features

### Public website

- Reusable base layout, navigation/header and footer using Django template inheritance and includes.
- Responsive redesigned homepage with an academic-support banner, introduction, service highlights, a how-it-works process, academic support benefits, customer workspace links, pricing call-to-action, contact entry points, and six expandable FAQs.
- Dedicated services page with a responsive text-and-image hero and planned programming, coursework and project-feedback support areas.
- Dedicated pricing information page with a quotation/enquiry call-to-action; no fabricated rates or availability claims.
- Public registration and sign-in links; signed-in users can access their account workspace and personal enquiries.
- Shared navigation with active page indication, and links between the home, services, pricing and contact pages.
- Contact form accepting a full name, email address, subject, and enquiry description.
- Anonymous and authenticated contact submissions, form validation, and a live message character counter.
- Custom 403 and 404 error pages.
- Locally served stylesheets, scripts, Bootstrap assets, and images.

### Customer panel

- Public customer registration and email-based sign-in.
- Password validation, secure password hashing, and POST-based sign-out.
- Customer overview displaying account details.
- My Enquiries page with statistics for total, new, in-progress, and resolved enquiries.
- Enquiry history with pagination and individual enquiry detail pages.
- Dedicated authenticated order and payment pages prepared for future implementation.

### Administration

- Superuser-only management dashboard with database-backed customer and enquiry statistics.
- Customized Django administration interface.
- Customer management with restricted user and group privilege administration.
- Enquiry management with search, status/date filters, and read-only original submission details.
- Authorized administrators can update enquiry status and add or edit an administrator response.

## Customer enquiry tracking and management

### Workflow

1. A visitor submits an enquiry through the contact form.
2. The application validates and saves the enquiry with the initial status **New**.
3. If the visitor is authenticated, the application associates the enquiry with the signed-in account. Anonymous enquiries remain unassigned.
4. An authorized administrator reviews the enquiry in Django admin and may update its status or administrator response.
5. The associated customer opens My Enquiries to view the current information and any response. Changes are visible when the customer opens or refreshes the page.

### Enquiry information

| Field | Purpose |
| --- | --- |
| Reference | A readable identifier such as `ENQ-000001`, derived from the database primary key |
| Customer | Optional relationship to the authenticated account |
| Full name and email | Contact details provided with the enquiry |
| Subject | Short summary of the problem |
| Description | Enquiry message, limited to 3,000 characters through the form |
| Status | New, In Progress, or Resolved |
| Administrator response | Optional response, limited to 5,000 characters through the admin form |
| Created and updated dates | Submission time and most recent record update time |

The customer relationship is established on the server using the authenticated session, not a submitted customer ID or email address. Existing anonymous records are not retroactively linked to accounts by matching email addresses. If an associated account is deleted, the relationship becomes null and the enquiry record is retained.

Each customer can access only their own enquiries. An attempt to open another customer's enquiry or an unassigned enquiry returns HTTP 404. The enquiry reference is an identifier, not a secret or access token.

The current implementation stores one editable administrator response and the current status per enquiry. It does not provide a conversation thread, an immutable status-change history, real-time notifications, or customer access to anonymous enquiries.

## Project structure

```text
class_assignment_help/
├── config/                 # Settings, root URLs, ASGI and WSGI
├── content/                # Public website, service and pricing information
│   ├── templates/content/
│   │   ├── home.html
│   │   ├── services.html
│   │   └── pricing.html
│   ├── urls.py
│   ├── views.py
│   └── test_week2.py         # Week 2 website regression tests
├── customers/              # Custom user model, registration, authentication
├── orders/                 # Future assignment order workflows
├── dashboard/              # Superuser management dashboard and statistics
├── payments/               # Future payment workflows
├── contact/                # Enquiry submission, tracking, responses and tests
│   ├── migrations/
│   ├── templates/contact/
│   │   ├── index.html
│   │   ├── my_enquiries.html
│   │   └── enquiry_detail.html
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   ├── test_contact_enquiry.py
│   ├── test_enquiry_tracking.py
│   └── test_enquiry_admin.py
├── templates/              # Shared base, layouts, navbar, footer and errors
├── static/
│   ├── css/                # Shared and page-specific styles (home.css, public-pages.css, etc.)
│   ├── js/
│   ├── images/             # Website photography and image credits
│   └── vendor/bootstrap/   # Version-pinned local Bootstrap assets
├── media/                  # Public media only
├── private_media/          # Reserved private storage, no public URL
├── scripts/
│   └── setup_env.py        # Generates local environment configuration
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

The six domain apps have separate application configuration, URLs, views, models, tests, migrations, and namespaced templates. Shared layouts and components live in the project-level templates directory, including `base.html`, `includes/navbar.html`, and `includes/footer.html`. The public services and pricing pages are rendered by the content app using named URLs; they accept GET and HEAD requests. Placeholder business models and views are intentional until order, payment, and managed pricing requirements are defined.

The local virtual environment, SQLite database, secret environment file, collected static files, and uploaded media are excluded from version control. Empty media directory markers are tracked.

## Local setup (Windows PowerShell)

### 1. Obtain the project

Clone the project repository:

```powershell
git clone https://github.com/bhumikarepo01/class-assignment-help.git
cd class-assignment-help
```

Alternatively, if you already have the source code, open its existing folder in VS Code. Run all commands from the directory containing `manage.py`.

Do not copy an existing `.env`, real database, uploaded media, or virtual environment from another installation.

### 2. Create the virtual environment and install dependencies

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install -r requirements.txt
python -m pip check
```

If PowerShell blocks script activation, select `.venv\Scripts\python.exe` as the Python interpreter in VS Code, or run commands using `.\.venv\Scripts\python.exe` in place of `python`. Do not weaken machine-wide execution policy. The remaining instructions assume the virtual environment is activated.

### 3. Configure the environment and database

```powershell
python scripts/setup_env.py
python manage.py check
python manage.py migrate
```

The setup script creates a local `.env` containing a randomly generated secret key, development DEBUG settings, and localhost-only allowed hosts. It does not overwrite an existing file or display the secret. `.env.example` documents the required variables without real credentials.

All required migrations are included in the source code, including the custom user model and the customer relationship and administrator response fields for contact enquiries. A fresh installation requires `migrate`, not `makemigrations`.

Never commit `.env` or reuse development credentials in production.

### 4. Create a local administrator account

```powershell
python manage.py createsuperuser
```

Follow the prompts using your own email address and a strong, unique password. No real administrator or customer account credentials are distributed with the source. Register a separate normal customer account through the website to test the customer workflow.

### 5. Start the website

```powershell
python manage.py runserver
```

Keep the terminal running and open <http://127.0.0.1:8000/>. The Django development server is for local development only.

## Application routes and access

| URL | Purpose | Access |
| --- | --- | --- |
| `/` | Redesigned public homepage | Public |
| `/services/` | Academic support areas | Public; GET/HEAD only |
| `/pricing/` | Pricing information and quotation enquiry | Public; GET/HEAD only |
| `/contact/` | Submit a contact enquiry | Public; ownership recorded for signed-in visitors |
| `/account/register/` | Customer registration | Public |
| `/account/login/` | Email-based sign-in | Public |
| `/account/logout/` | Session sign-out | POST only, CSRF-protected |
| `/account/` | Customer account overview | Authenticated |
| `/contact/my-enquiries/` | Personal enquiry history and statistics | Authenticated; own records only |
| `/contact/my-enquiries/<id>/` | Enquiry details and administrator response | Authenticated; record owner only |
| `/orders/` | Future assignment order workspace | Authenticated |
| `/payments/` | Future payment workspace | Authenticated |
| `/dashboard/` | Management dashboard | Superuser only |
| `/admin/` | Django administration | Active staff; model permissions enforced |
| `/admin/contact/contactenquiry/` | Admin enquiry listing and management | Authorized staff or superusers |

The Django admin user/group privilege-management policy is restricted to superusers. Staff members with enquiry view-only permission cannot modify enquiries; staff members with the relevant change permission can manage enquiry status and responses.

## Testing and verification

In the activated environment, run:

```powershell
python -m pip check
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python manage.py test --verbosity 1
python manage.py collectstatic --noinput
```

`collectstatic` writes to the locally generated, ignored `staticfiles/` directory. Django tests run against a separate temporary database rather than the normal development database.

### Recorded automated test results

Week 1 baseline: 68 tests passed, including a separate clean-clone verification.

The recorded Week 2 full regression run on 29 December 2026 reported:

```text
Ran 76 tests in 25.903s
OK
```

| Test group | Passed |
| --- | ---: |
| Existing project foundation, authentication, contact and dashboard tests | 47 |
| Customer enquiry tracking tests | 12 |
| Administrator enquiry management tests | 9 |
| Week 2 public website regression tests | 8 |
| **Total** | **76** |

**Recorded result:** 76 passed, 0 failures, 0 errors. The eight additional tests check public routes, shared template inheritance, required homepage sections, homepage links, the six FAQ entries, static assets, read-only service/pricing routes, and anonymous access protection for the order workspace.

The Week 2 targeted tests can also be run independently:

```powershell
python manage.py test content.test_week2 --verbosity 2
```

The recorded full-run duration above precedes the addition of the services hero photograph. The new asset was added to the static-asset test list, and the developer subsequently reported completion of final system, dependency, static delivery and regression checks.

The Week 1 automated suite covers application registration and URLs, template loading, authentication and password validation, safe redirects, private page access, CSRF, contact submission, enquiry ownership, anonymous enquiry isolation, protected-field manipulation, pagination, empty states, administrator permissions, invalid statuses, response length validation, response rendering and HTML escaping.

Week 1 development checks also confirmed that the homepage and public assets were reachable, anonymous visitors were redirected from protected pages, and a harmless file in public media was accessible while private-media test paths returned 404. These checks describe local development behaviour, not a production security assessment.

A Week 2 pricing-template regression (the missing `static` template tag library) was fixed and retested; all eight Week 2 tests then passed. Re-run the complete suite on any new source revision.

### Manual acceptance checklist

#### Week 2 — Public website and shared layout

- [ ] Open home, services, pricing and contact pages and verify shared header, navigation, footer and styles.
- [ ] Follow home page and footer links, registration/login CTAs, pricing and contact links, and the order workspace link.
- [ ] As an anonymous visitor, confirm the order workspace redirects to sign-in.
- [ ] Expand and collapse all six FAQs with both mouse and keyboard.
- [ ] Check public pages, login and registration at desktop, tablet and mobile viewport sizes (for example, 1366, 768, 390 and 320 CSS pixels).
- [ ] Check mobile navigation, card stacking, image scaling, text readability, visible focus indicators, and absence of unintended horizontal scrolling.
- [ ] Check DevTools for missing assets and JavaScript errors.
- [ ] Sign in as a normal customer and verify account and enquiry links, access restrictions and sign-out.

The developer reviewed the desktop services hero, reported completion of responsive and final technical checks, and supplied a successful 394 px homepage overflow diagnostic. An earlier 135 px viewport measurement was outside the intended mobile testing range; it did not establish a supported-width layout defect. This checklist is provided for reviewer reproduction, not as an independently verified comprehensive accessibility certification.

#### Week 1 — Customer and enquiry workflow

- [ ] Register a normal customer and sign in.
- [ ] Open the contact form, verify prefilled contact details, and submit a test enquiry.
- [ ] Open My Enquiries and verify the reference, subject, description, dates, and New status.
- [ ] Sign in to Django admin in a separate browser session and locate the enquiry.
- [ ] Change its status to In Progress and add a response. Save the enquiry.
- [ ] Refresh the customer's enquiry detail page and verify the status, response, and last updated date.
- [ ] Change the status to Resolved and verify the customer statistics and detail page update.
- [ ] Confirm a different customer cannot access the first customer's enquiry.
- [ ] Submit an anonymous test enquiry and confirm it is not visible in any customer's enquiry history.
- [ ] Verify sign-out, redirects, mobile layout, keyboard navigation, and browser console behaviour.

The developer has manually confirmed that a customer enquiry appears in Django admin and that administrator status updates are reflected in the customer panel. The checklist above can be repeated by a reviewer; it is not a claim that every manual check has been independently verified.

Use only synthetic test data. For media testing, create a harmless temporary text file in `media/` or `private_media/` and remove it afterward. Do not use a real assignment document or customer information.

## Security and architectural decisions

- **Authentication:** The custom `customers.User` model extends Django's `AbstractUser` with a unique, normalized email address, standard password hashing, password validators, phone number, and inherited name fields. Phone numbers are not required to be unique. Email normalization and database uniqueness are enforced for the supported development configuration. Review internationalized email handling before expanding support.
- **Authorization:** Customer enquiry list and detail views require authentication and filter records by the signed-in account. The pages are read-only and use no-cache response headers. Access control is enforced by backend queries, not merely navigation visibility. The management dashboard is superuser-only.
- **Enquiry integrity:** The public form accepts only contact information, subject, and message. Ownership, status, and administrator response cannot be supplied or modified through that form. Original submission details and customer ownership are read-only in the admin form. Only authorized administrators may change management fields.
- **Validation and output:** Django forms validate submitted fields and allowed status choices; templates use automatic HTML escaping. CSRF protection applies to state-changing form submissions. Direct ORM writes do not automatically run every form or model validator; use validated workflows for user-facing operations.
- **API foundation:** Django REST Framework is installed with session authentication and authenticated-by-default permissions. No business REST API endpoints are implemented yet. Future APIs must enforce both action-level permissions and object ownership.
- **Media:** Public uploads are served only using the development media configuration in DEBUG mode. Private storage is reserved separately and is not exposed through a URL. Assignment uploads and authenticated downloads are not implemented yet.
- **Configuration and secrets:** Runtime configuration is environment-based. A local secret is generated by the setup script. Production credentials, real customer data, and local environment files must not enter source control.
- **Deployment:** DEBUG defaults to False; the non-debug configuration enables HTTPS redirects and secure session/CSRF cookies. These settings alone do not make the application production-ready. Before deployment, review TLS/proxy configuration, allowed hosts, logging, HSTS, rate limiting, dependency advisories, database/storage design, backups, privacy requirements, and secure operational practices. Run `python manage.py check --deploy` using actual production configuration.
- **Payments:** The payment workspace is a placeholder. No card details, bank details, or payment gateway credentials are collected. Future payment integration must use an approved provider, server-side price calculation, verified payment notifications/webhooks, idempotency, and appropriate access controls.

## Week 1 acceptance criteria

| Company requirement | Implementation | Status |
| --- | --- | --- |
| Project and public website structure | Django configuration, content app, shared templates, static/media configuration and homepage | Complete |
| Customer and order apps | Separate registered apps, URL configuration and templates; custom user model | Complete |
| Web admin, payments and contact apps | Dedicated registered apps and routes; working admin dashboard and enquiries; payment foundation | Complete |
| Initial project testing | Development server, configuration, migration, HTTP and automated tests | Acceptance criteria met |
| GitHub submission | Source, dependency pins, ignore rules, migrations, documentation and tests pushed to GitHub; clean-clone verification completed; company review received | Complete |

Customer registration, enquiry tracking and administrator response management exceed the Week 1 initialization minimum. The Week 1 submission-status wording has been corrected in response to the company review.

## Week 2 acceptance criteria

| Company requirement | Implementation | Status |
| --- | --- | --- |
| Common website layout | Reusable Django base template, header/navigation and footer includes, active navigation and responsive styles | Complete |
| Home page redesign | Main banner, introduction, service highlights, benefits, process explanation, pricing CTA, FAQ preview and contact CTA | Complete |
| Customer entry points | Register and login links in navigation and suitable home page CTAs; existing authentication retained | Complete |
| Public page navigation | Dedicated services and pricing pages, named URL patterns, contact links and protected order workspace entry point | Complete |
| Testing across devices | Eight new automated website tests, 76-test regression suite and developer-reported responsive and browser checks | Tested |
| GitHub delivery | The Week 2 source changes, image and test file are documented in this revision; verify the repository branch and commit history as described below | Verify publication in GitHub |

Company-supplied service prices, final descriptions, official contact details and imagery were not provided. Pricing remains informational, and order submission, assignment uploads, payment processing and order tracking remain future functionality. The order and payment pages are authenticated placeholders, not completed transaction workflows.

## Git and GitHub submission

Repository: <https://github.com/bhumikarepo01/class-assignment-help>.

The Week 1 source has already been published and reviewed. The original Week 1 commit, `b292120`, records the Django foundation and enquiry tracking. Week 2 work was prepared on the `week-2` development branch. Use the actual remote branch and commit history to verify the latest submission; do not reinitialize the existing repository or add a duplicate remote.

### 1. Review before committing

```powershell
git status --short --branch
git diff --check
git check-ignore -v .env .venv/ db.sqlite3 staticfiles/ media/sample.txt private_media/sample.txt
git add --dry-run .
```

Review the proposed changes before staging. Ensure that `.env`, databases, virtual environments, actual uploads, collected static output, private media, credentials and personal data are not included. Only the safe `.env.example` and media directory markers should be committed where relevant. Ignore rules do not remove files that were already tracked.

Stage only the intended files, then inspect the staged changes:

```powershell
git --no-pager diff --cached --name-only
git --no-pager diff --cached --stat
git diff --cached --check
```

For the Week 2 milestone, include the common templates, home/services/pricing templates, content URLs and views, relevant styles, services image, automated tests and README. Use a clear commit message such as `Complete Week 2 common layout and homepage redesign`.

### 2. Reproduce and verify before publication

Run the setup and verification commands in an independent clean local clone with a fresh virtual environment and SQLite database. Do not reuse secrets or customer data. Confirm migrations, the full test suite, static collection and application startup.

### 3. Verify the submitted branch

Follow the company-approved branch workflow. If publishing Week 2 to `main`, first verify that the feature branch contains only reviewed, committed changes and can be merged without rewriting existing history. Never force-push or embed passwords or access tokens in a remote URL. Authenticate using the approved Git authentication method.

```powershell
git remote -v
git fetch origin
git status --short --branch
git log -1 --oneline
git log -1 origin/main --oneline
```

After pushing the intended commit, verify that the remote branch has the expected source revision and contains the required files. For submission, use the repository URL and ensure it is accessible to the company reviewer, in accordance with company permissions and publication policy.

## Planned features

- Managed service catalogue, published pricing and quotations.
- Assignment request creation, quotation, order management and order status tracking.
- Secure assignment file uploads, validation, scanning and authorized downloads.
- Payment gateway integration, payment history and receipts.
- Email ownership verification, password recovery and notifications.
- Rate limiting, abuse prevention and spam protection for public forms.
- Granular administrative roles, audit history and extended enquiry conversations if required.
- Versioned business API endpoints and a reviewed production deployment configuration.

## Third-party assets

Bootstrap 5.3.8 is included locally. Its license is provided at `static/vendor/bootstrap/5.3.8/LICENSE`. Project: <https://getbootstrap.com/>.

Preserve the existing image attribution in `static/images/PHOTO_CREDIT.txt` and verify that third-party assets are authorized for the intended use before public distribution. The services hero image, `static/images/services-support.png`, is an AI-generated illustrative photograph created for the Week 2 design; it is not a company-supplied image or a depiction of actual company customers. Follow company policy for repository visibility, ownership, AI-generated content and licensing of project source code and assets.
