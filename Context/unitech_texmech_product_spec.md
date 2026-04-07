# Unitech Texmech — Document Management Application

**Product Specification Document — v1.0**

Custom web application for invoice, challan, and quotation management

| Field | Value |
|---|---|
| Client | Unitech Texmech |
| Platform | Desktop Web |
| Users | 3 (1 Admin + 2 Staff) |
| Phase | MVP |
| Migration | Not required |

---

## Contents

1. [Core Function](#1-core-function)
2. [User Roles & Permissions](#2-user-roles--permissions)
3. [Data Architecture](#3-data-architecture)
4. [Primary Workflows](#4-primary-workflows)
5. [Business Rules](#5-business-rules)
6. [Features](#6-features)
7. [Automations & Notifications](#7-automations--notifications)
8. [Success Metrics](#8-success-metrics)

---

## 1. Core Function

**Primary value statement**

Enable Unitech Texmech staff to produce consistently formatted, correctly numbered, tax-compliant commercial documents — invoices, delivery challans, and quotations — in multiple currencies, replacing a manual OpenOffice spreadsheet process with a structured, auditable, desktop web application.

### Why this matters most

The current OpenOffice process has three critical failure modes: **inconsistent formatting** across documents when staff work from copied spreadsheet files; **manual numbering** that risks duplication or gaps; and **no multi-currency support**, blocking foreign quotations and invoices. All three are solved by the single core function above. Every other feature — audit trails, reporting, GST auto-calculation — serves this central purpose.

---

## 2. User Roles & Permissions

### Owner / Admin
*1 user · full access*

**Can do:**
- Create, edit, and delete all documents
- Create, edit, and delete customer records
- Create, edit, and delete item/product records
- View all audit logs
- View all summary reports
- Configure document numbering format and series
- Manage user accounts and passwords
- Add or remove staff users
- Set and reset financial year numbering

**Cannot do:**
- No restrictions by design

**Primary tasks:**
- Review summary reports periodically
- Review audit log for staff activity
- Configure document series on financial year reset

---

### Staff
*2 users · restricted access*

**Can do:**
- Create new invoices, challans, and quotations
- Edit documents they have created (before finalisation)
- Add new customers during document creation
- Add new items/products during document creation
- Edit existing customer and item records
- View their own created documents
- Print / export documents to PDF

**Cannot do:**
- Delete any document, customer, or item record
- View or modify audit logs
- Configure document numbering or series
- Manage user accounts
- View documents created by other staff

**Primary tasks:**
- Create and print invoices, challans, quotations
- Maintain customer and item master records

---

### Access Control Matrix

| Resource / Action | Owner | Staff |
|---|---|---|
| Create document (invoice / challan / quotation) | ✓ | ✓ |
| Edit own document | ✓ | ✓ |
| Edit any document | ✓ | ✗ |
| Delete document | ✓ | ✗ |
| Print / export document | ✓ | ✓ |
| Add / edit customer | ✓ | ✓ |
| Delete customer | ✓ | ✗ |
| Add / edit item | ✓ | ✓ |
| Delete item | ✓ | ✗ |
| View summary report | ✓ | ✗ |
| View audit log | ✓ | ✗ |
| Configure document numbering | ✓ | ✗ |
| Manage user accounts | ✓ | ✗ |

---

## 3. Data Architecture

### User `[CORE]`

**Fields:**
- user_id (PK, auto)
- email / user_id (login)
- password_hash
- role (admin | staff)
- full_name
- is_active (boolean)
- created_at
- last_login_at

**Relationships:** One User → many Documents (as creator). One User → many AuditLog entries.

**Access:** Read/write by Admin only. Staff can read their own record (name, email).

---

### Customer `[MASTER]`

**Fields:**
- customer_id (PK, auto)
- company_name
- address (multi-line)
- state (for GST routing)
- gst_number
- phone_number
- email_address
- created_by (FK → User)
- created_at
- updated_at

**Relationships:** One Customer → many Documents.

**Access:** Create/edit by all roles. Delete by Admin only.

---

### Item / Product `[MASTER]`

**Fields:**
- item_id (PK, auto)
- item_description
- hsn_code
- default_unit_price (INR)
- default_gst_rate (%)
- created_by (FK → User)
- created_at
- updated_at

**Relationships:** One Item → many DocumentLineItems.

**Access:** Create/edit by all roles. Delete by Admin only. Default price is a suggestion; overridden per document.

---

### Document (Invoice / Challan / Quotation) `[DOCUMENT]`

**Fields:**
- document_id (PK, auto)
- document_type (enum)
- document_number (auto)
- document_date (auto)
- customer_id (FK)
- currency (INR|USD|EUR|GBP)
- exchange_rate (manual entry)
- transaction_type (intra|inter)
- pf_charges (packing & fwd)
- custom_field_1 (no. of boxes)
- custom_field_2 (tracking no.)
- status (draft | final)
- created_by (FK → User)
- created_at
- updated_at
- total_net_value
- total_cgst
- total_sgst
- total_igst
- total_invoice_value

**Relationships:** One Document → many DocumentLineItems. Many Documents → one Customer. One Document → one User (creator).

**Access:** Create/edit own by Staff. Create/edit any by Admin. Delete by Admin only.

---

### Document Line Item `[DOCUMENT]`

**Fields:**
- line_item_id (PK, auto)
- document_id (FK)
- item_id (FK, nullable)
- item_description (editable)
- hsn_code
- quantity
- unit_price
- net_value (computed)
- gst_rate (%) (editable)
- cgst_amount (computed)
- sgst_amount (computed)
- igst_amount (computed)
- line_total (computed)
- sort_order

**Relationships:** Many LineItems → one Document. Optionally linked to Item master.

---

### Document Number Series `[CONFIG]`

**Fields:**
- series_id (PK)
- document_type
- prefix (e.g. INV, DC, QT)
- financial_year
- current_sequence (int)
- padding_digits (e.g. 001)
- format_template
- updated_by (FK → User)

**Access:** Read/write by Admin only. Resets on new financial year.

---

### Audit Log `[SYSTEM]`

**Fields:**
- log_id (PK, auto)
- user_id (FK → User)
- action_type (create|edit|delete|login)
- resource_type (document|customer|item)
- resource_id
- description (plain language)
- timestamp
- ip_address

**Access:** Read by Admin only. Written automatically by system on every create, edit, delete, and login event. Description must be in plain language (e.g. "Ramesh created Invoice INV-2025-047 for Acme Corp on 12 Apr 2025").

---

## 4. Primary Workflows

### WF-01 — User Login
*All roles*

**Trigger:** User opens the application in a browser on their desktop.

**Steps:**
1. User enters email or user ID and password on the login screen.
2. System validates credentials against stored hash.
3. On success: session created, user redirected to dashboard. Audit log records login event. `[auto]`
4. On failure: error message shown. No account lockout mechanism specified (flagged as gap).

**End state:** User is on the application dashboard, seeing options appropriate to their role.

---

### WF-02 — Create Document (Invoice / Challan / Quotation)
*All roles*

**Trigger:** User selects "Create New" and chooses document type from the dashboard.

**Steps:**
1. System auto-assigns next document number from the relevant series and populates today's date. `[auto]`
2. User searches for and selects an existing customer, or creates a new customer record inline (name, address, state, GST no., phone, email).
3. System reads customer's state and sets transaction type (intra-state → CGST + SGST; inter-state → IGST). This value is editable before saving. `[auto]`
4. For quotations: user selects currency (INR / USD / EUR / GBP). If non-INR, user enters exchange rate manually.
5. User adds line items: searches for or creates an item (description, HSN code, default price). Inputs quantity and unit price per piece.
6. System calculates net value, GST split, and line total automatically. `[auto]`
7. User reviews and, if needed, overrides the GST amounts before saving (editable field).
8. User adds packing & forwarding charges (if applicable).
9. User fills customer-specific fields: number of boxes, tracking number (if applicable).
10. User reviews the document summary: all line totals, tax totals, and grand total.
11. User saves the document as Final. System records audit log entry. `[auto]`
12. User selects Print. System renders the document in the configured print layout and opens the browser print dialog.
13. User prints three copies: Original, Transport, Duplicate.

**Decision points:** **Customer state determines GST routing.** If the customer's state matches the supplier's state → CGST + SGST. If states differ → IGST. The system auto-selects but the user can override before saving. **Currency:** for invoices and challans, currency defaults to INR and is not changeable. For quotations, currency is selectable.

**End state:** A finalised, sequentially numbered document is saved in the system with a full audit log entry, and has been printed in three copies.

---

### WF-03 — View Summary Report
*Admin only*

**Trigger:** Admin navigates to the Reports section from the dashboard.

**Steps:**
1. Admin selects report type (Invoice / Challan / Quotation) and a date range filter.
2. System returns a tabular report with one row per document.
3. Report columns: Date · Document No. · Customer Name · Customer GST No. · Product Description · HSN Code · Quantity · Price per Piece · Net Value · SGST Amount · CGST Amount · IGST Amount · Total Invoice Value.
4. Admin can export report to PDF or print it.

**End state:** Admin has a filtered, exportable summary of all documents in the selected period.

---

### WF-04 — Configure Document Numbering
*Admin only*

**Trigger:** Admin opens Settings → Document Series, typically at the start of a new financial year (April 1st in India).

**Steps:**
1. Admin selects a document type (Invoice / Challan / Quotation).
2. Admin enters or edits: prefix (e.g. INV), financial year (e.g. 2025-26), padding (e.g. 3 digits → 001), and optionally resets the sequence to 1.
3. System shows a preview of how the next document number will appear (e.g. INV/2025-26/001).
4. Admin saves. System records audit log entry. `[auto]`

**End state:** All subsequent documents of that type use the new numbering format. Existing document numbers are unchanged.

---

### WF-05 — View Audit Log
*Admin only*

**Trigger:** Admin navigates to the Audit Log section from the dashboard.

**Steps:**
1. Admin views a chronological list of all system events.
2. Each entry shows: timestamp, user name, plain-language description of what was done (e.g. "Priya created Challan DC/2025-26/012 for XYZ Pvt Ltd on 5 May 2025").
3. Admin can filter by user or date range.

**End state:** Admin has full visibility into who did what and when across all documents and records.

---

## 5. Business Rules

### Calculation Formulas

```
Net Value (per line)    = Quantity × Unit Price
CGST Amount             = Net Value × (GST Rate / 2)           [intra-state only]
SGST Amount             = Net Value × (GST Rate / 2)           [intra-state only]
IGST Amount             = Net Value × GST Rate                 [inter-state only]
Line Total              = Net Value + CGST + SGST + IGST

Total Net Value         = Σ (Net Value across all lines)
Total CGST              = Σ (CGST across all lines)
Total SGST              = Σ (SGST across all lines)
Total IGST              = Σ (IGST across all lines)
P&F Charges             = User-entered flat amount

Total Invoice Value     = Total Net Value + Total CGST + Total SGST + Total IGST + P&F Charges

[For non-INR quotations]
Display Amount (foreign) = INR Amount ÷ Exchange Rate
```

---

### Validation Rules

| Field | Rule |
|---|---|
| GST number | Must be 15 characters, matching standard GSTIN format (2-digit state + 10-char PAN + 1 + Z + check digit). |
| HSN code | Must be 4–8 digits. Field is required per line item. |
| Quantity | Must be a positive number greater than zero. |
| Unit price | Must be a positive number greater than zero. |
| Exchange rate | Required and must be a positive number when currency is non-INR. |
| GST rate | Must be one of valid Indian GST slabs: 0%, 5%, 12%, 18%, 28%. |
| Document number | Must be unique within its document type and financial year. |
| Customer name | Required field. Cannot be blank. |
| Phone number | 10 digits, numeric only (Indian format). |

### Business Logic

| Rule | Description |
|---|---|
| GST routing | If customer's state = supplier's state → CGST + SGST split. If states differ → full IGST. Auto-set but user-editable before save. |
| GST override | Computed GST values are editable before the document is saved as Final. Once finalised, editing requires Admin permission. |
| Currency scope | Invoices and challans are INR only. Quotations support INR, USD, EUR, GBP with user-entered exchange rate. |
| Numbering | Document numbers auto-increment sequentially within each document type. Sequence resets on financial year change (Admin configures). |
| Print copies | Every document prints in exactly three copies: Original, Transport, Duplicate. Each copy is labelled accordingly. |
| No approvals | No approval chain required. Any authorised user can finalise and print without a second review. |
| Staff visibility | Staff can only view documents they created. Admin can view all documents. |
| No deletion by staff | Staff cannot delete any record. Only Admin can delete documents, customers, or items. |

---

## 6. Features

### MVP — Must-have (Day 1)

- Invoice creation with consistent, locked formatting
- Delivery challan creation with consistent formatting
- Quotation creation with currency selection (INR, USD, EUR, GBP)
- Auto sequential document numbering per type and financial year
- Auto date population on every new document
- Customer master — save, search, retrieve
- Item / product master — save, search, retrieve
- Tax rate selection with auto GST split (CGST/SGST or IGST)
- GST amounts editable before finalisation
- Packing & forwarding charges field
- Custom fields: no. of boxes, tracking number
- Print layout — three labelled copies
- RBAC: Admin vs Staff roles
- User login via email / user ID + password
- Summary report (tabular, filterable by type and date)
- Audit log with plain-language entries
- Admin: configure document number series and format
- Admin: financial year reset for numbering

### Phase 2 — Nice to have (future)

- Inventory management module
- Sales and marketing email campaigns
- Automated follow-up reminders post-quotation

### Implied — Necessary, not stated

- Document list / history view per document type
- PDF export of documents and reports
- Search and filter documents by customer, date, number
- Separate auto-numbering sequences per document type
- Manual exchange rate entry field for foreign quotations
- Inline customer creation during document flow
- Inline item creation during document flow
- Supplier / company master (Unitech Texmech own details for document headers)
- Unitech logo displayed in document headers
- Terms & conditions placeholder on documents
- State master list for GST routing logic
- User session management and logout

---

## 7. Automations & Notifications

### What Happens Automatically

| Automation | Description |
|---|---|
| Document number | Assigned from the configured series on new document creation. Increments sequentially. Each document type (Invoice, Challan, Quotation) has its own independent counter. |
| Document date | Populated with the current date on every new document. User may override if needed. |
| GST routing | CGST/SGST vs IGST split determined automatically from customer's state vs. supplier's state. User can override. |
| Tax calculations | Net value, CGST, SGST, IGST, and totals recalculated instantly on any change to quantity, unit price, or tax rate. |
| Audit log entries | Written automatically on every login, document create, document edit, document delete, customer/item create/edit/delete, and numbering config change. |

### Notifications

No notifications are required at MVP. No email alerts, SMS, or in-app notifications are specified. Phase 2 will introduce quotation follow-up reminders and marketing emails.

### Approval Workflows

None required. Explicitly confirmed by client.

---

## 8. Success Metrics

### User Success

- Document creation time reduced vs. current OpenOffice process (target: under 5 minutes per document)
- Zero formatting inconsistencies across documents produced by different staff
- Zero manual numbering errors or duplicated document numbers
- Staff can produce a correct document without owner intervention
- Tax calculation errors reduced to zero (auto-computation)

### Business Impact

- Foreign currency quotations and invoices can be produced without a separate tool
- Owner can view a full period summary in under 2 minutes without manually compiling spreadsheets
- All document activity is attributable to a named user via audit log
- Financial year rollover completed by Admin in under 5 minutes with no data loss
- Customer and item data is centralised and not re-entered per document

### Operational Efficiency

- Elimination of manual document numbering — zero staff time spent on numbering
- Elimination of manual tax calculation — zero staff time spent on GST arithmetic
- All three document types produced from a single application — no tool-switching
- Print output consistent and ready without post-print manual correction
- Customer and item lookup via search — no re-typing of repeat data
