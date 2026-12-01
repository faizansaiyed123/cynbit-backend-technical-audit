# Backend Technical Audit Report — Cynbit Technologies

**Assessment:** Backend Developer Intern — Analyze Cynbit From a Backend Perspective  
**Review date:** 1 December 2026  
**Target:** <https://www.cynbit.in/>  
**Assessment type:** Passive review of publicly accessible pages and candidate-supplied browser evidence  
**Testing boundary:** No login, form submission, payment attempt, fuzzing, exploitation, enumeration, load testing, or access to private systems was performed.

---

## 1. Executive summary

This report assesses Cynbit's public website and the backend-related workflows it advertises. The review covers the public site, product descriptions, demo and recruitment forms, BitElevate enrollment information, and the published privacy and cookie notices. It also analyses a browser Network/DOM capture supplied during the assessment.

The supplied browser evidence for `GET /story?_rsc=...` showed a successful `200` response with `Content-Type: text/x-component`, React Server Component (RSC)-style payload markers, and Next.js-related response headers. The capture also reported `Server: nginx/1.24.0 (Ubuntu)`, `x-nextjs-cache: HIT`, `x-nextjs-prerender: 1`, `x-nextjs-stale-time: 300`, `Cache-Control: s-maxage=31536000`, and gzip compression. The supplied resource inventory contained 16 first-party RSC/page-navigation requests and one Google Analytics collection request. This is consistent with a Next.js App Router site using RSC payloads and route prefetching. It does **not** establish Cynbit's private business-backend framework, database engine, API architecture, or deployment topology.

No first-party business JSON/REST/GraphQL endpoint, completed form-submission request, payment callback, or authenticated API request was identified in the supplied browser capture. Therefore, this report does not claim that Cynbit has a broken API, missing server-side validation, broken authentication, SQL injection, CSRF, or a payment bypass. Those controls remain **not verified**.

The clearest evidence-backed improvement opportunities are:

1. **Candidate-data transparency and minimization.** The Backend Developer Intern form asks for personal and academic details including date of birth, gender, phone/WhatsApp numbers, academic history, current city, permanent address and professional links. The privacy policy's high-level summary says information typically includes name, email and professional context and discusses inquiry forms and BitElevate applications. The public notice does not clearly explain the recruitment form's full data categories, field-level purpose, retention period, recruiter access or deletion lifecycle.
2. **Demo form submission contract.** The supplied DOM inspection found no explicit HTML `method` or `action` attributes on the Products-page demo form. The browser's native defaults are GET and the current page URL. This is a conditional risk only: a JavaScript handler or server action may intercept submission. No form was submitted, so the actual runtime request is not verified.
3. **Cookie disclosure accuracy.** The supplied browser capture included `_ga`, `_ga_LK6CQWCWX0` and `_gcl_au`, while the cookie policy describes Google Analytics as anonymous analytics. The observed cookie set should be reconciled against the live tag configuration and the site's consent behavior. The capture alone does not establish when cookies were set or which consent state applied.
4. **Payment integrity requirements.** BitElevate advertises Cashfree payment, a ₹1,499 enrollment fee, and credentials sent after payment settlement. This makes webhook signature verification, server-side payment-status confirmation, deduplication and idempotent provisioning important controls. Their implementation was not observed or tested.
5. **Product-specific isolation.** Cynbit Studio advertises code execution/evaluation; TenantEase advertises tenant identity/contact records and rent/payment tracking; Revio advertises multi-location management and role hierarchy. These workflows require strong sandboxing, tenant isolation and server-side authorization if implemented as described. Their internals were not accessible.

The report deliberately separates observed facts, published product claims, conditional risks and recommendations. This is the most defensible approach for an external audit without credentials or source-code access.

## 2. Scope and methodology

### 2.1 Public pages reviewed

- Homepage: <https://www.cynbit.in/>
- Services: <https://www.cynbit.in/services>
- Products: <https://www.cynbit.in/products>
- Contact: <https://www.cynbit.in/contact>
- Careers: <https://www.cynbit.in/careers>
- Backend Developer Intern: <https://www.cynbit.in/careers/backend-developer-intern>
- Student Internship: <https://www.cynbit.in/internship>
- BitElevate: <https://www.cynbit.in/bitelevate>
- Privacy Policy: <https://www.cynbit.in/privacy>
- Cookie Policy: <https://www.cynbit.in/cookies>
- Terms: <https://www.cynbit.in/terms>
- Blog and Student Diaries public pages.

### 2.2 Evidence sources

This review uses two evidence classes:

- **Live public-page review:** Public page content was checked on 1 December 2026.
- **Candidate-supplied browser evidence:** The detailed `/story` response headers/body summary, 17-entry resource inventory, Products-page form DOM inspection and Careers form-field observations were supplied as assessment evidence. These browser observations are attributed to that capture; they are not represented as a fresh, independent reproduction in this report.

### 2.3 Testing exclusions

No login, account creation, payment, application submission or other state-changing request was attempted. No credential guessing, endpoint fuzzing, directory brute forcing, SQL injection, XSS, CSRF exploitation, SSRF, denial-of-service, rate-limit testing or access to private repositories, dashboards, databases, cloud accounts or logs was performed.

### 2.4 Evidence labels

| Label | Meaning |
|---|---|
| **Observed** | Directly present in a supplied browser capture or a public page reviewed during this assessment. |
| **Published claim** | A capability, service or provider stated by Cynbit's public website; implementation was not independently verified. |
| **Candidate risk** | A possible issue that depends on runtime behavior or configuration not visible in the evidence. |
| **Recommendation** | A control to implement or verify; not a claim that Cynbit currently lacks it. |
| **Not verified** | The available public evidence cannot establish the control's implementation or effectiveness. |

## 3. Public application and product surface

### 3.1 Website framework and observed request behavior

The candidate-supplied browser capture contained the following detailed request:

| Property | Supplied observation |
|---|---|
| Request | `GET /story?_rsc=...` |
| Status | `200 OK` |
| Response content type | `text/x-component` |
| Payload | React Flight/RSC-style markers and module references |
| Cache header | `x-nextjs-cache: HIT` |
| Prerender header | `x-nextjs-prerender: 1` |
| Router stale-time header | `x-nextjs-stale-time: 300` |
| Cache-Control | `s-maxage=31536000` |
| Content encoding | `gzip` |
| Vary | RSC and Next.js router-state/prefetch fields, plus `Accept-Encoding` |
| Server header | `nginx/1.24.0 (Ubuntu)` |

The accompanying resource inventory contained 17 entries: 16 first-party page/RSC navigation or prefetch requests (including `/story`, `/team`, `/careers`, `/impact`, `/services`, `/products`, `/case-studies`, `/bitelevate`, `/bitelevate/paths`, `/diaries`, `/blog`, `/contact` and nested blog/contact routes) and one Google Analytics collection request. The inventory was collected retrospectively; for most entries the collector did not retain method, status or content type. The detailed `/story` response was separately available as GET/200. The supplied response body began with React Flight/RSC-style markers such as `$Sreact.fragment` and module references to static chunks.

**Interpretation:** The request metadata is consistent with Next.js App Router and React Server Components. Next.js may prefetch route resources and use separate HTTP/CDN and client-router cache behavior. The observed one-year `s-maxage` and 300-second router stale-time values are not, by themselves, evidence of incorrect caching. Cache correctness depends on whether content is static or personalized, cache keys, invalidation/revalidation, and whether sensitive responses are ever shared. The supplied request is a page/RSC request, not evidence of a business API.

**Important limitation:** The resource inventory does not establish that no business API exists. It only shows that no business JSON/REST/GraphQL endpoint was identified in this particular capture.

### 3.2 API and payload evidence summary

| Surface | Evidence available | What can safely be concluded |
|---|---|---|
| `/story?_rsc=...` | GET, 200, `text/x-component`, RSC-style payload and Next.js headers | Successful RSC/page request; not a business JSON API |
| Other first-party routes | 16 first-party RSC/navigation entries in the supplied inventory | Page-navigation/prefetch traffic was present; details were not retained for every request |
| Google collection | One Google Analytics `/g/collect` entry | A Google collection request was present in the capture; the exact tag configuration is not established |
| Product demo form | DOM inspection only; no explicit `method` or `action` attributes | Native HTML defaults resolve to GET/current URL if browser-native submission occurs; JavaScript interception is unknown |
| Product demo input constraints | `maxLength` was reported as `-1` for the inspected controls | No HTML `maxlength` constraint was present in that DOM snapshot; backend limits are unknown |
| Business API endpoint | None identified in the supplied sample | No first-party business API contract can be documented from this evidence |
| Form POST/payment webhook/authenticated request | Not captured or tested | Runtime mutation, payment and authentication behavior remain unverified |

### 3.3 Publicly advertised products and backend implications

The Products page describes the following capabilities. These are **published product claims**, not independently verified implementation details.

- **Cynbit Studio:** Adaptive learning paths, coding missions, code execution, AI code evaluation, mock interviews, resume generation and job matching. Code execution requires isolation of untrusted workloads from application services, secrets and internal networks.
- **TenantEase:** Unit tracking, tenant profiles with ID verification/contact/history, rent tracking, transaction records and reminders. These features require tenant-scoped authorization, protection of identity data and accurate financial records.
- **Revio:** Review synchronization, AI-generated responses, sentiment analysis, multi-location management and an Admin/Manager/Advisor access hierarchy. These features require location-scoped authorization and controls over automated publication to external platforms.

The Services page lists various languages, frameworks and databases as Cynbit's service capabilities. A service/technology list is not proof that the public website or each product uses those technologies in production. BitElevate also links to a public repository named `Cynbit-Technologies/bitelevate-fullstack-lab` and describes its SprintPulse training project as using Next.js 15, FastAPI and PostgreSQL. This is useful evidence about the advertised training lab, but it is not proof that `cynbit.in` or the proprietary products use that stack in production.

### 3.4 Public forms and data-collection workflows

| Workflow | Publicly visible fields/capabilities | Backend implications |
|---|---|---|
| Contact inquiry | Name, email, optional company/industry and message | Input validation, abuse controls, safe notification delivery and retention |
| Product demo | Product selection, full name, work email, company and message | Lead creation, product routing, validation and PII-safe handling |
| Employment application | Name, email, phone, WhatsApp, DOB, gender, academic history, notice period, skills, current city, permanent address, resume/portfolio and profile links, application statement | Candidate-data minimization, access control, clear purpose and retention/deletion lifecycle |
| Student internship | Personal/contact and academic details, selected lab, duration/availability, skills, address, links and referral information | Student/candidate-data processing and lifecycle controls |
| BitElevate enrollment | Name, university, email, phone/WhatsApp, domain/lab, duration, optional referral, career goals; Cashfree payment is advertised | Payment state machine, verified callbacks, duplicate handling and account/repository provisioning |
| Blog/newsletter | Public content/search/category controls and newsletter call to action | Content retrieval/filtering and possible subscription capture; actual endpoint was not identified |

The Backend Developer Intern page visibly requests date of birth and gender, alongside phone/WhatsApp, academic, notice-period, city and permanent-address information. The form's consent wording refers to processing as part of the talent-acquisition cycle. The privacy policy's summary says it typically collects name, email and professional context and refers to inquiry forms and BitElevate applications. This difference supports a transparency and data-minimization review; it does not, by itself, prove unlawful processing.

The supplied Products-page DOM inspection found four required demo fields and no explicit `method` or `action` attributes. It also found no explicit HTML `maxlength` on the inspected demo inputs. These are DOM observations only. A React event handler, client-side code or server action could change the actual submission path, and server-side validation could still be present.

## 4. Findings and risk register

Severity describes the potential impact if the stated condition exists, adjusted for the evidence confidence. Findings marked as verification items are not confirmed vulnerabilities.

### F-01 — Nginx version detail is exposed in the supplied response

**Severity:** Low / informational  
**Evidence:** The supplied `/story` response included `Server: nginx/1.24.0 (Ubuntu)`.  
**Confidence:** High for that single captured response; route-wide coverage not checked.

**Impact:** A detailed server banner makes basic technology fingerprinting easier. A version string alone does not prove an exploitable vulnerability; distribution maintainers may backport security patches without changing the upstream version string.

**Recommendation:** Review whether the detailed banner is needed. For Nginx, consider `server_tokens off`, keep packages patched, and verify the externally visible header after deployment. Do not infer a CVE from this banner alone.

### F-02 — Product demo form has no explicit HTML method or action attributes

**Severity:** Medium candidate risk; runtime behavior not verified  
**Evidence:** The supplied DOM inspection reported `methodAttribute: null`, `actionAttribute: null`, effective method `GET`, and effective action resolving to the current `/products` page. Four required fields were associated with the form.

**Impact if native browser submission occurs:** The browser can serialize form fields into the URL query string. Names, email addresses, company names and free-text messages could then appear in browser history, reverse-proxy/access logs, analytics, monitoring and referrer data. GET is also inappropriate for a state-changing lead-creation operation.

**Limitation:** A JavaScript handler or framework server action may intercept submission and send a POST. No form submission was performed, so the actual request method, endpoint and payload are **not verified**. Do not describe this as a confirmed PII-over-GET vulnerability.

**Recommendation:** Define the mutation explicitly as `POST /api/v1/demo-requests` or verify the equivalent server-action behavior. Keep PII out of query strings, avoid echoing submitted PII in responses, and return an opaque request reference. Enforce server-side validation and abuse controls regardless of browser-side constraints.

### F-03 — Product demo inputs have no explicit HTML maximum lengths in the supplied DOM snapshot

**Severity:** Low / validation review item  
**Evidence:** The supplied DOM inspection reported `maxLength: -1` for the inspected controls.

**Impact:** The browser does not communicate a maximum character length for those controls. Without a visible API contract, reviewers cannot determine intended limits. Oversized values can affect persistence, email templates, logs and downstream services if server-side limits are also missing.

**Limitation:** This does not establish a backend validation weakness. Server-side limits may already exist.

**Recommendation:** Define field-specific maximum lengths in the API contract and enforce them server-side. Also cap request-body size at the reverse proxy/application boundary, validate product identifiers against an allowlist, reject unexpected fields, and return structured validation errors. Client-side `maxlength` is a usability aid, not a security control.

### F-04 — Recruitment data collection is not clearly explained in the high-level privacy summary

**Severity:** Medium / evidence-backed transparency and minimization review  
**Evidence:** The public Backend Developer Intern form requests DOB, gender, phone and WhatsApp numbers, academic details, notice period, technical skills, current city, permanent address, resume/portfolio and profile links. The privacy policy's summary describes information typically collected as name, email and professional context, and specifically mentions inquiry forms and BitElevate applications. The recruitment form separately displays talent-acquisition processing language.

**Impact:** Candidates are asked for more detailed personal information than the high-level privacy summary makes obvious. The privacy policy does provide a contact address for requesting a copy or permanent deletion of personal data. However, the public information reviewed does not clearly explain each recruitment data category's purpose, which fields are essential at the initial stage, candidate-data retention periods, recruiter access, processor recipients or the operational deletion timeline.

**Recommendation:** Add a recruitment-specific privacy notice or a clearly labelled recruitment section. Explain purpose and necessity for each category; distinguish mandatory from optional fields; defer DOB, gender and permanent address unless a defined stage requires them; disclose relevant recipients/processors; publish retention and deletion rules; and retain the notice version and consent/acknowledgement timestamp with the application record. This is a transparency recommendation, not a legal conclusion.

### F-05 — Cookie policy should be reconciled with the observed Google cookie set

**Severity:** Medium / disclosure and consent verification item  
**Evidence:** The supplied browser capture included `_ga`, `_ga_LK6CQWCWX0` and `_gcl_au`, plus a Google Analytics `/g/collect` request. The cookie policy describes Google Analytics as anonymous analytics.

**Impact:** The public explanation may not fully describe every Google identifier or tag purpose present in the browser. Google documents the `_gcl_` cookie family in the context of Google Ads/Conversion Linker measurement. The evidence does not establish the consent state, when the cookies were set, whether advertising tags were configured, or which regional rules were applied.

**Recommendation:** Inventory cookies and tags from the live configuration and browser storage. Document provider, purpose, category and lifetime; distinguish analytics from advertising/conversion measurement; and verify that Google Consent Mode defaults and tag firing behavior respect the site's actual consent choices. Do not describe an observed cookie's purpose more specifically than its configuration proves.

### F-06 — Security-header coverage is not established by the supplied response sample

**Severity:** Informational / verification required  
**Evidence:** The supplied header list for one RSC response did not show `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options` or a `Referrer-Policy` response header.

**Impact:** One response sample cannot establish the header posture for all HTML, RSC, static asset, API or error responses. The browser's displayed referrer-policy behavior is not proof that the origin emitted a `Referrer-Policy` response header.

**Limitation:** This was not an exhaustive header review. CDN/proxy layers may add headers on other routes or response types.

**Recommendation:** Inspect representative HTML, RSC, asset, API and error responses. Define an appropriate header baseline: HSTS for HTTPS after confirming operational/subdomain requirements; a CSP compatible with the site's scripts and Next.js setup; `X-Content-Type-Options: nosniff`; a deliberate `Referrer-Policy`; and CSP `frame-ancestors` (or a compatible frame-protection policy). Start CSP in report-only mode before enforcing it. Do not mark missing headers as confirmed site-wide defects based on this one sample.

### F-07 — Public data-processing information is distributed across separate notices

**Severity:** Low / documentation and data-governance improvement  
**Evidence:** The privacy policy names Resend for email delivery and Prisma for database management. The cookie policy separately describes Google Analytics. BitElevate displays Cashfree as its payment gateway.

**Impact:** A reader must combine multiple pages to understand the stated service providers and the kinds of workflows involved. The public material reviewed does not provide a single concise data-flow/retention view for contact, recruitment, enrollment, payment and analytics information. The privacy policy does provide a contact path for data-copy and permanent-deletion requests, but it does not state a specific retention schedule or request-completion timeline in the sections reviewed.

**Recommendation:** Maintain an internal data inventory and publish a concise processor/data-use summary covering the providers actually used, categories of data transferred, purpose, retention and contact path. Confirm providers against current contracts and production configuration before publishing. Prisma is a data-access ORM/tooling layer, not a database engine; the policy's wording should not be interpreted as identifying the underlying database.

### F-08 — BitElevate payment-to-provisioning flow requires verifiable server-side state transitions

**Severity:** High-impact architecture control; implementation not verified  
**Evidence:** BitElevate advertises Cashfree payment, a ₹1,499 enrollment fee, and credential dispatch after payment settlement. No payment request, webhook, order-status API or provisioning action was captured or tested.

**Impact if the backend trusts only a browser redirect or unverified callback:** A forged, duplicated, replayed or delayed event could cause incorrect enrollment/provisioning or inconsistent payment state. A browser success page is not authoritative proof that payment settled.

**Recommendation:** Create payment orders server-side using a server-controlled amount and currency. Verify Cashfree webhook signatures using the official SDK and the exact raw request body. Validate the merchant order reference and expected amount/currency against server-side state. Persist webhook events with a database uniqueness constraint using the provider's stable event/payment identity. Signature verification proves the message was signed with the configured secret; it does not by itself prevent the same valid event from being delivered or processed more than once. Make event handling and provisioning idempotent, and enforce monotonic state transitions. Confirm payment through the provider's server-side order/payment status API before granting access. Treat pending states as non-terminal and reconcile delayed or missing events. Any timestamp-freshness rule must be checked against the provider's retry behavior so that legitimate retries are not discarded.

### F-09 — Advertised product workflows need explicit isolation and authorization boundaries

**Severity:** High architectural priority; no implementation defect observed  
**Evidence:** Cynbit Studio advertises code execution/evaluation; TenantEase advertises tenant identity/contact information and rent/payment records; Revio advertises multi-location management and Admin/Manager/Advisor roles.

**Impact:** If implemented as advertised, these products process untrusted code, personal identity/contact records, financial information and cross-organization or role-scoped data. Weak isolation could create high-impact exposure.

**Recommendations:**

- **Cynbit Studio:** Execute user code in ephemeral isolated workers/containers or stronger sandboxing. Run as non-root, apply CPU/memory/time/output quotas, prohibit access to production secrets and internal metadata services, restrict outbound networking, and separate workers from the API/database network. Apply per-user concurrency quotas and destroy the environment after each job.
- **TenantEase:** Derive tenant/organization scope from the authenticated server-side principal, not a client-supplied tenant ID. Enforce tenant scope on every read/write in service and repository layers. Consider tenant-scoped foreign keys or row-level security where suitable. Audit access to identity documents and financial records, and apply least-privilege access.
- **Revio:** Enforce role and brand/location scope server-side on every endpoint. Keep audit events for role changes, review synchronization and publication. Separate AI draft generation from external publication, with an approval workflow for sensitive or high-risk responses.

## 5. Recommended backend architecture

The diagram below is a **proposed reference design**, not a representation of Cynbit's private production architecture. The ORM/data-access layer and database engine are shown separately because Prisma is not itself a database engine.

```mermaid
flowchart LR
  B[Browser / Next.js] --> W[HTTPS Edge / CDN / Nginx]
  W --> A[Application API or Server Action]
  A --> V[Schema Validation and Abuse Controls]
  V --> S[Domain Services]
  S --> ORM[ORM / Repository Layer]
  ORM --> DB[(Database Engine)]
  S --> O[Transactional Outbox]
  O --> Q[Durable Worker / Queue]
  Q --> E[Email Provider]
  P[Cashfree] --> H[Webhook Endpoint]
  H --> SIG[Raw-Body Signature Verification]
  SIG --> ORM
  ORM --> PR[Idempotent Provisioning State]
```

### 5.1 Lead and demo intake

- Use an explicit POST endpoint or verify equivalent server-action semantics.
- Validate request type, field length, format and product allowlist on the server.
- Normalize whitespace and reject unexpected fields.
- Apply a request-body limit at the edge/application boundary and rate controls by IP and normalized email.
- Use bot controls proportionate to observed abuse; do not rely on a hidden field alone.
- Persist the lead and notification-outbox event in one database transaction.
- Deliver notification email asynchronously with bounded retries and idempotent job handling.
- Return `202 Accepted` only after durable acceptance; return an opaque request reference and do not echo submitted PII.
- Use correlation IDs and avoid writing raw inquiry bodies, credentials or sensitive fields to logs.

### 5.2 Candidate and student applications

- Keep recruitment records separate from marketing leads.
- Store the notice version, acknowledgement/consent context, purpose, submission timestamp and application status.
- Collect only information needed at the current recruitment stage.
- Enforce recruiter/admin role permissions and audit application views, downloads, edits and deletion.
- Define retention for rejected, withdrawn and hired candidates and automate deletion/anonymization according to policy.
- Validate submitted profile URLs as data. If a service fetches or previews user-provided URLs, isolate that fetcher and apply SSRF protections; otherwise store and render the URL safely without server-side fetching.

### 5.3 Payment and provisioning

- Create orders on the server; do not trust client-supplied amount or currency.
- Verify webhook signatures against the raw body using the official provider SDK.
- Persist provider event/payment identifiers under a unique constraint to handle retries.
- Model enrollment using explicit states such as `PENDING_PAYMENT`, `PAYMENT_CONFIRMED`, `PROVISIONING`, `ACTIVE`, `FAILED_RETRYABLE` and `REFUNDED`.
- Confirm payment status with the provider's server-side API before provisioning access.
- Provision repositories/accounts through a durable worker using an idempotency key tied to the enrollment.
- Keep provider credentials in a secret manager, never in frontend bundles or logs.

### 5.4 Product-specific safeguards

- Isolate code execution from production services and credentials.
- Enforce tenant boundaries for property/financial records on every server-side operation.
- Enforce role and location scope for review management and AI publication.
- Record auditable state transitions for payments, provisioning, role changes and external publication.

## 6. Proposed API contract (not an observed Cynbit endpoint)

A suitable lead-intake contract could be:

### `POST /api/v1/demo-requests`

Request:

```json
{
  "product": "studio",
  "fullName": "Alex Thorne",
  "workEmail": "alex@example.com",
  "company": "Example Ltd",
  "message": "We want to evaluate the platform for our team."
}
```

Success (`202 Accepted`):

```json
{
  "requestId": "opaque-reference",
  "status": "accepted"
}
```

Recommended response behavior:

| Status | Meaning |
|---|---|
| `202` | Request durably accepted for asynchronous processing |
| `400` | Malformed request |
| `413` | Request body exceeds configured limit |
| `415` | Unsupported request content type |
| `422` | Field validation failed |
| `429` | Rate limit reached |
| `500` / `503` | Generic server/service error without stack traces or internal details |

A separate `POST /api/v1/candidate-applications` should use a recruitment-specific schema, purpose/notice acknowledgement and lifecycle. A `POST /api/v1/webhooks/cashfree` should accept the raw body, verify the provider signature, persist/deduplicate the event and schedule processing. These routes are examples only; none was observed in the supplied capture.

## 7. Implementation examples included with this report

The accompanying project includes two reference examples:

- [`examples/lead_intake_api.py`](examples/lead_intake_api.py): A FastAPI lead-intake example with constrained Pydantic fields, explicit POST semantics, SQLite persistence and an outbox row written in the same transaction. SQLite is used only to keep the example self-contained; it is not a recommendation about Cynbit's production database.
- [`examples/cashfree_webhook.ts`](examples/cashfree_webhook.ts): An Express/TypeScript webhook boundary that uses Cashfree's documented SDK signature-verification method with the raw request body. It intentionally delegates event persistence/deduplication and business-state transitions to a repository adapter, which must be implemented against the exact event schema and database used by the application.

These examples demonstrate patterns; they are not claimed to be Cynbit's existing code or a complete drop-in integration. The Cashfree SDK version and event schema must be pinned and checked against the merchant's current account configuration before production use.

## 8. Performance assessment

### Positive observations from the supplied capture

- The sampled RSC response was gzip-compressed.
- The sample reported `x-nextjs-cache: HIT` and prerendering.
- The resource inventory showed route navigation/prefetch activity consistent with Next.js App Router behavior.

### Not enough evidence to score

- Business API latency or p50/p95/p99.
- Database query performance, index quality or connection-pool saturation.
- Business-data cache hit ratio or invalidation correctness.
- Queue depth, retry rates or webhook processing lag.
- Concurrent-user capacity or load limits.
- CDN invalidation behavior after content changes.

Browser resource timing for prefetched page resources is not equivalent to server-side API processing latency. No load test was performed.

### Recommended measurements

Instrument request duration by route and dependency, p50/p95/p99 latency, HTTP error rate, validation failures, rate-limit counts, queue depth/age, webhook processing lag, duplicate-event counts, database query duration and cache hit/miss ratio. Use low-cardinality labels and exclude PII, tokens and payment secrets from logs and metrics.

## 9. Security assessment summary

| Control area | Status from this review | Evidence required for verification |
|---|---|---|
| HTTPS/RSC delivery | Successful HTTPS RSC response observed in supplied capture | TLS configuration and certificate-chain review |
| Server version detail | Nginx version observed in one supplied response | Check other edge/origin response variants |
| CSP/HSTS/XCTO/frame/referrer headers | Not established by one response sample | Inspect HTML, RSC, assets, API and error responses |
| API authentication | Not verified | Authorized test account and agreed scope |
| Authorization / tenant isolation | Not verified | Authorized role/tenant test matrix or source/config review |
| Server-side validation | Not verified | API contract, source review or approved negative tests |
| CSRF / Origin controls | Not verified | Inspect actual mutation methods and server-side protections |
| Rate limiting / anti-abuse | Not verified | Configuration review or approved low-impact test |
| Cashfree signature / idempotency | Not verified | Sandbox webhook tests and implementation/config review |
| Database access / SQL injection | Not verified | Source review and authorized test environment |
| Logging / retention | Public notice does not specify all lifecycle details reviewed here; implementation not verified | Logging configuration, retention settings and deletion workflow |
| Candidate-data access controls | Not verified | Recruiter-role matrix and audit/configuration review |

## 10. Prioritized improvement plan

### Priority 1 — Before relying on form and payment workflows

1. Verify that demo, contact and application mutations use POST/server actions and never place PII in query strings.
2. Confirm server-side field validation, request-body limits, rate controls and generic error handling.
3. Publish recruitment-specific purpose, data minimization, access, retention and deletion information.
4. Verify Cashfree signature handling, server-side payment-status confirmation, event deduplication and idempotent provisioning.
5. Verify tenant and role authorization for every sensitive product operation.

### Priority 2 — Security and operational reliability

1. Check the security-header baseline across representative response types.
2. Remove unnecessary server version detail and maintain patched runtime packages.
3. Use a transactional outbox and durable workers for email and provisioning side effects.
4. Audit candidate-data access, payment transitions, role changes and external publication.
5. Establish monitoring, alerting and backup/restore tests.

### Priority 3 — Privacy and performance quality

1. Reconcile the public cookie description with actual Google tags, cookies and consent behavior.
2. Publish a concise provider/data-flow and retention summary.
3. Monitor cache revalidation and invalidation for HTML/RSC content.
4. Collect API, database and queue latency metrics once authenticated/business endpoints are in scope.

## 11. Limitations and next verification requirements

The key limitation is that no actual business-form submission, payment workflow or authenticated product operation was captured or tested. The supplied resource collector was retrospective: most entries did not retain method, status or content type. The only detailed request supplied was the `/story` RSC GET. As a result, this report cannot responsibly name private business API endpoints or describe backend persistence behavior as fact.

An implementation-level audit would require Cynbit to provide an authorized test tenant and role matrix, documented API routes/OpenAPI schema or source access, Cashfree sandbox credentials/webhook configuration, synthetic records, and read-only access to relevant logs/metrics or configuration. No further testing should be performed without that authorization.

## 12. Conclusion

The available evidence supports an external backend review of the public framework/request behavior, visible forms and data collection, published privacy/cookie disclosures, and architecture controls implied by Cynbit's advertised products and payment workflow. It does not support claims that the private backend is vulnerable or that no APIs exist.

The report therefore prioritizes a small set of defensible findings and practical improvements: explicit mutation contracts, validation and PII-safe handling, transparent candidate-data lifecycle, accurate cookie disclosure, verified payment state transitions, isolated code execution, and server-enforced tenant/role boundaries. This is the appropriate level of certainty for a passive, unauthenticated assessment.

## References

### Cynbit public sources

1. [Cynbit homepage](https://www.cynbit.in/)
2. [Services](https://www.cynbit.in/services)
3. [Products — Cynbit Studio, TenantEase and Revio](https://www.cynbit.in/products)
4. [Contact](https://www.cynbit.in/contact)
5. [Backend Developer Intern role and application fields](https://www.cynbit.in/careers/backend-developer-intern)
6. [Student Internship](https://www.cynbit.in/internship)
7. [BitElevate — enrollment, Cashfree and provisioning claims](https://www.cynbit.in/bitelevate)
8. [Blog](https://www.cynbit.in/blog)
9. [Student Diaries](https://www.cynbit.in/diaries)
10. [Privacy Policy](https://www.cynbit.in/privacy)
11. [Cookie Policy](https://www.cynbit.in/cookies)
12. [Terms of Service](https://www.cynbit.in/terms)

### Technical references

13. [Next.js — Prefetching](https://nextjs.org/docs/app/guides/prefetching)
14. [Next.js — CDN Caching](https://nextjs.org/docs/app/guides/cdn-caching)
15. [Next.js — `staleTimes`](https://nextjs.org/docs/app/api-reference/config/next-config-js/staleTimes)
16. [OWASP REST Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html)
17. [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
18. [Google Tag Platform — Consent Mode overview](https://developers.google.com/tag-platform/security/concepts/consent-mode)
19. [Google Tag Manager — Conversion Linker](https://support.google.com/tagmanager/answer/7549390)
20. [Google — How Google uses cookies](https://policies.google.com/technologies/cookies)
21. [Cashfree — Webhook Verification](https://www.cashfree.com/devstudio/preview/pg/tools/webhookVerification)
22. [Cashfree Payment Gateway Node.js SDK and webhook verification](https://github.com/cashfree/cashfree-pg-sdk-nodejs)
23. [BitElevate-linked full-stack training lab repository](https://github.com/Cynbit-Technologies/bitelevate-fullstack-lab) — referenced only as a training project, not as evidence of Cynbit's production stack.

---

**End of report**