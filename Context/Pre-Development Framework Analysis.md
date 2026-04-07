Pre-Development Framework Analysis
Unitech Texmech — Custom Web Application V2

1. CORE BUSINESS NEED
Primary Problem Being Solved
The business currently creates invoices, delivery challans, and quotations manually using OpenOffice Spreadsheets. This process lacks consistent formatting, automated numbering, and multi-currency support — resulting in inefficiency and formatting inconsistencies across documents.
Main App Purpose
A desktop-first document management application that enables staff and owners to create, number, and print consistently formatted invoices, delivery challans, and quotations in both Indian Rupees and foreign currencies.
Current Process & Pain Points

All documents are produced in OpenOffice Spreadsheets, meaning every document is likely created from a template file with manual edits
No automatic document numbering or date stamping — these are filled in manually
No currency switching capability within the current tool
Consistent formatting is difficult to enforce across users and sessions
Customer and product data is likely re-entered repeatedly with no central database


2. USERS & ROLES
Owner

Responsibilities: Viewing reports, creating documents (invoices, challans, quotations)
Permissions: Full access — can create, edit, and delete all data
Pain points: Lack of consolidated reporting; no single source of truth for documents and financials

Staff

Responsibilities: Creating and editing invoices, delivery challans, and quotations; entering customer and item data
Permissions: Can create and edit documents but cannot delete data
Pain points: Manual formatting, repeated data entry for customers and products, manual numbering, no currency flexibility


Note: Only two user types are identified. No distinction is made between multiple staff members, nor is there mention of a "manager" tier between staff and owner.


3. KEY WORKFLOWS
Primary Workflow — Document Creation (Explicitly Described)
The following step-by-step flow was provided for invoice creation and applies by implication to challans and quotations:

Staff logs into the app using User ID/email and password
Selects the document type to create (e.g., Invoice)
Selects an existing customer from saved records or adds a new customer (name, address, GST number)
Selects an existing item from a dropdown or creates a new item
Inputs price per piece and quantity
Selects the applicable tax rate
Adds packing and forwarding charges if applicable
Inputs any customer-specific fields (e.g., number of boxes, tracking number)
Reviews data and verifies tax calculations
Prints three copies — Original, Transport, and Duplicate

Approval Points
None required. The client explicitly stated no approval workflows are needed.
Automation Triggers

Document number is auto-assigned upon document creation
Document date is auto-populated upon document creation
Both apply to all three document types: invoice, challan, and quotation


4. FEATURES
Must-Have (MVP) — Without These the App Has No Value

Invoice creation with consistent, locked formatting
Delivery challan creation with consistent formatting
Quotation creation with currency selection (INR and at least one foreign currency)
Automatic sequential numbering for each document type
Automatic date population on each document
Customer master — save and retrieve customer name, address, GST number, phone, email
Product/item master — save and retrieve item details and rates
Tax rate selection per line item
Packing and forwarding charges field
Custom fields per document (e.g., number of boxes, tracking number)
Print layout supporting three copies (Original, Transport, Duplicate)
Role-based access: Owner (full access) vs. Staff (no delete)
User login via email/User ID and password

Phase 2 — Explicitly Deferred

Inventory management
Sales and marketing email campaigns
Automated follow-up reminders after quotations are sent

Implied — Necessary for Workflows but Not Explicitly Stated

Tax calculation engine (auto-computation of GST — likely CGST/SGST/IGST — based on selected rate and line item value)
Subtotal, tax amount, and grand total auto-computation per document
Document history/list view — staff need to look up past documents
Separate auto-numbering sequences per document type (invoice series, challan series, quotation series)
Foreign currency exchange rate input or manual entry field for quotations
Print/PDF export functionality (implied by "prints three copies")


5. DATA & INTEGRATIONS
Data to Be Stored

Customer records: Name, address, GST number, phone number, email address
Product/item records: Part details, rates, and net/gross values
Document records: All created invoices, challans, and quotations with their line items, applied taxes, charges, document numbers, and dates
User accounts: Credentials and role assignments

External Integrations
None mentioned or implied. No payment gateway, WhatsApp, SMS, or email delivery integration is requested at this stage (email marketing is deferred to Phase 2).
Reporting Requirements
The owner and staff are noted as needing to "view reports," but no specific reports are described. This is a gap — see Section 8.

6. TECHNICAL CONSTRAINTS
Device Preference
Desktop/laptop is the explicitly stated primary platform. No mobile or tablet support is requested.
Expected User Load
Not mentioned. Given the MSME context and only two user types described (owner and staff), this is likely a small team of fewer than ten concurrent users, but this is an assumption — see Section 8.
Budget Range
Not mentioned.
Timeline Expectations
Not mentioned.

7. AUTOMATIONS & NOTIFICATIONS
What Should Happen Automatically

Sequential document numbering assigned at the time of document creation, separately for each document type
Current date populated automatically on every new document

Notifications
None requested. No email alerts, SMS, or in-app notifications are specified for the MVP.
Approval Workflows
Explicitly none required.

8. GAPS & ASSUMPTIONS
The following items are unclear, underspecified, or entirely missing from the framework and must be clarified before development begins.
Reporting — Critical Gap
The client states owners and staff need to "view reports" but provides no detail whatsoever. It is unknown whether this means a simple document list, financial summaries, customer-wise sales, period-wise totals, or something else. This must be defined before scope is finalized.
Foreign Currency — Partially Specified
The client mentions "Indian Rupees and Foreign Currency" for quotations but does not specify which currencies (USD, EUR, GBP, etc.), whether exchange rates are entered manually or fetched automatically, or whether foreign currency invoices are also needed or only quotations.
GST Tax Structure — Assumed but Unstated
The workflow mentions tax rate selection, which in an Indian business context strongly implies GST (CGST + SGST for intra-state, IGST for inter-state). However, the framework does not confirm this, does not specify whether the app should auto-split tax, and does not mention whether the business is GST-registered or what HSN/SAC codes apply.
Document Numbering Format — Unstated
While auto-numbering is required, the desired format is not specified (e.g., INV-2025-001, or a simple sequential integer, or financial-year-based reset).
Number of Staff Users — Unstated
Only "staff" is mentioned as a category. The actual number of staff accounts, and whether individual staff activity needs to be tracked, is unknown.
Branding — Minimally Defined
The client mentions the "Unitech Logo" as the only design reference. No color palette, typography preference, or layout style is provided. This will need to be gathered separately.
Delivery Challan Fields — Not Detailed
The step-by-step workflow covers invoices only. It is assumed challans follow a similar structure but this has not been confirmed. Challan-specific fields (e.g., vehicle number, transporter details, e-way bill number) are not mentioned.
Quotation-Specific Fields — Not Detailed
Similarly, quotation-specific fields (e.g., validity period, terms and conditions, discount fields) are not described.
Data Migration — Not Addressed
The client currently uses OpenOffice Spreadsheets. Whether existing customer records, product lists, or historical documents need to be migrated into the new system is not addressed.
Audit Trail — Not Mentioned
It is unclear whether a log of who created or edited which document and when is required — this is typically important for MSME compliance and owner oversight.