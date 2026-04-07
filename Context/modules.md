Order of implementation of these modules is : 

MODULE 1: Database schema & migrations
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django ORM, PostgreSQL 16 (Neon), NUMERIC(12,2) for all currency fields
INPUT: Product specification — all 7 entities (User, Customer, Item, Document, DocumentLineItem, DocumentNumberSeries, AuditLog)
OUTPUT: Fully migrated PostgreSQL schema with indexes, foreign keys, and constraints
DEPENDS ON: none
INTEGRATIONS: Neon PostgreSQL (connection string via environment variable)
APPROVALS: no
AUTOMATIONS: no
HAS_UI: no
MANUAL SETUP: Create Neon project, copy connection string into Render environment variables; run initial migrate on first deploy

MODULE 2: Authentication & session management
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django built-in auth (django.contrib.auth), Django sessions, Gmail SMTP for password reset
INPUT: User credentials (email/user ID + password)
OUTPUT: Authenticated session cookie, role context (admin/staff) available to all subsequent views
DEPENDS ON: Module 1
INTEGRATIONS: Gmail SMTP (password reset email only)
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: Create Gmail App Password; set EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in Render environment variables; create initial Admin user via Django management command (createsuperuser)

MODULE 3: App shell & navigation
COMPLEXITY: simple
CONTAINS: Base HTML template, top navigation bar, role-aware menu links, login-required decorator, error pages (403, 404, 500), empty state templates
TECH: Django templates, HTMX (CDN), Alpine.js (CDN), Tailwind CSS (CDN), WhiteNoise for static files
INPUT: Authenticated session, user role
OUTPUT: Consistent layout shell wrapping all views; navigation rendered conditionally by role
DEPENDS ON: Module 2
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: Add Unitech logo file to static assets directory before first deploy

MODULE 4: Customer master
COMPLEXITY: simple
CONTAINS: Customer list view, customer create form, customer edit form, customer search/autocomplete endpoint (used inline during document creation)
TECH: Django views + ModelForm, HTMX (partial update for autocomplete), Django ORM
INPUT: Company name, address, state, GST number, phone, email
OUTPUT: Saved Customer record; JSON autocomplete response for document creation flow
DEPENDS ON: Module 1, Module 3
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: none

MODULE 5: Item / product master
COMPLEXITY: simple
CONTAINS: Item list view, item create form, item edit form, item search/autocomplete endpoint (used inline during document creation)
TECH: Django views + ModelForm, HTMX (partial update for autocomplete), Django ORM
INPUT: Item description, HSN code, default unit price (INR), default GST rate
OUTPUT: Saved Item record; JSON autocomplete response for document creation flow
DEPENDS ON: Module 1, Module 3
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: none

MODULE 6: Document number series configuration
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django views + ModelForm, Django ORM, atomic transaction on sequence increment
INPUT: Document type (invoice/challan/quotation), prefix, financial year, padding digits, current sequence value
OUTPUT: Saved DocumentNumberSeries record; next sequence number generated atomically on each document save
DEPENDS ON: Module 1, Module 2, Module 3
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: yes — sequence auto-increments atomically (select-for-update) each time a new document is saved; Admin manually triggers financial year reset
HAS_UI: yes
MANUAL SETUP: Admin must configure at least one series per document type before any document can be created; app should block document creation and show clear prompt if series is unconfigured

MODULE 7: GST calculation engine
COMPLEXITY: complex
CONTAINS: n/a
TECH: Python Decimal module, Django model methods, HTMX (live recalculation on field change without page reload), Indian state code list (static lookup)
INPUT: Line item quantity, unit price, GST rate selection, customer state, supplier state
OUTPUT: Per-line net value, CGST amount, SGST amount, IGST amount, line total; document-level totals (all NUMERIC(12,2)); JSON partial response for live frontend update
DEPENDS ON: Module 1, Module 4, Module 5
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: yes — recalculation triggered on every change to quantity, unit price, or GST rate field via HTMX POST; intra/inter-state routing auto-set on customer selection but remains user-editable
HAS_UI: no (calculation logic only; rendered within document creation module)
MANUAL SETUP: Populate Indian state code master table via data migration (all 36 states/UTs with their 2-digit GST codes)

MODULE 8: Invoice creation & management
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django views + ModelForm + formsets (for line items), HTMX (add/remove line item rows dynamically), Django ORM atomic transaction (document + all line items saved together), Module 6 (number assignment), Module 7 (GST calculation)
INPUT: Customer selection or inline creation, line items (item, quantity, unit price, GST rate), P&F charges, custom fields (no. of boxes, tracking number), transaction type (intra/inter-state)
OUTPUT: Saved Document record (type=invoice) + associated DocumentLineItem records; auto-assigned sequential document number; auto-populated date; audit log entry
DEPENDS ON: Module 1, Module 4, Module 5, Module 6, Module 7
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: yes — document number assigned from series on save; document date auto-populated; AuditLog entry written on create and on every edit
HAS_UI: yes
MANUAL SETUP: none

MODULE 9: Delivery challan creation & management
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django views + ModelForm + formsets, HTMX, Django ORM atomic transaction, Module 6, Module 7
INPUT: Supplier name (Unitech Texmech own details pre-filled), customer selection, line items (description, HSN code, quantity, unit price, GST rate), P&F charges, custom fields
OUTPUT: Saved Document record (type=challan) + associated DocumentLineItem records; auto-assigned sequential document number; auto-populated date; audit log entry
DEPENDS ON: Module 1, Module 4, Module 5, Module 6, Module 7
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: yes — document number assigned from series on save; date auto-populated; AuditLog entry written on create and edit
HAS_UI: yes
MANUAL SETUP: none

MODULE 10: Quotation creation & management
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django views + ModelForm + formsets, HTMX, Django ORM atomic transaction, Python Decimal for exchange rate conversion, Module 6, Module 7
INPUT: Customer selection, currency selection (INR/USD/EUR/GBP), manual exchange rate (required if non-INR), line items, P&F charges, custom fields
OUTPUT: Saved Document record (type=quotation) + associated DocumentLineItem records with both INR base and foreign currency display values; auto-assigned sequential document number; auto-populated date; audit log entry
DEPENDS ON: Module 1, Module 4, Module 5, Module 6, Module 7
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: yes — document number assigned from series on save; date auto-populated; AuditLog entry written on create and edit
HAS_UI: yes
MANUAL SETUP: none

MODULE 11: Print & PDF export
COMPLEXITY: complex
CONTAINS: n/a
TECH: WeasyPrint (Python PDF library), Django template (separate print-optimised HTML template with @media print CSS), three-copy layout (Original / Transport / Duplicate labelled via CSS counters or template logic)
INPUT: Saved Document record + all associated DocumentLineItem records + Customer record
OUTPUT: Browser-rendered print view (triggering browser print dialog); downloadable PDF file served as HTTP response with correct Content-Disposition header
DEPENDS ON: Module 8, Module 9, Module 10
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: Install WeasyPrint system dependencies (Pango, Cairo, GDK-PixBuf) on Render via build command or Dockerfile; test print layout with Indian Rupee and foreign currency formatting before go-live

MODULE 12: Audit log
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django signals or explicit service-layer calls, Django ORM (append-only writes to AuditLog table), Django admin-restricted list view with date and user filters
INPUT: System events — user login, document create, document edit, document delete, customer/item create/edit/delete, numbering config change
OUTPUT: AuditLog record per event containing: timestamp, user name, plain-language description, resource type, resource ID, IP address; read-only list view for Admin
DEPENDS ON: Module 1, Module 2, Module 8, Module 9, Module 10
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: yes — log entry written automatically on every create, edit, delete, and login event via Django signals; no manual trigger
HAS_UI: yes
MANUAL SETUP: none

MODULE 13: Summary report & export
COMPLEXITY: complex
CONTAINS: n/a
TECH: Django ORM (filtered SELECT with JOINs across Document, DocumentLineItem, Customer), Django view returning HTML table, WeasyPrint or browser print for PDF export
INPUT: Report type filter (invoice/challan/quotation), date range filter (Admin-selected)
OUTPUT: Paginated tabular report with columns — date, document number, customer name, customer GST number, product description, HSN code, quantity, price per piece, net value, SGST amount, CGST amount, IGST amount, total invoice value; PDF download option
DEPENDS ON: Module 1, Module 8, Module 9, Module 10
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: none

MODULE 14: User & account management
COMPLEXITY: simple
CONTAINS: User list view (Admin only), create staff user form, edit user form (name, email, role, active status), change password form (own account, all roles)
TECH: Django views + ModelForm, Django built-in User model, Django permission decorators
INPUT: Full name, email/user ID, role (admin/staff), is_active flag, password
OUTPUT: Saved User record; account deactivation (soft delete via is_active=False); password change confirmation
DEPENDS ON: Module 1, Module 2, Module 3
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: none

MODULE 15: Document list & search
COMPLEXITY: simple
CONTAINS: Document list view per type (invoices / challans / quotations), search by customer name and document number, date range filter, role-scoped queryset (staff see own, admin sees all), document status badge (draft/final)
TECH: Django views, Django ORM (filtered querysets), HTMX (filter without page reload)
INPUT: Authenticated session (role), optional search query, optional date range, document type context
OUTPUT: Filtered, paginated list of Document records with links to view/edit/print
DEPENDS ON: Module 1, Module 8, Module 9, Module 10
INTEGRATIONS: none
APPROVALS: no
AUTOMATIONS: no
HAS_UI: yes
MANUAL SETUP: none