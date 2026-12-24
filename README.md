# Class Assignment Help Redesign

A modular Django web application for academic guidance and educational project support. The platform provides a responsive public website, customer accounts, a customer workspace, contact enquiries, customer enquiry tracking, and an administration dashboard.

**Current milestone:** Week 1 — project initialization and folder structure, with additional working authentication, enquiry management, and enquiry tracking features.

**Development status:** This is a development release. Assignment ordering, secure assignment uploads, service pricing, and payment processing are planned for future milestones. The project is not yet configured or audited for public production deployment.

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

The versions above reflect the Windows development environment used for the latest reported test run. Install the pinned dependencies in `requirements.txt` rather than choosing package versions independently.

## Implemented features

### Public website

- Responsive homepage with shared navigation and footer, a consistent blue-and-navy interface, and service previews.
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
├── content/                # Public website and service previews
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
│   ├── css/                # Shared and page-specific styles, including enquiries.css
│   ├── js/
│   ├── images/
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

The six domain apps have separate application configuration, URLs, views, models, tests, migrations, and namespaced templates. Shared layouts and components live in the project-level templates directory. Placeholder business models and views are intentional until order, payment, and pricing requirements are defined.

The local virtual environment, SQLite database, secret environment file, collected static files, and uploaded media are excluded from version control. Empty media directory markers are tracked.

## Local setup (Windows PowerShell)

### 1. Obtain the project

Clone the company-approved Git repository, replacing the example URL with the actual repository URL:

```powershell
git clone https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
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
| `/` | Public homepage | Public |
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

### Latest recorded full regression result

The Windows development test run reported the following result:

```text
Found 68 test(s).
System check identified no issues (0 silenced).
Ran 68 tests in 29.464s
OK
```

| Test group | Passed |
| --- | ---: |
| Existing project foundation, authentication, contact and dashboard tests | 47 |
| Customer enquiry tracking tests | 12 |
| Administrator enquiry management tests | 9 |
| **Total** | **68** |

**Result:** 68 passed, 0 failures, 0 errors. The same reported run showed no system-check issues and no pending model changes.

The automated suite covers application registration and URLs, template loading, authentication and password validation, safe redirects, private page access, CSRF, contact submission, enquiry ownership, anonymous enquiry isolation, protected-field manipulation, pagination, empty states, administrator permissions, invalid statuses, response length validation, response rendering and HTML escaping.

Earlier Week 1 development checks confirmed the public homepage and public assets were reachable, anonymous visitors were redirected from protected pages, and a harmless file in public media was accessible while private-media test paths returned 404. These checks describe the local development configuration, not a production security assessment. Re-run the complete checks on a fresh installation before submission.

### Manual acceptance checklist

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
| GitHub submission | Dependency pins, ignore rules, migration files, documentation and source prepared | Pending final repository verification and push |

Customer registration, enquiry tracking and administrator response management exceed the Week 1 initialization minimum. Actual pricing, order fulfilment, payment processing and assignment tracking are outside the delivered milestone.

## Git and GitHub submission

Only use a company-approved repository and branch. Do not publish company source code publicly without permission.

### 1. Review before committing

If starting from a source folder that is not already a Git repository, initialize it with `git init -b main`. Do not reinitialize a cloned or existing repository unnecessarily.

```powershell
git status --short --branch
git check-ignore -v .env .venv/ db.sqlite3 staticfiles/ media/sample.txt private_media/sample.txt
git add --dry-run .
```

Check the proposed files before staging. Ensure `.env`, databases, virtual environments, actual uploads, collected static output, private media, secrets and personal data are not included. Only the safe `.env.example` and media folder markers should be committed where relevant. Ignore rules do not remove files that were already tracked.

```powershell
git add -A
git --no-pager diff --cached --name-only
git --no-pager diff --cached --stat
git diff --cached --check
```

Review the staged content for sensitive values and confirm that migrations, enquiry templates, stylesheets and tests are included. When the contents are correct, commit them:

```powershell
git commit -m "Complete Week 1 Django foundation and enquiry tracking"
git status --short --branch
```

### 2. Reproduce the installation before pushing

Test the committed source in an independent local clone with a new virtual environment and a new SQLite database. Follow the setup and verification commands above without copying development secrets or data. Confirm that migrations, the full test suite, static collection, and the application startup work from the clean copy.

Return to the original repository before configuring or pushing the remote.

### 3. Push to the authorized GitHub repository

If no remote repository has been provided and company policy permits it, create an empty private GitHub repository. Set `origin` only if it does not already exist, using the correct URL:

```powershell
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
git push -u origin main
```

For an existing repository or a feature-branch workflow, follow the company's instructions instead of assuming that `main` is the correct destination. Never force-push or place a password or access token in a remote URL. Authenticate using Git Credential Manager or the approved company method.

After the push, check the correct GitHub repository and branch, confirm the expected files are present, and verify the local repository status. GitHub submission is only complete when the remote push has actually been confirmed. A clean clone test and remote submission are not yet confirmed in this documentation.

## Planned features

- Service catalogue and pricing management.
- Assignment request creation, quotation, order management and order status tracking.
- Secure assignment file uploads, validation, scanning and authorized downloads.
- Payment gateway integration, payment history and receipts.
- Email ownership verification, password recovery and notifications.
- Rate limiting, abuse prevention and spam protection for public forms.
- Granular administrative roles, audit history and extended enquiry conversations if required.
- Versioned business API endpoints and a reviewed production deployment configuration.

## Third-party assets

Bootstrap 5.3.8 is included locally. Its license is provided at `static/vendor/bootstrap/5.3.8/LICENSE`. Project: <https://getbootstrap.com/>.

Preserve image attribution in `static/images/PHOTO_CREDIT.txt` and verify that third-party assets are authorized for the intended use before public distribution. Follow company policy for repository visibility, ownership and licensing of project source code.
