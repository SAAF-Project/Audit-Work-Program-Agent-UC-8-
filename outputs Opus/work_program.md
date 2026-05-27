# Audit Work Program
_Generated: 2026-05-26 16:05 — Scope: Jan-Dec 2025_

---
## CTRL-0001 — Supervisor approval of high-risk journal and close activities for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0001 — As a result of Lack of controls over journal entry posting, there is a risk that unauthorized or unsupported journal entries are recorded, leading to financial statements are materially misstated.  
**Significance:** High  
**Control objective:** Prevent unauthorized or unsupported high-risk journal entries from being posted to the general ledger by requiring supervisor review and approval prior to posting, thereby reducing the risk of material misstatement of revenue.  
**Frequency:** Monthly  
**Owner:** Financial Reporting Manager

### Test of Design
- **Step:** Obtain and review the documented journal entry approval policy, workflow configuration in the ERP/close system, and supporting SoD matrix. Walkthrough one high-risk journal entry from initiation to posting to confirm that (a) high-risk JE criteria are defined, (b) the system enforces supervisor approval before posting, (c) preparer and approver cannot be the same individual, and (d) approval evidence is retained in the workflow tool.
- **Methodology:** Inquiry, inspection of policy and system configuration, walkthrough
- **Evidence:** Journal entry policy, screenshot of workflow configuration, SoD matrix, walkthrough memo with one end-to-end JE example including system-generated approval log
- **Pass criteria:** Control is designed effectively if the workflow systematically prevents posting of high-risk JEs without supervisor approval, segregation of duties is enforced, and approval evidence is automatically captured and retained.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All high-risk journal entries posted to the general ledger between 1 January 2025 and 31 December 2025, extracted from the ERP system
- **Sampling:** Stratified random sampling — size: 25 — Stratify by month and by JE type (manual top-side, revenue accrual, reclassification) to ensure coverage across the full scope period and across the highest-risk JE categories; 25 items aligns with standard attribute sampling for a monthly control with high significance.
- **Step:** For each sampled high-risk journal entry, inspect the workflow approval record to verify that (a) the entry was approved by an authorized supervisor prior to posting, (b) the approver was independent of the preparer, (c) supporting documentation was attached, and (d) the posting date is on or after the approval date.
- **Methodology:** Inspection and re-performance
- **Evidence:** ERP journal entry listing, workflow approval logs, supporting documentation attached to each JE
- **Pass criteria:** All 25 sampled JEs show evidence of supervisor approval by an authorized individual independent of the preparer, with approval timestamp prior to posting and adequate supporting documentation.
- **Hours:** 12 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** Full population of journal entries posted to the GL during 1 January 2025 - 31 December 2025 (all JE types, all entities in scope)
- **Sampling:** Full population (exception-based analytics) — size: None — Because the control is IT-dependent and approval data is system-captured, a full-population CAAT can identify all exceptions: JEs posted without approval, preparer = approver, posting before approval, or approver outside authorized list.
- **Step:** Extract the full JE population and workflow approval log; join on JE ID and test exception conditions: (1) high-risk JE with no approval record; (2) preparer_id equals approver_id; (3) posted_timestamp earlier than approved_timestamp; (4) approver_id not in authorized supervisor list. Investigate all exceptions with control owner.
- **Methodology:** Re-performance via analytical procedure (CAAT)
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `SELECT je.je_id, je.preparer_id, je.approver_id, je.posted_ts, wf.approved_ts, je.risk_flag FROM journal_entries je LEFT JOIN approval_workflow wf ON je.je_id = wf.je_id WHERE je.posting_date BETWEEN '2025-01-01' AND '2025-12-31' AND je.risk_flag = 'HIGH' AND ( wf.approved_ts IS NULL OR je.preparer_id = je.approver_id OR je.posted_ts < wf.approved_ts OR je.approver_id NOT IN (SELECT user_id FROM authorized_supervisors) );  -- output exception register for follow-up`
- **Evidence:** ERP JE extract, workflow approval log extract, authorized approver master list, Python/SQL script and exception register
- **Pass criteria:** Zero unexplained exceptions; any exceptions identified are corroborated as data anomalies or appropriately remediated by the control owner with documented evidence.
- **Hours:** 16 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** IT general controls supporting the JE workflow application in 2025 (change management, logical access to approver role configuration, and approver master list maintenance)
- **Sampling:** Judgmental — size: 5 — Reliance on the IT-dependent control requires testing key ITGCs: select all changes to the workflow approval rules in 2025 (expected to be limited) and judgmentally select 5 access additions/changes to the supervisor approver group.
- **Step:** Inspect change tickets for any modifications to JE workflow rules in 2025 to confirm authorization, testing, and approval. Inspect access provisioning records for all additions to the supervisor approver group to confirm appropriate management approval and alignment with job role.
- **Methodology:** Inspection
- **Evidence:** Change management tickets, access request forms, approval emails, user access listing for the approver role
- **Pass criteria:** All changes to workflow configuration and all approver-role access grants in 2025 were authorized, tested where applicable, and approved by appropriate management.
- **Hours:** 8 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period

---
## CTRL-0002 — Independent analytics of unusual financial close activity for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0001 — As a result of Lack of controls over journal entry posting, there is a risk that unauthorized or unsupported journal entries are recorded, leading to financial statements are materially misstated.  
**Significance:** High  
**Control objective:** Detect unauthorized, unsupported, or unusual journal entries posted during the financial close that could result in revenue being recognized in the wrong period or amount.  
**Frequency:** Monthly  
**Owner:** Controller

### Test of Design
- **Step:** Obtain and walkthrough the monthly independent analytics procedure performed by the Controller, including: (a) the defined analytic rules/queries used to flag unusual journal entries (e.g. round-dollar amounts, post-close entries, weekend/holiday postings, manual revenue entries, entries by unauthorized users, large-value or top-side entries); (b) the source system and data extraction approach; (c) the review, follow-up, and escalation protocol for flagged items; (d) evidence retention. Evaluate whether the design, when operating effectively, would detect unauthorized or unsupported journal entries impacting revenue.
- **Methodology:** Inquiry and inspection (walkthrough of one monthly close)
- **Evidence:** Process narrative, control design documentation, analytic rule definitions, sample monthly analytics report, evidence of Controller sign-off, escalation log
- **Pass criteria:** Control design covers all relevant unusual-entry risk indicators, is performed by an individual independent of journal entry posting, includes documented follow-up of exceptions, and the underlying IT data extract has been reconciled to the GL.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly independent analytics reviews performed over the close periods Jan 2025 – Dec 2025, sourced from the General Ledger / ERP close module.
- **Sampling:** Judgmental — size: 3 — Monthly control with 12 occurrences; per AICPA/IIA sampling guidance for monthly controls, a sample of 2–3 is appropriate. Selected 3 due to High significance and Moderate design effectiveness.
- **Step:** For each selected month, inspect the Controller's independent analytics package and verify: (a) the analytics were performed timely after close; (b) all defined analytic rules were executed against the complete population of journal entries; (c) flagged exceptions were investigated, supported with explanations/evidence, and resolved; (d) the Controller signed off as evidence of review.
- **Methodology:** Inspection and re-performance
- **Evidence:** Monthly analytics workbook/report, exception follow-up documentation, supporting journal entry vouchers, Controller sign-off (email or system approval), timestamp logs.
- **Pass criteria:** For each sampled month, analytics were timely, complete, exceptions were appropriately investigated and resolved with supporting evidence, and the Controller's independent sign-off is documented.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** Complete population of journal entries posted to revenue-related GL accounts during Jan–Dec 2025, extracted from the ERP (full JE table including header, lines, user_id, post_date, effective_date, source, approval status).
- **Sampling:** Full population — size: None — IT-Dependent control flagged as Unreliable; independent CAAT re-performance over the full JE population is required to corroborate the control's detective capability and to identify entries that should have been flagged.
- **Step:** Independently re-perform the journal entry analytics over the full 2025 revenue JE population to identify potentially unauthorized or unusual entries (post-close entries, manual revenue entries, round-dollar > materiality, entries by users outside authorized list, weekend/holiday postings, top-side entries, entries reversed in subsequent period). Reconcile our independent exception list to the exceptions identified by the Controller's analytics; investigate any items we flagged that the control did not.
- **Methodology:** Re-performance (analytical procedure via CAAT)
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. SQL: extract full JE table for FY2025 where account in (revenue accounts); join with user master (authorized poster list) and period close calendar.
2. Python (pandas): load extract; reconcile totals to GL trial balance to validate completeness.
3. Apply rule set:
   - r1: post_date > period_close_date (post-close)
   - r2: source = 'Manual' AND account in revenue
   - r3: amount mod 1000 = 0 AND abs(amount) > materiality_threshold
   - r4: user_id NOT IN authorized_posters
   - r5: weekday(post_date) IN (Sat, Sun) OR post_date IN holiday_list
   - r6: top-side / consolidation entries
   - r7: entry reversed within X days in following period (cut-off)
4. Output exceptions_audit.csv; merge with exceptions_control.csv supplied by Controller; produce variance report of items missed by the control.
5. Sample missed items for substantive follow-up with Controller.`
- **Evidence:** Raw GL/JE data extract, GL-to-extract reconciliation, Python/SQL scripts, exception output files, variance report vs. Controller's analytics, follow-up evidence for missed exceptions.
- **Pass criteria:** Independent re-performance identifies no material unauthorized/unsupported revenue journal entries that were missed by the Controller's monthly analytics; all variances are satisfactorily explained.
- **Hours:** 20 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** IT general controls and configuration supporting the analytics: data extract job, JE table access rights, change log for analytic rule logic, and report integrity controls in the ERP/close system for 2025.
- **Sampling:** Judgmental — size: 1 — IT dependency was assessed as Unreliable; targeted ITGC testing is required to determine whether the data and report used by the control are complete and accurate (Information Produced by the Entity).
- **Step:** Test the completeness and accuracy of the data extract and analytic logic used in the control: (a) reconcile the JE extract used in one selected month to the GL trial balance; (b) inspect change-management evidence for any changes to the analytic rules/queries during 2025; (c) review logical access to modify the analytics report; (d) validate the parameters (e.g. materiality threshold, authorized user list) in effect at the time of the control's operation.
- **Methodology:** Inspection and re-performance (IPE/ITGC test)
- **CAAT tool:** SQL
- **CAAT pseudocode:** `1. SELECT SUM(amount) FROM JE_extract WHERE period = M; compare to GL_TB for same accounts/period.
2. Pull change-log table for analytic report object; list all changes in 2025 with approver.
3. Pull access list with edit rights to analytic report; compare to authorized list.`
- **Evidence:** Extract-to-GL reconciliation, change tickets/approvals for analytic rules, access listing, parameter screenshots, query source code.
- **Pass criteria:** Data extract reconciles to GL within tolerance; all changes to analytic logic were authorized and tested; edit access is restricted to authorized personnel; parameters align with approved control design.
- **Hours:** 10 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0003 — Supervisor approval of high-risk journal and close activities for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0002 — As a result of Inadequate segregation of duties in the journal entry process, there is a risk that unauthorized journal entries are posted without detection, leading to revenue figures are overstated or understated in financial reports.  
**Significance:** High  
**Control objective:** To prevent unauthorized or inaccurate high-risk journal entries from being posted by requiring documented supervisor review and approval, thereby ensuring revenue is recognized accurately and in the correct period.  
**Frequency:** Monthly  
**Owner:** Financial Reporting Manager

### Test of Design
- **Step:** Obtain and review the journal entry policy, workflow configuration in the ERP/GL system, and segregation-of-duties matrix. Walk through one end-to-end high-risk journal entry (initiation, review, approval, posting) with the Financial Reporting Manager to confirm the workflow enforces supervisor approval prior to posting and that preparer cannot self-approve.
- **Methodology:** Inquiry, observation, and inspection (walkthrough)
- **Evidence:** Journal entry policy, workflow configuration screenshots, approval matrix, walkthrough memo, system role mapping
- **Pass criteria:** Workflow configuration enforces mandatory supervisor approval for high-risk journals; preparer ≠ approver; control design addresses unauthorized posting risk and revenue accuracy.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All high-risk journal entries (manual top-side, revenue-related, period-close adjusting) posted to the General Ledger from 1 Jan 2025 to 31 Dec 2025, extracted from the ERP/GL system.
- **Sampling:** Stratified judgmental sampling — size: 25 — Monthly control over a 12-month period; AICPA/IIA attribute sampling guidance suggests 25 items for monthly controls with strong design. Stratification across months and journal categories (revenue accruals, deferrals, manual top-side) ensures coverage of high-risk entries.
- **Step:** For each sampled high-risk journal entry, inspect the workflow approval record to verify: (a) supervisor approval occurred prior to posting, (b) approver is independent of preparer, (c) approver had appropriate authority per the approval matrix, (d) supporting documentation was attached, and (e) revenue period attribution is accurate.
- **Methodology:** Inspection and re-performance
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. Extract GL journal table for FY2025 filtered to high-risk categories (manual, revenue accounts 4xxxx, period-close flag).
2. Join with workflow approval log on journal_id.
3. Flag exceptions: approval_timestamp > posting_timestamp; preparer_id == approver_id; missing approval_id; approver not in authorized_approver_list.
4. Stratify by month and category, then random sample 25 from population for detailed inspection.
5. Output exception report and sample selection file.`
- **Evidence:** Journal entry detail, workflow approval log with timestamps, supporting documentation, approval matrix, preparer/approver user IDs
- **Pass criteria:** All sampled journals show evidence of timely, independent supervisor approval prior to posting with adequate supporting documentation; no exceptions or only isolated, explainable deviations (≤1 deviation tolerable).
- **Hours:** 16 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** User access listing for the GL journal approval workflow role in the ERP system as of testing date, covering the full audit period Jan-Dec 2025.
- **Sampling:** Full population — size: None — IT-dependent control reliability hinges on appropriate user provisioning; full review of the approver population is feasible and necessary given 'Not Assessed' IT dependency reliability.
- **Step:** Review the list of users with supervisor approval rights for high-risk journals. Verify each user's role aligns with HR records and approval matrix, that terminated/transferred users have been removed timely, and that no preparer also holds approver rights (SoD conflict).
- **Methodology:** Inspection and analytical procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `1. Pull user_role table for journal_approver role.
2. Left join with HR active employee master and termination_date.
3. Cross-check users also assigned journal_preparer role (SoD conflict flag).
4. Output: terminated approvers still active, SoD conflicts, approvers outside approval matrix.`
- **Evidence:** User access listing, HR active employee report, approval matrix, SoD conflict report
- **Pass criteria:** No SoD conflicts; no terminated users retain approver rights; all approvers authorized per matrix.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** Monthly revenue close checklists and supervisor sign-offs for the 12 months Jan-Dec 2025.
- **Sampling:** Judgmental sampling — size: 4 — Select 4 months (one per quarter, including year-end Dec) to cover seasonal and year-end close risk in revenue recognition.
- **Step:** For each selected month, inspect the close checklist to verify the Financial Reporting Manager reviewed and approved revenue-related journal activities, that reconciliations support amounts posted, and that revenue is recognized in the correct period.
- **Methodology:** Inspection and re-performance
- **Evidence:** Monthly close checklist, supervisor sign-off, revenue reconciliations, cut-off testing documentation
- **Pass criteria:** Each selected month shows documented timely supervisor approval; revenue cut-off accurate; no unexplained variances.
- **Hours:** 10 — **Assigned to:** Jan Bakker

---
## CTRL-0004 — Independent analytics of unusual financial close activity for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0002 — As a result of Inadequate segregation of duties in the journal entry process, there is a risk that unauthorized journal entries are posted without detection, leading to revenue figures are overstated or understated in financial reports.  
**Significance:** High  
**Control objective:** To detect unauthorized, unusual, or erroneous journal entries posted during the financial close that could result in revenue being recognized in the wrong period or at incorrect amounts.  
**Frequency:** Monthly  
**Owner:** Controller

### Test of Design
- **Step:** Obtain and walkthrough the documented procedure for the monthly independent analytics review of unusual financial close activity. Confirm that: (1) the analytics routine is defined and approved, (2) thresholds/criteria for 'unusual' entries are documented, (3) the reviewer is independent of journal entry preparation/posting, (4) outputs (exception reports) are reviewed, investigated, and signed-off, (5) IT-dependent data sources (GL extract, system reports) are identified with reliance on relevant ITGCs, and (6) follow-up actions on exceptions are tracked to closure.
- **Methodology:** Inquiry with the Controller and walkthrough of one monthly close cycle; inspection of policy, analytics methodology documentation, and a sample exception report with evidence of review.
- **Evidence:** Policy/SOP for close analytics, analytics report template, sample monthly exception report with reviewer sign-off, IT data lineage documentation, SoD matrix for close process.
- **Pass criteria:** Control is designed to identify unusual journal entries with documented thresholds, performed by an independent reviewer, with evidence of review and follow-up; IT-dependent data source reliability is established.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly close cycles (Jan-Dec 2025) in which the independent analytics review of unusual close activity was performed; source: GL system close calendar and Controller's review files.
- **Sampling:** judgmental — size: 4 — Monthly control with 12 occurrences; per typical sampling guidance for monthly controls (high significance), select 4 months including quarter-end months to cover revenue cut-off risk.
- **Step:** For each sampled month, inspect the analytics output (exception report), evidence of independent reviewer sign-off, identified exceptions, investigation notes, and resolution. Verify reviewer is independent of journal entry preparer/poster (compare against SoD/user access listings). Confirm review was performed timely (within defined close window).
- **Methodology:** Inspection and re-performance of reviewer's verification steps; corroborative inquiry with the Controller.
- **Evidence:** Monthly analytics exception reports, reviewer sign-off (email/workflow), exception resolution memos, SoD/user access listing for GL.
- **Pass criteria:** For each sampled month: analytics was performed, reviewed by an independent party within the close window, exceptions investigated and resolved with documented rationale, no unresolved exceptions impacting revenue.
- **Hours:** 10 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All journal entries posted to revenue and revenue-adjacent GL accounts during Jan-Dec 2025; source: ERP GL journal entry table.
- **Sampling:** full population — size: None — Independent re-performance of analytics over full JE population using CAATs to validate completeness/accuracy of the control's exception identification.
- **Step:** Independently re-perform the analytics: extract full-year JE population for revenue accounts and identify unusual entries (e.g., manual entries to revenue, weekend/holiday postings, round-dollar amounts above threshold, entries by users with SoD conflicts, entries near period-end booked to prior period, entries by non-typical preparers, top-N largest manual revenue JEs). Compare results to the entries flagged by management's monthly analytics; investigate any items flagged by the auditor but not by management.
- **Methodology:** Re-performance via analytical procedures (CAATs).
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. SQL: SELECT * FROM gl_journal_entries WHERE account IN (revenue_accounts) AND posting_date BETWEEN '2025-01-01' AND '2025-12-31'.
2. Python (pandas): flag_manual = source_type == 'MANUAL'; flag_weekend = posting_date.dayofweek >= 5; flag_round = amount % 1000 == 0 AND abs(amount) >= threshold; flag_period_end = posting_date within last 2 business days of month AND effective_date in prior period; flag_sod = preparer_id == approver_id OR preparer in restricted_user_list.
3. Join JE table with user access/SoD matrix to identify SoD conflicts.
4. Compare auditor-flagged set vs. management's monthly exception reports (set difference) to identify completeness gaps.
5. Output exception listing with rationale for follow-up.`
- **Evidence:** GL JE extract (full year), user access listing, management's monthly exception reports, auditor analytics workpaper with reconciliation.
- **Pass criteria:** Management's monthly analytics identified all auditor-identified unusual revenue JEs, OR any auditor-identified items not flagged by management were validated as legitimate with no financial impact on revenue.
- **Hours:** 16 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** IT-dependent data sources and reports used by the control (GL extract, analytics tool/queries) during Jan-Dec 2025.
- **Sampling:** judgmental — size: 2 — Test reliability of the IT-dependent inputs at 2 points in the year given 'Not Assessed' IT dependency reliability rating; one at mid-year and one at year-end.
- **Step:** Validate the completeness and accuracy of the data extract feeding the analytics: reconcile JE extract totals to GL trial balance, verify report logic (query/script) has not changed without change-management approval, and confirm reliance on relevant ITGCs (access, change management) for the source ERP and analytics tool.
- **Methodology:** Inspection and re-performance; reliance on ITGC testing results.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `1. SQL: SELECT account, SUM(amount) FROM gl_journal_entries WHERE period = :p GROUP BY account; reconcile to TB.
2. Compare query/script version-control logs to change tickets for the analytics tool.`
- **Evidence:** Reconciliation workpaper, change tickets for analytics queries, ITGC test results summary, report logic documentation.
- **Pass criteria:** Data extracts reconcile to GL TB without unexplained differences; analytics report logic is under change control; ITGCs for source systems are effective.
- **Hours:** 8 — **Assigned to:** Jan Bakker

---
## CTRL-0005 — Workflow approval and segregation-of-duties validation for access changes for Ensure system access is provisioned only to authorized personnel
**Risk:** RISK-0003 — As a result of Absence of a formal access review process, there is a risk that terminated or transferred employees retain active system access, leading to unauthorized transactions are processed leading to data integrity failures.  
**Significance:** Low  
**Control objective:** Prevent unauthorized system access provisioning by ensuring all access changes are approved via workflow and validated against segregation-of-duties (SoD) rules before being granted.  
**Frequency:** Real-time  
**Owner:** Access Administration Lead

### Test of Design
- **Step:** Obtain and review the access provisioning policy, workflow configuration documentation, and SoD ruleset. Walk through one access change request from initiation to provisioning with the Access Administration Lead to confirm the workflow enforces approval routing and SoD validation prior to access being granted.
- **Methodology:** Inquiry, inspection, and walkthrough
- **Evidence:** Access management policy, workflow configuration screenshots, SoD ruleset documentation, walkthrough memo
- **Pass criteria:** Workflow is configured to require documented approval and SoD validation before access is provisioned; control design addresses risk of unauthorized access for terminated/transferred employees.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All access change requests (new, modify, terminate, transfer) processed through the workflow system during Jan-Dec 2025
- **Sampling:** Judgmental stratified sampling — size: 25 — Control is real-time and automated/IT-dependent with Strong design; a sample of 25 stratified across new hires, transfers, and terminations provides sufficient coverage at Low significance.
- **Step:** For each sampled access change, inspect the workflow record to verify (a) request was initiated by an authorized requester, (b) approval was granted by an authorized approver prior to provisioning, (c) SoD validation was executed with no unresolved conflicts, and (d) the access provisioned matches the approved request.
- **Methodology:** Inspection and re-performance
- **Evidence:** Workflow approval records, SoD validation logs, provisioning system audit trail
- **Pass criteria:** 100% of sampled access changes show documented approval and successful SoD validation prior to provisioning, with provisioned access matching the approved request.
- **Hours:** 10 — **Assigned to:** Lars Jensen

**ToE 2**
- **Population:** All HR termination and transfer events during Jan-Dec 2025 reconciled against active system access entitlements at period end
- **Sampling:** Full population analytical procedure — size: None — CAAT-based full-population reconciliation is more efficient and provides stronger assurance over the residual risk of terminated/transferred employees retaining access.
- **Step:** Reconcile HR master data (termination and transfer events) to active user entitlements in scoped systems. Identify any terminated employees with active access and any transferred employees retaining prior-role access beyond defined thresholds.
- **Methodology:** Analytical procedure / re-performance using CAATs
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. Load HR_terminations (employee_id, termination_date) and HR_transfers (employee_id, transfer_date, old_role, new_role)
2. Load system_access (employee_id, system, entitlement, status, last_modified)
3. terminated_with_access = JOIN HR_terminations WITH system_access WHERE status='active' AND last_modified > termination_date
4. transfers_retaining_access = JOIN HR_transfers WITH system_access WHERE entitlement linked to old_role AND status='active' AND days_since_transfer > threshold
5. Output exception report with employee_id, system, entitlement, days_outstanding
6. Tie exceptions back to workflow records to confirm whether SoD/approval control failed`
- **Evidence:** HR master data extract, system entitlement extracts, reconciliation output, workflow records for exceptions
- **Pass criteria:** No terminated employees retain active access; no transferred employees retain inappropriate prior-role entitlements beyond defined thresholds. Any exceptions traceable to control breakdowns are investigated.
- **Hours:** 12 — **Assigned to:** Sara Li

---
## CTRL-0006 — Periodic recertification of active and privileged access for Ensure system access is provisioned only to authorized personnel
**Risk:** RISK-0003 — As a result of Absence of a formal access review process, there is a risk that terminated or transferred employees retain active system access, leading to unauthorized transactions are processed leading to data integrity failures.  
**Significance:** Low  
**Control objective:** To detect and remediate inappropriate, terminated, or transferred user access rights (including privileged access) on a timely basis, thereby preventing unauthorized transactions and data integrity failures.  
**Frequency:** Quarterly  
**Owner:** IT Security Manager

### Test of Design
- **Step:** Obtain and review the formal access recertification policy and procedure. Walk through one quarterly recertification cycle with the IT Security Manager to confirm the process covers: (a) identification of in-scope systems and users, (b) generation of complete user listings, (c) review by appropriate business/system owners, (d) documented approval or revocation decisions, (e) timely removal of access flagged for revocation, and (f) retention of evidence. Assess whether the design addresses both active and privileged access and whether segregation between requestor, reviewer, and approver is enforced.
- **Methodology:** Inquiry, inspection of policy/procedure documentation, and walkthrough of one cycle
- **Evidence:** Access recertification policy, procedure documents, sample recertification package from one quarter, evidence of reviewer sign-off, and tickets evidencing access removal
- **Pass criteria:** Policy and procedure are formally documented, approved, current, and the walkthrough demonstrates that the control as designed would detect inappropriate access for both active and privileged users on a quarterly basis.
- **Hours:** 6 — **Assigned to:** Lars Jensen

### Tests of Effectiveness
**ToE 1**
- **Population:** All quarterly access recertification cycles executed during Jan-Dec 2025 (expected: 4 cycles) across in-scope systems
- **Sampling:** Full population — size: 4 — Quarterly frequency yields only 4 occurrences in the audit period; full population testing is feasible and most efficient per GIAS sampling guidance for low-frequency controls.
- **Step:** For each of the 4 quarterly recertification cycles, inspect the recertification package and verify: (a) the user listing reconciles to the underlying system user master file at the cycle cut-off date, (b) all users (including privileged) are covered, (c) the appropriate reviewer signed off within the policy-defined timeframe, (d) access flagged for revocation was removed within the SLA, and (e) evidence is retained.
- **Methodology:** Inspection and re-performance
- **Evidence:** Recertification packages, reviewer sign-off forms/emails, system-generated user lists at cycle cut-off, change/ticket records evidencing revocation, retention logs
- **Pass criteria:** All 4 quarterly cycles were performed on time, covered the complete user population (including privileged accounts), were reviewed and approved by authorized personnel, and revocations were actioned within SLA with no unresolved exceptions.
- **Hours:** 12 — **Assigned to:** Priya Nair

**ToE 2**
- **Population:** Complete listing of active user accounts (including privileged) in in-scope systems as of a date late in the audit period, cross-referenced to HR master data for employees terminated or transferred during Jan-Dec 2025
- **Sampling:** Full population (exception-based analytic) — size: None — A CAAT-based 100% comparison of HR status to active user accounts is more reliable than sampling for detecting residual access of terminated/transferred personnel.
- **Step:** Extract the full active user list from each in-scope system and the HR list of terminations and transfers during the period. Match by employee ID/username and identify: (1) terminated employees with still-active accounts, (2) transferred employees retaining access not appropriate to their new role, (3) privileged accounts not recertified in the most recent cycle. Investigate any exceptions with the IT Security Manager.
- **Methodology:** Re-performance via analytical procedure (CAAT)
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. Load active_users from each in-scope system (user_id, system, account_type, last_login, recertified_date)
2. Load hr_master (employee_id, status, termination_date, transfer_date, current_role)
3. JOIN active_users ON hr_master via employee_id
4. Flag exceptions:
   a. hr_master.status = 'Terminated' AND active_users.account_status = 'Active'
   b. hr_master.status = 'Transferred' AND active_users.role NOT IN approved_roles_for(current_role)
   c. active_users.account_type = 'Privileged' AND recertified_date < last_cycle_start_date
5. Output exception report grouped by system and exception type
6. Compute exception rate vs. population`
- **Evidence:** System user extracts, HR termination/transfer report, exception report output, management responses on each exception
- **Pass criteria:** Zero terminated employees with active access; transferred employee access aligns with current role; all privileged accounts were included and recertified in the latest cycle. Any exceptions are explained and remediated.
- **Hours:** 16 — **Assigned to:** Sara Li

---
## CTRL-0007 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0004 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To detect deficiencies in ITGCs (access, change, operations) and IPE validation that could undermine reliance on system-generated information supporting UC6-derived risk mitigation.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and walk through the documented ITGC and IPE validation review procedure for UC6-derived risk. Confirm the procedure defines: (a) in-scope systems and reports, (b) ITGC domains reviewed (access, change, operations), (c) IPE attributes validated (completeness, accuracy, source), (d) reviewer role, (e) escalation path for exceptions, and (f) evidence retention. Evaluate whether design would prevent or detect the stated risk if operating effectively.
- **Methodology:** Inquiry and inspection of policy/procedure documentation; walkthrough with control owner
- **Evidence:** ITGC/IPE review procedure document, walkthrough notes, sample completed review template, RACI
- **Pass criteria:** Procedure is documented, approved, addresses all relevant ITGC domains and IPE attributes, defines reviewer/escalation, and is logically capable of detecting IT dependency weaknesses affecting UC6-derived risk.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All monthly ITGC and IPE validation reviews performed for UC6-derived risk during Jan-Dec 2025 (expected population: 12 monthly reviews)
- **Sampling:** judgmental — size: 4 — Quarterly judgmental sample of 4 monthly reviews provides coverage across the audit period for a monthly manual detective control of Medium significance, consistent with typical attribute sampling guidance.
- **Step:** For each sampled monthly review, inspect the completed review package and verify: (a) review was performed within the required timeframe, (b) all ITGC domains (access, change, operations) were assessed, (c) IPE used was validated for completeness, accuracy, and source, (d) exceptions were logged with remediation actions, (e) review was signed off by an authorized reviewer independent of the preparer.
- **Methodology:** Inspection and re-performance
- **Evidence:** Completed monthly review templates, IPE validation evidence (source queries, reconciliations, screenshots), exception logs, sign-off records
- **Pass criteria:** All sampled reviews are completed timely, cover all required ITGC and IPE attributes, are properly evidenced, and signed off by an authorized independent reviewer with no unresolved exceptions.
- **Hours:** 10 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All IPE reports and system-generated data used as inputs into UC6-derived control reviews during Jan-Dec 2025
- **Sampling:** stratified — size: 6 — Stratified sample across high-risk IPE reports (access listings, change logs, operations monitoring outputs) to independently re-validate completeness and accuracy of IPE underpinning the control.
- **Step:** Independently re-perform IPE validation: re-extract source data, reconcile to the IPE used in the control review, verify report parameters (date range, filters), and confirm completeness/accuracy through record counts, totals, and edge-case spot checks.
- **Methodology:** Re-performance and analytical procedure
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. Connect to source system DB.
2. For each sampled IPE: extract raw data using documented query/parameters for the IPE period.
3. Compute record count, control totals (sum of key numeric fields), min/max dates.
4. Load IPE report file (CSV/Excel) used by control owner.
5. Compare: counts_match = (src_count == ipe_count); totals_match = (src_total == ipe_total).
6. Identify diffs via anti-join on primary key.
7. Output reconciliation report flagging any variances > 0.`
- **Evidence:** Source system extracts, IPE files used by control owner, reconciliation worksheets, Python/SQL scripts and outputs
- **Pass criteria:** Re-performed IPE reconciles to the IPE used in the control with zero unexplained variances in counts, totals, and key attributes.
- **Hours:** 12 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** ITGC domains (logical access provisioning/de-provisioning, change management, job scheduling/monitoring, backup) for in-scope systems supporting UC6-derived risk during Jan-Dec 2025
- **Sampling:** exception-based — size: 10 — Exception-based selection targeting privileged access changes, emergency changes, and failed/missed batch jobs identified during the period - areas most likely to expose IT dependency weaknesses.
- **Step:** For selected ITGC events, inspect underlying ticket/approval evidence and confirm the monthly ITGC/IPE review identified and addressed any exceptions. Trace exceptions from system logs to the control owner's exception log and remediation tracker.
- **Methodology:** Inspection and inquiry
- **Evidence:** Access provisioning tickets, change tickets and approvals, job monitoring logs, exception log, remediation tracker
- **Pass criteria:** All identified ITGC exceptions are captured in the monthly review, properly escalated, and remediated or tracked; no unidentified exceptions exist.
- **Hours:** 8 — **Assigned to:** Mehmet Yilmaz

---
## CTRL-0008 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0005 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To detect deficiencies in IT general controls (access, change, operations) and validate the completeness and accuracy of Information Produced by the Entity (IPE) used in UC6-derived risk processes, ensuring the control can be relied upon.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and review the documented procedure for the monthly ITGC and IPE validation review. Walk through one recent execution with the IT Control Owner to confirm that the control addresses: (a) logical access reviews, (b) change management validation, (c) IT operations monitoring, and (d) IPE completeness and accuracy checks. Assess whether the procedure includes defined review criteria, escalation paths, and evidence retention requirements.
- **Methodology:** Inquiry, inspection of policy/procedure documents, and walkthrough
- **Evidence:** Documented ITGC/IPE review procedure, walkthrough notes, sample completed review template, organizational chart confirming control owner role
- **Pass criteria:** Control design covers all four ITGC domains and IPE validation; procedure is formally documented, current, and approved; roles and review criteria are clearly defined; evidence retention is specified.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly ITGC and IPE validation reviews performed by the IT Control Owner during Jan-Dec 2025, sourced from the IT control evidence repository (e.g., GRC tool or shared documentation system).
- **Sampling:** Judgmental — size: 3 — Medium significance, monthly frequency (population of 12). Per typical attribute sampling guidance for monthly manual detective controls, a sample of 2-3 is appropriate. Selected 3 to cover Q1, Q2/Q3, and Q4 to capture variability across the audit period.
- **Step:** For each selected month, inspect the completed ITGC and IPE validation review package. Verify that: (a) access, change, and operations reviews were performed and evidenced; (b) IPE sources were identified and completeness/accuracy was validated via reconciliation or tie-out to source systems; (c) exceptions identified were logged, investigated, and remediated; (d) the review was completed timely and signed off by the IT Control Owner.
- **Methodology:** Inspection of documentation and re-performance of selected IPE validation steps
- **Evidence:** Signed monthly review templates, supporting access/change/operations reports, IPE source reports, reconciliation worksheets, exception logs, sign-off evidence
- **Pass criteria:** All sampled reviews were completed timely, cover all required ITGC/IPE elements, contain evidenced validation procedures, and any exceptions were appropriately remediated. No more than zero critical deviations in the sample.
- **Hours:** 12 — **Assigned to:** Lars Jensen

**ToE 2**
- **Population:** All IPE reports used as inputs to UC6-derived risk control activities during Jan-Dec 2025, extracted from source systems referenced in the control documentation.
- **Sampling:** Exception-based — size: None — Full-population analytical review of IPE reports to identify completeness/accuracy anomalies (record counts, totals, parameter drift) versus source-system data. Exceptions flagged are then drilled into.
- **Step:** Re-perform IPE completeness and accuracy validation by independently extracting source-system data for the IPE reports used in UC6-derived control activities, reconciling record counts and key totals to the IPE relied upon by the control owner, and identifying any unexplained variances or parameter changes.
- **Methodology:** Re-performance using analytical procedure (CAAT)
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1. Connect to source system (SQL) and extract underlying transaction dataset for each IPE report in scope for the audit period.
2. Load IPE reports (as relied upon by control owner) into pandas DataFrames.
3. For each IPE: compute record count, sum of key numeric fields, min/max dates, and applied filter parameters.
4. Compare computed values to control-owner-provided IPE values; flag any variance > 0.
5. For flagged items, inspect report query/parameters and document root cause.
6. Output reconciliation report listing IPE name, period, expected vs actual, variance, and disposition.`
- **Evidence:** Source system data extracts, IPE reports relied upon by control owner, Python/SQL reconciliation scripts and output logs, variance analysis workbook
- **Pass criteria:** All in-scope IPE reports reconcile to source-system data with zero unexplained variances; any variances identified are supported by approved parameter changes or documented business rationale.
- **Hours:** 14 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** All user access provisioning, modification, and termination events, plus production change tickets, for systems supporting the UC6-derived control during Jan-Dec 2025.
- **Sampling:** Random — size: 25 — Standard ITGC attribute sample size for high-volume populations (access events and changes) covering the full audit period. 25 selections support a reliable conclusion on operating effectiveness of the dependent ITGCs underlying the control.
- **Step:** Select access and change events from the in-scope systems and verify: (a) access changes were authorized and provisioned in line with approved requests; (b) production changes were tested, approved, and migrated by segregated personnel; (c) the events were captured in the monthly ITGC review evidence as expected.
- **Methodology:** Inspection and re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `1. Query system audit logs for all access and change events in Jan-Dec 2025.
2. Apply random sampling function (e.g., random.sample with fixed seed) to draw 25 events stratified across access and change populations.
3. Export sampled event list with system, user, event type, date, and ticket reference for tester follow-up.`
- **Evidence:** System audit logs, access request tickets with approvals, change management tickets with test/approval/migration evidence, segregation-of-duties matrix
- **Pass criteria:** Each sampled event has appropriate authorization, supporting documentation, and segregation of duties. Zero unmitigated deviations in the sample.
- **Hours:** 16 — **Assigned to:** Mehmet Yilmaz

---
## CTRL-0009 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0006 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To detect deficiencies in ITGCs (access, change, operations) and IPE used in UC6-derived processes, ensuring that system-generated information relied upon for the business control is complete, accurate, and the underlying ITGCs operate effectively.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and walkthrough the documented ITGC and IPE validation review procedure for UC6-derived risk. Confirm that the procedure defines: (1) scope of in-scope systems/reports, (2) ITGC domains covered (logical access, change management, IT operations), (3) IPE attributes validated (completeness, accuracy, source, parameters), (4) reviewer role and segregation from preparer, (5) evidence retention, and (6) escalation of exceptions. Perform a walkthrough of one monthly review with the IT Control Owner.
- **Methodology:** Inquiry, inspection of policy/procedure documentation, and walkthrough
- **Evidence:** Documented ITGC/IPE review procedure, control narrative, walkthrough notes, sample completed review template
- **Pass criteria:** Procedure is formally documented, addresses all relevant ITGC domains and IPE attributes for UC6-derived risk, identifies reviewer and escalation path, and the walkthrough demonstrates the procedure operates as designed.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All monthly ITGC and IPE validation reviews performed for UC6-derived risk between Jan-Dec 2025 (population = 12 monthly reviews), sourced from the IT Control Owner's review repository / GRC tool.
- **Sampling:** judgmental — size: 4 — Medium significance control with monthly frequency (population of 12). Per typical attribute sampling guidance for monthly controls, a sample of 2-5 is appropriate; 4 selected judgmentally across quarters to cover seasonal variation and personnel rotations.
- **Step:** For each selected monthly review, inspect the completed review documentation to verify that: (a) all in-scope systems and IPE reports were reviewed; (b) ITGC domains (access, change, operations) were assessed with supporting evidence; (c) IPE completeness and accuracy attributes were validated (source query/parameters reviewed, reconciliation performed); (d) reviewer signed off and is independent from the preparer; (e) exceptions were logged, escalated, and remediated timely.
- **Methodology:** Inspection and re-performance
- **Evidence:** Completed monthly review templates, supporting IPE source reports, ITGC evidence (user access listings, change tickets, job logs), reviewer sign-off, exception/remediation logs
- **Pass criteria:** All sampled monthly reviews are complete, evidenced, signed off by an independent reviewer within the defined timeline, cover all required ITGC and IPE attributes, and any identified exceptions have documented remediation.
- **Hours:** 14 — **Assigned to:** Priya Nair

**ToE 2**
- **Population:** All IPE reports relied upon within UC6-derived control activities during Jan-Dec 2025, extracted from source systems and report inventory.
- **Sampling:** stratified — size: 5 — Stratify by report criticality and frequency; select 5 distinct IPE reports to independently re-validate completeness and accuracy as a corroborative test of the IT Control Owner's IPE validation.
- **Step:** Independently re-perform IPE validation: obtain the source query/parameters, re-execute the report extraction, and reconcile row counts, key totals, and parameter values to the version validated by the IT Control Owner. Compare to the validation conclusion in the monthly review.
- **Methodology:** Re-performance and analytical procedure
- **CAAT tool:** Python / SQL
- **CAAT pseudocode:** `1) Connect to source DB using documented query/parameters
2) Execute query for the report period
3) Compute row_count, sum(key_amount), min/max(date)
4) Load IT Control Owner's validated report extract (CSV)
5) Compare row_count, totals, and parameter hash between independent run and validated extract
6) Output reconciliation report listing any deltas`
- **Evidence:** Source query script, parameter documentation, independent extract, reconciliation worksheet, IT Control Owner's validated IPE evidence
- **Pass criteria:** Independent re-performance reconciles to the IT Control Owner's validated IPE with zero unexplained differences in row counts, key totals, and parameters for all sampled reports.
- **Hours:** 16 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** All exceptions logged from the monthly ITGC/IPE validation reviews during Jan-Dec 2025.
- **Sampling:** exception-based — size: None — Full review of all logged exceptions to assess timeliness and adequacy of remediation, given the detective nature of the control and partial IT dependency reliability.
- **Step:** Inspect the exception log for completeness; for each exception, trace to root cause analysis, remediation action, target date, evidence of closure, and re-test by control owner. Confirm escalation to appropriate IT and business stakeholders.
- **Methodology:** Inspection
- **Evidence:** Exception log, remediation tickets, closure evidence, escalation emails or governance meeting minutes
- **Pass criteria:** All exceptions are tracked to closure with documented remediation, evidence of re-test, and timely escalation in line with policy; no aged or unresolved exceptions remain unaddressed.
- **Hours:** 8 — **Assigned to:** Mehmet Yilmaz

### ⚠️ Sufficiency Flags

- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## Resource Summary

🔴 **Jan Bakker**: 130h assigned / 40h available (delta: 90h)
🔴 **Sara Li**: 138h assigned / 24h available (delta: 114h)
🟢 **Mehmet Yilmaz**: 32h assigned / 32h available (delta: 0h)
🔴 **Priya Nair**: 26h assigned / 16h available (delta: 10h)
🔴 **Lars Jensen**: 28h assigned / 20h available (delta: 8h)

### 🚨 Resource Alerts

- Jan Bakker: 130h assigned vs 40h available (+90h overrun)
- Sara Li: 138h assigned vs 24h available (+114h overrun)
- Priya Nair: 26h assigned vs 16h available (+10h overrun)
- Lars Jensen: 28h assigned vs 20h available (+8h overrun)