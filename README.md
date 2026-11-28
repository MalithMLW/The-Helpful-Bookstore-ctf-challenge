# The-Helpful-Bookstore-ctf-challenge
Authorized local web/API security assessment of the BookNest training app. Covers client-side route discovery, guest-token testing, IDOR in order access, and customer data exposure through an internal export endpoint, with evidence-based findings, limitations, and remediation guidance.
Challenge 2 — The Helpful Bookstore
Overview
This repository documents an authorized black-box security assessment of the local BookNest training application.

The lab focused on web reconnaissance, client-side JavaScript review, API testing, authentication, and access-control checks on order records.

Target: http://127.0.0.1:8000
Assessment dates: 20–21 November 2026
Environment: Kali Linux VM
Tools: Python 3, Firefox, curl, HyperDirb v3
What Was Tested
1. Started the local training application and reviewed its homepage.
2. Inspected the homepage HTML and identified the client-side JavaScript file at /static/app.js.
3. Reviewed the JavaScript to identify API routes and the X-Auth-Token request header.
4. Used the guest demo account to obtain an API token.
5. Listed the guest account's orders. The API returned order ID 1001.
6. Requested order 1001 as a baseline, then tested order IDs 1002, 1003, and 1005 with the same guest token.
7. Requested the internal export endpoint referenced in an order note.
Key Findings
- Client-side information disclosure: The JavaScript file exposed API route details and a developer note. Route disclosure alone does not prove an access-control bypass.
- IDOR / Broken Object Level Authorization: The guest token could retrieve order records that were not included in the guest account's order list. The responses exposed other customers' order and contact fields.
- Internal export data exposure: /api/v1/internal/export returned customer name and phone fields when requested with the guest token.
Evidence limitation: The internal export request included an X-Auth-Token header. Access without any token was not demonstrated in the recorded evidence. Therefore, unauthenticated access to this endpoint remains unverified.

The original notes and screenshots did not assign severity ratings. This repository does not add severity ratings that were not recorded.
Recommended Security Improvements
- Check on the server that the authenticated user owns the requested order before returning its details.
- Apply role-based authorization to internal endpoints and allow access only to approved staff roles.
- Return only the minimum customer information required by each API response.
- Remove demo credentials and unnecessary developer notes from public pages and production JavaScript bundles.
- Add negative authorization tests to confirm that one user cannot access another user's records.
Repository Contents
.
├── README.md
├── PROJECT_DESCRIPTION.md
├── The_Helpful_Bookstore_Evidence_Based_Report.md
└── images/
    ├── 01_homepage.png
    ├── 02_homepage_html_source.png
    └── ...
The full report includes the step-by-step methodology, commands, evidence, findings, limitations, and lessons learned. Screenshots in this repository are prepared as report copies; sensitive values are redacted where necessary.
Report
See [The_Helpful_Bookstore_Evidence_Based_Report.md](The_Helpful_Bookstore_Evidence_Based_Report.md).
Scope and Disclaimer
All testing described here was performed against the local training target http://127.0.0.1:8000. The results should not be treated as an assessment of any public BookNest service or unrelated system. Testing outside an authorized lab requires explicit permission.
