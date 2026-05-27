# Audit Work Program
_Generated: 2026-05-26 15:31 — Scope: Jan-Dec 2025_

---
## CTRL-0001 — Supervisor approval of high-risk journal and close activities for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0001 — As a result of Lack of controls over journal entry posting, there is a risk that unauthorized or unsupported journal entries are recorded, leading to financial statements are materially misstated.  
**Significance:** High  
**Control objective:** To prevent unauthorized or unsupported journal entries from being recorded by ensuring supervisory approval is obtained before posting high-risk journal entries and revenue close activities.  
**Frequency:** Monthly  
**Owner:** Financial Reporting Manager

### Test of Design
- **Step:** Obtain and review the journal entry approval workflow configuration in the General Ledger system to confirm that the control is configured to require supervisor approval for high-risk journal entries before posting.
- **Methodology:** Inspection of system configuration and inquiry with Financial Reporting Manager
- **Evidence:** System configuration screenshots, workflow approval settings documentation, Financial Reporting Manager interview notes
- **Pass criteria:** Control is designed to require supervisor approval for high-risk journal entries prior to posting, with approval authority assigned to an appropriate supervisor role, and approval is mandatory before transaction posting.
- **Hours:** 3 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All journal entries posted to the General Ledger system during January-December 2025 that meet high-risk criteria (including revenue-related entries, manual entries, unusual amounts, intercompany entries).
- **Sampling:** Stratified sampling — size: 60 — High significance control over financial reporting requires robust testing. Stratified approach to ensure representation of high-risk journal entry types (revenue, adjustments, cutoff, account reconciliations) across all 12 months. Sample size of 60 provides 95% confidence level for high-risk population.
- **Step:** Select a stratified sample of 60 high-risk journal entries across the January-December 2025 period and trace each entry to evidence of supervisor approval within the workflow system before posting date.
- **Methodology:** Inspection of workflow approval records and re-performance of control execution
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT je_id, je_date, je_amount, je_description, je_posting_date, approver_id, approval_date, risk_classification FROM journal_entries WHERE posting_date BETWEEN '2025-01-01' AND '2025-12-31' AND risk_classification IN ('Revenue', 'Manual', 'Intercompany', 'Period_Adjustment') AND approval_required_flag = 1 ORDER BY je_date; CROSS_REFERENCE je_id WITH workflow_approval_table WHERE approval_status = 'Approved' AND approval_date < posting_date;`
- **Evidence:** Journal entry transaction records from General Ledger system, workflow approval logs with timestamp and approver identification, approval evidence (email, system-generated approval record)
- **Pass criteria:** 100% of sampled high-risk journal entries contain documented supervisor approval in the workflow system prior to posting date, with approval authority confirmed as appropriate supervisory role.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All supervisor user accounts granted approval authority in the journal entry workflow during January-December 2025.
- **Sampling:** Full population — size: None — Supervisory approval authority is critical control point; full population review ensures all approvers are appropriately authorized and active throughout the period.
- **Step:** Obtain the list of all supervisor accounts with journal entry approval authority and confirm each approver's job title, department, and authorization period aligns with Financial Reporting Manager delegation.
- **Methodology:** Inquiry and inspection of system access control documentation
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT user_id, user_name, job_title, department, approval_authority_level, authority_grant_date, authority_revoke_date FROM system_user_permissions WHERE workflow_role = 'JE_Approver' AND active_flag = 1 ORDER BY user_name; CROSS_REFERENCE WITH hr_system WHERE employment_status = 'Active' DURING '2025-01-01' TO '2025-12-31';`
- **Evidence:** System access control report showing supervisor approval authority, Human Resources employment records, Financial Reporting Manager delegation documentation
- **Pass criteria:** All supervisors with approval authority hold appropriate supervisory positions within Financial Reporting or Accounting function, authority is formally delegated by Financial Reporting Manager, and no unauthorized or inactive user accounts retain approval rights.
- **Hours:** 2 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** Journal entries from the stratified sample of 60 entries that contain approval evidence; focus on entries where approval date is close to posting date (within 1 business day).
- **Sampling:** Exception-based — size: None — Identify and investigate any entries where approval timing is compressed, suggesting potential circumvention or retroactive approval.
- **Step:** Review approval timing patterns across the effectiveness sample to identify any entries where supervisor approval was obtained immediately prior to or after posting (zero-day or same-day approvals), and investigate approval method and circumstance.
- **Methodology:** Analytical procedure and inquiry
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd; je_data = pd.read_csv('journal_entries_2025.csv'); je_data['approval_posting_gap_days'] = (je_data['posting_date'] - je_data['approval_date']).dt.days; suspect_entries = je_data[je_data['approval_posting_gap_days'] <= 0]; analyze_distribution(suspect_entries['approval_posting_gap_days']); flag_entries_where(approval_posting_gap_days_absolute_value < 1); print(suspect_entries[['je_id', 'je_description', 'je_amount', 'approval_posting_gap_days', 'approver_id']]);`
- **Evidence:** Workflow approval timestamps, approval method documentation (system-generated vs. manual), Financial Reporting Manager or supervisor inquiry responses regarding approval timing
- **Pass criteria:** Supervisory approvals occur prior to journal entry posting with sufficient review time (minimum 1 business day advance approval preferred); any same-day or retroactive approvals are investigated and documented with legitimate business justification.
- **Hours:** 4 — **Assigned to:** Sara Li

**ToE 4**
- **Population:** All rejected or pending journal entries in the workflow system during January-December 2025 that were not ultimately posted.
- **Sampling:** Full population — size: None — Rejection or pending status indicates control is functioning to prevent posting; full review confirms control was effective in halting inappropriate entries.
- **Step:** Obtain listing of all journal entries that were rejected by supervisor approval or remain pending in the workflow queue, confirm rejection reasons are documented, and verify rejected entries were not subsequently posted.
- **Methodology:** Inspection and analytical procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT je_id, je_date, je_description, je_amount, workflow_status, rejection_reason, submitter_id, approver_id, submission_date, rejection_date FROM journal_entries WHERE posting_date BETWEEN '2025-01-01' AND '2025-12-31' AND workflow_status IN ('Rejected', 'Pending', 'Withdrawn') AND posting_flag = 0 ORDER BY rejection_date DESC; VERIFY no_duplicate_posting_of_same_je_id;`
- **Evidence:** Workflow status reports, rejection reason documentation, journal entry posting ledger confirming non-posting of rejected entries
- **Pass criteria:** All rejected entries remain unposted; rejection reasons are documented and reflect legitimate control findings (unsupported, unauthorized, or incomplete documentation); no evidence of rejected entries being resubmitted and posted without proper correction and re-approval.
- **Hours:** 3 — **Assigned to:** Jan Bakker

**ToE 5**
- **Population:** High-risk journal entries from the effectiveness sample that were posted; focus on revenue-related entries for January-December 2025.
- **Sampling:** Judgmental — size: 15 — Target revenue entries from the 60-entry stratified sample (estimated 20-25% of high-risk entries) to test design objective of revenue recognition accuracy and period correctness.
- **Step:** Select 15 revenue-related high-risk journal entries from the sample, review supporting documentation (revenue contracts, invoices, delivery evidence, period determination), and confirm revenue recognition is accurate and recorded in the correct accounting period.
- **Methodology:** Inspection and re-performance
- **Evidence:** Journal entry detail, supporting revenue documentation (contracts, invoices, shipping evidence), accounting period calendars, supervisor approval notes
- **Pass criteria:** Revenue journal entries are supported by appropriate documentation; revenue amount, date, and period classification are accurate and comply with applicable revenue recognition standards; supervisor approval confirms review of supporting documentation.
- **Hours:** 5 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0002 — Independent analytics of unusual financial close activity for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0001 — As a result of Lack of controls over journal entry posting, there is a risk that unauthorized or unsupported journal entries are recorded, leading to financial statements are materially misstated.  
**Significance:** High  
**Control objective:** To detect unauthorized or unsupported journal entries, particularly those affecting revenue recognition, through independent analytical review of unusual financial close activity.  
**Frequency:** Monthly  
**Owner:** Controller

### Test of Design
- **Step:** Evaluate the design and operating logic of the independent analytics control by reviewing the analytical procedures, data sources, exception thresholds, and management's response procedures.
- **Methodology:** Inquiry with the Controller and accounting team; inspection of control documentation, analytics scripts, exception reports, and review logs.
- **Evidence:** Control design documentation, analytical procedure specifications, data lineage documentation, exception threshold definitions, sample monthly analytics reports, evidence of management review and sign-off.
- **Pass criteria:** Design is deemed effective if: (1) analytics are applied to a complete population of journal entries each month, (2) exception thresholds are clearly defined and documented, (3) there is documented evidence of independent review by appropriate personnel, and (4) a formal escalation/investigation process exists for identified exceptions.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All journal entries posted to the general ledger during the period January 2025 through December 2025, excluding automated system-generated entries from standard billing and payroll processes.
- **Sampling:** Stratified sampling based on entry amount and account type — size: 120 — High-risk population of 12 months × ~30 entries flagged monthly by analytics plus selection of entries below exception thresholds to test control sensitivity. Stratification by amount (top 20 by value) and account (revenue, unusual general ledger codes).
- **Step:** Select a stratified sample of journal entries from each month (Jan-Dec 2025) and verify that each entry was subject to the independent analytics control and that any exceptions were appropriately identified and investigated.
- **Methodology:** Inspection of monthly analytics exception reports; re-performance of analytical procedures on sample entries using independently sourced financial data; inquiry of Controller regarding investigation and resolution of flagged exceptions.
- **CAAT tool:** Python
- **CAAT pseudocode:** `1. Extract general ledger data from source system (GL table) for Jan-Dec 2025
2. Filter entries by control scope (exclude automated payroll/billing; include manual/unusual entries)
3. Calculate analytical thresholds (e.g., entries > 95th percentile by amount, entries in sensitive accounts, entries outside normal period patterns)
4. Identify entries that should have triggered exception flags
5. Cross-reference with actual monthly exception reports generated by control
6. Measure precision (% of true exceptions captured) and recall (% of flagged entries that were genuine exceptions)
7. For stratified sample of 120 entries, verify investigation evidence and resolution in GL`
- **Evidence:** Monthly analytics exception reports (Jan-Dec 2025); GL transaction detail with posting dates and amounts; control owner's investigation and sign-off documentation; any adjusting entries made as a result of exception investigations; evidence of timely review (dated approvals).
- **Pass criteria:** Test passes if: (1) ≥95% of exceptions identified in the control's analytics were documented and investigated, (2) investigation evidence and resolution are contemporaneous (within 5 business days of exception identification), (3) no material unsupported entries from the sample were missed by the analytics, (4) at least one exception per month was identified and documented, demonstrating ongoing control operation.
- **Hours:** 14 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All monthly analytics exception reports issued by the control for the period January 2025 through December 2025 (12 reports).
- **Sampling:** Full population review of monthly exception reports — size: 12 — Detective control operates monthly; full population review ensures consistent operation across all periods and allows assessment of frequency and nature of exceptions.
- **Step:** Obtain all 12 monthly analytics exception reports for 2025 and verify that reports were generated, reviewed, and signed off by the Controller in a timely manner each month.
- **Methodology:** Inspection of exception report files (dates, content, sign-offs); inquiry of the Controller regarding report generation frequency and escalation procedures.
- **Evidence:** 12 monthly exception reports (Jan-Dec 2025) with evidence of generation timestamp and management review/approval (dated signatures or system logs).
- **Pass criteria:** Test passes if: (1) all 12 monthly reports are present, (2) each report is dated within the close period (by 10th business day following month-end), (3) each report bears evidence of review and approval by the Controller or designate, and (4) reports show consistent application of the analytics logic (e.g., same threshold definitions, same account scope).
- **Hours:** 4 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** All exceptions flagged by the independent analytics control during January 2025 through December 2025 (estimated 15–30 total exceptions across 12 months).
- **Sampling:** Exception-based review (full population of exceptions) — size: None — All exceptions identified by a detective control should be investigated to assess whether the control is functioning properly and preventing material misstatements.
- **Step:** For each exception identified by the analytics control, trace the exception to supporting documentation (e.g., invoice, authorization, business justification) and verify that management investigated and resolved the exception.
- **Methodology:** Inspection of exception log; inquiry of personnel responsible for exception investigation; tracing to supporting business documentation and GL adjustment records.
- **Evidence:** Analytics exception logs by month; supporting documentation for each exception (invoice, purchase order, contract, email authorization, management memo); investigation notes and resolution records; any correcting journal entries with approval evidence.
- **Pass criteria:** Test passes if: (1) for ≥90% of identified exceptions, there is documented investigation and resolution, (2) investigation and resolution occur within 5 business days of exception identification, (3) no exceptions are left unresolved for more than 10 business days, and (4) for any correcting entry, there is a secondary review/approval.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** Configuration and change history of the independent analytics tool/process for the period January 2025 through December 2025.
- **Sampling:** Full population review of system configuration and change logs — size: None — IT-dependent control requires verification that the underlying system configuration remains consistent and that any changes are documented and authorized.
- **Step:** Review system configuration records and change logs for the analytics platform/process to verify that the control logic, data sources, exception thresholds, and user access remain consistent and authorized throughout 2025.
- **Methodology:** Inspection of system configuration snapshots (monthly or per-change); review of system change management logs; inquiry of IT control owner regarding any configuration changes.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `1. Extract system configuration from analytics platform database for each month (Jan-Dec 2025)
2. Identify all configuration parameters (thresholds, GL account lists, exception rules, data source queries)
3. Compare month-to-month to identify any changes
4. For each change detected, cross-reference with IT change management records to verify authorization and documentation
5. Report any untracked or unauthorized changes
6. Verify user access logs to ensure only authorized personnel can modify analytics rules`
- **Evidence:** System configuration snapshots or audit logs from analytics platform; IT change management records; approval documentation for authorized changes; system access logs; system administrator review checklist.
- **Pass criteria:** Test passes if: (1) all configuration changes are documented in IT change management records, (2) all changes are approved by appropriate personnel (IT control owner and/or Controller), (3) no unauthorized changes are detected, (4) configuration parameters (thresholds, data sources) remain consistent month-to-month unless formally changed and documented, and (5) user access is restricted to appropriate personnel only.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period

---
## CTRL-0003 — Supervisor approval of high-risk journal and close activities for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0002 — As a result of Inadequate segregation of duties in the journal entry process, there is a risk that unauthorized journal entries are posted without detection, leading to revenue figures are overstated or understated in financial reports.  
**Significance:** High  
**Control objective:** To prevent unauthorized or erroneous journal entries from being posted without supervisory review and approval, thereby mitigating the risk of revenue overstatement or understatement.  
**Frequency:** Monthly  
**Owner:** Financial Reporting Manager

### Test of Design
- **Step:** Interview the Financial Reporting Manager to confirm the existence, design, and operating procedures of the supervisor approval control for high-risk journal entries. Obtain and review the approval workflow documentation, system configuration, and any approval policy or procedure documents.
- **Methodology:** Inquiry and inspection
- **Evidence:** Workflow approval documentation, system configuration screenshots, approval policy or procedure manual, interview notes with Financial Reporting Manager
- **Pass criteria:** Control is formally documented; supervisor approval workflow is configured in the system; approval is required for high-risk journal entries before posting; control procedures are clearly defined and communicated.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All journal entries posted to the general ledger during the audit scope period (Jan-Dec 2025), filtered to identify high-risk journal entries (e.g., entries above a defined threshold, entries made by non-accounting staff, entries outside normal business hours, or entries related to revenue recognition)
- **Sampling:** Stratified sampling with focus on high-risk transactions; exceptions-based approach for entries posted without approval evidence — size: 60 — High-risk control with significant financial impact; stratified approach ensures representation of high-risk entry categories; monthly frequency dictates 12 monthly cycles; sample of 60 entries (5 per month) balances precision with resource constraints
- **Step:** Select a stratified sample of 60 high-risk journal entries from the general ledger population across the 12-month audit period. For each sampled entry, trace to the approval workflow system and verify that supervisory approval evidence exists prior to posting.
- **Methodology:** Inspection and re-performance; analytical procedure (data extraction and matching)
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT je.journal_entry_id, je.entry_amount, je.entry_date, je.posted_date, je.created_by, je.revenue_related_flag, je.entry_amount_threshold_flag, wa.approval_status, wa.approver_id, wa.approval_date FROM general_ledger_journal_entries je LEFT JOIN workflow_approvals wa ON je.journal_entry_id = wa.je_id WHERE je.posted_date BETWEEN '2025-01-01' AND '2025-12-31' AND (je.revenue_related_flag = 1 OR je.entry_amount_threshold_flag = 1) AND je.entry_amount > [threshold amount] ORDER BY je.entry_date; IDENTIFY entries with NULL approval_date or approval_status != 'APPROVED'; COUNT exceptions and calculate exception rate.`
- **Evidence:** General ledger transaction detail report (source system export); workflow approval system records; approval evidence (email confirmations, system logs, approval forms); exception log documenting entries without supervisory approval
- **Pass criteria:** 100% of sampled high-risk journal entries must have documented supervisory approval prior to posting; no exceptions permitted; approval timestamps must precede posting timestamps; approver must be a supervisor-level role or above
- **Hours:** 12 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** Supervisor approval workflow configuration and IT system controls governing the journal entry approval process for the period Jan-Dec 2025
- **Sampling:** Full population; IT control evaluation — size: None — IT-dependent control; evaluation of system configuration and access controls is required to assess control reliability; no sampling appropriate for IT control design review
- **Step:** In coordination with IT, verify that the journal entry approval workflow system is configured to prevent posting of high-risk entries without supervisory approval. Evaluate access controls: confirm that supervisors are the only users with override capability; confirm that approval workflows cannot be bypassed; confirm that system logs capture all approval events.
- **Methodology:** Inspection, observation, re-performance; IT control review
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT user_id, user_role, override_capability, approval_authority_level FROM system_access_control_table WHERE module = 'journal_entry_approval' AND access_type IN ('APPROVAL', 'OVERRIDE'); VERIFY that override_capability is restricted to supervisor roles and above; AUDIT system_event_log for any approval workflow bypasses or manual overrides during audit period: SELECT event_id, event_type, user_id, timestamp FROM system_event_log WHERE module = 'journal_entry_approval' AND event_type IN ('BYPASS', 'OVERRIDE', 'EXCEPTION_APPROVAL') ORDER BY timestamp;`
- **Evidence:** IT system access control documentation; system configuration settings; user role and authorization matrix; system audit logs; IT security assessment reports; screenshots of workflow configuration; database query results
- **Pass criteria:** Approval workflow cannot be bypassed; supervisors are the only user roles with approval authority; system prevents posting of high-risk entries with pending approval status; all approval events are logged with user ID and timestamp; no unauthorized overrides detected in system logs
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** Monthly approval logs and workflow records for all supervisors responsible for journal entry approvals during Jan-Dec 2025
- **Sampling:** Full population review across all 12 monthly cycles — size: None — Control frequency is monthly; full population ensures assessment of control operation across entire audit period; exception-based identification of months with control failures
- **Step:** Obtain monthly approval logs from the workflow system for all 12 months of the audit period. Verify that supervisory approvals were performed and documented in each month. Identify any months where approvals were not completed or were significantly delayed. Review exception reports or audit trails for any entries approved by non-supervisory staff or any overrides.
- **Methodology:** Inspection, analytical procedure
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd; approval_logs = pd.read_csv('monthly_approval_logs_2025.csv'); approval_logs['approval_date'] = pd.to_datetime(approval_logs['approval_date']); approval_logs['entry_date'] = pd.to_datetime(approval_logs['entry_date']); approval_logs['approval_lag_days'] = (approval_logs['approval_date'] - approval_logs['entry_date']).dt.days; monthly_summary = approval_logs.groupby(pd.Grouper(key='approval_date', freq='M')).agg({'approval_status': ['count', lambda x: (x == 'APPROVED').sum()], 'approval_lag_days': ['mean', 'max']}); exceptions = approval_logs[(approval_logs['approval_lag_days'] > 5) | (approval_logs['approval_status'] == 'PENDING')]; print(monthly_summary); print(f'Exceptions identified: {len(exceptions)}')`
- **Evidence:** Monthly approval log reports (system exports); approval workflow audit trails; exception reports; trend analysis by month
- **Pass criteria:** Approvals completed in all 12 months; no month shows zero approvals; approval lag time is within acceptable parameters (e.g., same business day or within 1 business day); no pending approvals at month-end; no entries approved by unauthorized personnel
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** Sample of high-risk journal entries selected from each month of the audit period (Jan-Dec 2025) with documented supervisory approvals
- **Sampling:** Judgmental sampling focused on entries approved near the approval deadline; random selection of entries across all high-risk categories — size: 30 — Testing control operation consistency and supervisor diligence; judgmental focus on edge cases (entries approved at deadline) to assess control effectiveness under time pressure; sample of 30 (2-3 per month) tests consistency across the period
- **Step:** For the sample of 30 high-risk journal entries with supervisory approval, examine the underlying business documentation (revenue contracts, invoices, supporting memos) to confirm that the entry was appropriately approved and that the supervisor's approval decision was substantively justified. Verify that the entry amount, account coding, and business rationale align with the supervisor's documented approval comments, if any.
- **Methodology:** Inspection, re-performance of supervisor approval logic
- **Evidence:** Journal entry forms with approval sign-offs; supporting business documentation (contracts, invoices, revenue recognition memos); approval comments or justification notes; supervisor approval email or system notification records
- **Pass criteria:** Supervisor approval comments or evidence demonstrate review of business rationale; entry documentation supports the journal entry amount and accounts; no evidence of rubber-stamp approvals or review without substantive consideration
- **Hours:** 10 — **Assigned to:** Lars Jensen

---
## CTRL-0004 — Independent analytics of unusual financial close activity for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0002 — As a result of Inadequate segregation of duties in the journal entry process, there is a risk that unauthorized journal entries are posted without detection, leading to revenue figures are overstated or understated in financial reports.  
**Significance:** High  
**Control objective:** To detect unauthorized or erroneous journal entries through independent analytical review of unusual financial close activity, preventing revenue misstatement.  
**Frequency:** Monthly  
**Owner:** Controller

### Test of Design
- **Step:** Obtain and review the control procedure documentation, including the analytics query/report specifications, thresholds for identifying unusual activity, and evidence of monthly execution.
- **Methodology:** Inspection and Inquiry
- **Evidence:** Control documentation, analytics procedure manual, system configuration screenshots, Controller interview notes
- **Pass criteria:** Control procedure is formally documented, thresholds are defined and reasonable, analytics tool/query is configured to identify unusual journal entry patterns, and evidence exists that the control has been executed at least once during the audit period.
- **Hours:** 3 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All journal entries posted to revenue accounts (GL codes 4000-4999) during Jan-Dec 2025, sourced from the General Ledger system.
- **Sampling:** Full population analytical review with exception-based follow-up — size: None — As an IT-dependent detective control, the entire monthly dataset must be tested to confirm the analytics are executed consistently and identify all exceptions flagged by the control.
- **Step:** Obtain the monthly unusual activity analytics reports generated by the Controller for all 12 months (Jan-Dec 2025). Verify that the reports were produced and reviewed monthly, and extract all exceptions flagged by the analytics.
- **Methodology:** Inspection of reports and Analytical procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT je.journal_entry_id, je.entry_date, je.amount, je.description, je.created_by, je.approved_by, je.account_code FROM journal_entries je WHERE je.account_code BETWEEN '4000' AND '4999' AND je.entry_date BETWEEN '2025-01-01' AND '2025-12-31' ORDER BY je.entry_date, je.amount DESC; IDENTIFY entries exceeding monthly threshold variance (e.g., >2 std dev from monthly average), reverse entries, duplicate entries, or entries posted outside standard close period; CROSS-REFERENCE flagged entries against Controller's monthly exception reports.`
- **Evidence:** Monthly analytics reports (12 reports for Jan-Dec 2025), GL detail transaction report, exception tracking logs, Controller sign-offs on reviews
- **Pass criteria:** All 12 months have documented evidence of analytics execution; exceptions flagged in the analytics align with data-driven unusual patterns; Controller has documented review and sign-off for each month; no material unauthorized or erroneous entries remain undetected for more than one month.
- **Hours:** 8 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All exceptions flagged by the monthly analytics reports for Jan-Dec 2025 (12 months).
- **Sampling:** Full population of flagged exceptions — size: None — Every exception identified by the detective control must be traced to verify that subsequent investigation, approval, or correction was documented.
- **Step:** For each exception flagged in the monthly analytics, trace the exception to supporting documentation including: journal entry authorization, business justification, supervisor approval, and evidence of correction or reversal if applicable. Verify that no unauthorized or erroneous entry remained unresolved.
- **Methodology:** Inspection and Re-performance
- **Evidence:** Exception logs, journal entry supporting documentation (email approvals, requests, amendments), GL reversal/correction entries, supervisor sign-offs, email correspondence
- **Pass criteria:** 100% of flagged exceptions are traced to business justification and supervisory approval; no exceptions remain unexplained or unresolved; any unauthorized entries are immediately reversed; control is operating effectively to prevent revenue misstatement.
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** Control configuration settings and IT system environment for the analytics tool/query used in the monthly unusual activity review.
- **Sampling:** Full population assessment — size: None — As an IT-dependent control, the reliability of the underlying system must be assessed to confirm the analytics are operating as designed without interruption or error.
- **Step:** Review IT system change logs, access logs, and system availability records for Jan-Dec 2025 to confirm that the analytics tool remained properly configured, that no unauthorized changes were made, and that the system experienced no material downtime affecting monthly report generation.
- **Methodology:** Inspection of system logs and IT audit inquiry
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT change_id, change_date, changed_by, object_name, change_type, status FROM system_change_log WHERE object_name = 'unusual_activity_analytics' AND change_date BETWEEN '2025-01-01' AND '2025-12-31'; VERIFY no unauthorized or unapproved changes; CROSS-REFERENCE system availability logs to confirm no unexpected downtime during monthly close period (typically last 3 days of each month).`
- **Evidence:** System change management logs, IT access audit reports, system availability/uptime reports, IT configuration baselines, database backup logs
- **Pass criteria:** No unauthorized changes to the analytics query, thresholds, or system configuration; system availability was maintained at >99% during all monthly close periods; all changes were properly authorized and documented.
- **Hours:** 4 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** Monthly analytics reports and review evidence for a judgmental sample of 4 months across the year (Jan, Apr, Jul, Oct 2025) representing each quarter.
- **Sampling:** Judgmental stratified by quarter — size: 4 — Provides quarterly coverage to confirm sustained control operation throughout the year while managing audit effort on a monthly detective control.
- **Step:** For the 4 selected months, re-perform the analytical procedures independently: recalculate the unusual activity thresholds, identify outlier entries using the same methodology, and compare audit-identified exceptions to the Controller's reported exceptions. Assess whether the control is identifying all material unusual entries.
- **Methodology:** Re-performance and Analytical procedure
- **CAAT tool:** Python
- **CAAT pseudocode:** `IMPORT GL data for selected months (Jan, Apr, Jul, Oct 2025) filtered to revenue accounts (4000-4999); CALCULATE monthly average and standard deviation of journal entry amounts by account; IDENTIFY entries >2 standard deviations from mean, entries >specified threshold (e.g., $50k), reverse entries, and entries posted by non-standard users; COMPARE audit-identified exceptions to Controller-reported exceptions; CALCULATE control sensitivity (% of audit-identified exceptions detected by control); ASSESS threshold appropriateness.`
- **Evidence:** GL detail reports for selected months, audit-generated exception lists, Controller's monthly reports, variance analysis worksheets
- **Pass criteria:** Audit-identified exceptions match or are a subset of Controller-identified exceptions; control sensitivity ≥90% (control detects ≥90% of material unusual entries); no material entries were missed by the control.
- **Hours:** 5 — **Assigned to:** Sara Li

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0005 — Workflow approval and segregation-of-duties validation for access changes for Ensure system access is provisioned only to authorized personnel
**Risk:** RISK-0003 — As a result of Absence of a formal access review process, there is a risk that terminated or transferred employees retain active system access, leading to unauthorized transactions are processed leading to data integrity failures.  
**Significance:** Low  
**Control objective:** To prevent unauthorized system access by terminated or transferred employees through real-time workflow approval and segregation-of-duties validation.  
**Frequency:** Real-time  
**Owner:** Access Administration Lead

### Test of Design
- **Step:** Obtain and review the access change workflow system configuration, approval matrices, and segregation-of-duties rules to verify the control is designed to prevent unauthorized access provisioning.
- **Methodology:** Inspection and inquiry
- **Evidence:** Access management system configuration documentation, workflow approval rules configuration, segregation-of-duties matrix, Access Administration Lead interview notes.
- **Pass criteria:** Documented evidence confirms that: (1) workflow approval process requires authorization before access changes; (2) segregation-of-duties rules are configured to prevent conflicting access; (3) termination/transfer workflows trigger automated access review or removal.
- **Hours:** 3 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All access provisioning transactions processed through the workflow system for the period Jan 1 - Dec 31, 2025.
- **Sampling:** Stratified random sampling — size: 45 — Low significance risk with real-time preventive control; stratified by transaction type (new provisioning, modification, termination, transfer) to ensure coverage of key risk scenarios; sample size supports 90% confidence with acceptable precision.
- **Step:** Verify that all sampled access provisioning transactions have documented approval evidence in the workflow system prior to access grant.
- **Methodology:** Inspection and re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT access_transaction_id, employee_id, access_type, provisioning_date, approval_date, approver_id FROM access_log WHERE transaction_date >= '2025-01-01' AND transaction_date <= '2025-12-31' AND status = 'APPROVED' ORDER BY RAND() LIMIT 45; VERIFY approval_date < provisioning_date for all records.`
- **Evidence:** Access management system transaction logs, workflow approval records, approver credentials and authorization lists.
- **Pass criteria:** 100% of sampled transactions have documented approval by authorized approver prior to access provisioning date.
- **Hours:** 6 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All employee terminations and transfers recorded in Human Resources system for the period Jan 1 - Dec 31, 2025.
- **Sampling:** Exception-based with full population review — size: None — Critical control for terminated/transferred employee access removal; exception-based approach to identify all cases where termination/transfer occurred but access removal was not triggered or completed.
- **Step:** Match employee termination and transfer records from HR system against access removal transactions to identify any delays or missing removals.
- **Methodology:** Analytical procedure and re-performance
- **CAAT tool:** Python
- **CAAT pseudocode:** `Import HR termination/transfer data (effective_date, employee_id); Import access system removal logs (removal_date, employee_id); LEFT JOIN HR data to access removals ON employee_id; IDENTIFY records where removal_date > effective_date + 2 business days OR removal_date IS NULL; Flag exceptions with delay > 2 business days or no removal record.`
- **Evidence:** HR system termination and transfer records, access management system removal transaction logs, access provisioning system access status reports as of Dec 31, 2025.
- **Pass criteria:** 100% of terminated/transferred employees have access removed within 2 business days of effective termination/transfer date. Zero active access records for terminated employees.
- **Hours:** 5 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** Access provisioning transactions for the period Jan 1 - Dec 31, 2025, filtered for transactions where segregation-of-duties rules would prevent the access grant.
- **Sampling:** Exception-based full population review — size: None — Segregation-of-duties validation is a critical preventive control; exception-based review identifies all attempted or approved transactions that violate configured SOD rules.
- **Step:** Retrieve all access provisioning transactions and validate against the configured segregation-of-duties matrix to identify any approved transactions that would create SOD conflicts.
- **Methodology:** Analytical procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT a.access_transaction_id, a.employee_id, a.access_type, a.approver_id, a.status FROM access_log a WHERE a.transaction_date >= '2025-01-01' AND a.transaction_date <= '2025-12-31'; CROSS JOIN sod_rules r ON a.access_type = r.access_type_1; WHERE EXISTS (SELECT 1 FROM employee_access ea WHERE ea.employee_id = a.employee_id AND ea.access_type = r.access_type_2 AND ea.status = 'ACTIVE'); IDENTIFY a.status = 'APPROVED' as violations.`
- **Evidence:** Access management system transaction logs, segregation-of-duties rules configuration, employee access status reports, workflow approval records.
- **Pass criteria:** Zero approved access provisioning transactions that violate configured segregation-of-duties rules. Any SOD conflicts must be blocked at workflow level or escalated with documented exception approval.
- **Hours:** 5 — **Assigned to:** Sara Li

**ToE 4**
- **Population:** Sample of 25 access approval decisions rendered during Jan 1 - Dec 31, 2025.
- **Sampling:** Random sampling — size: 25 — Assess whether Access Administration Lead and approvers are adhering to workflow approval requirements and documented approval criteria.
- **Step:** Interview Access Administration Lead and sampled approvers regarding approval criteria, decision logic, and any overrides or exceptions to the workflow process.
- **Methodology:** Inquiry
- **Evidence:** Interview notes, documented approval criteria, workflow exception logs, approver training records.
- **Pass criteria:** Approvers demonstrate understanding of approval criteria and document rationale for decisions. No undocumented overrides or deviations from workflow approval process identified.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period

---
## CTRL-0006 — Periodic recertification of active and privileged access for Ensure system access is provisioned only to authorized personnel
**Risk:** RISK-0003 — As a result of Absence of a formal access review process, there is a risk that terminated or transferred employees retain active system access, leading to unauthorized transactions are processed leading to data integrity failures.  
**Significance:** Low  
**Control objective:** To detect and prevent unauthorized system access by terminated or transferred employees through quarterly recertification of active and privileged access rights.  
**Frequency:** Quarterly  
**Owner:** IT Security Manager

### Test of Design
- **Step:** Obtain and review the formal access recertification process documentation, including the policy framework, procedure manual, recertification templates, approval workflows, and evidence of IT Security Manager's assignment of responsibility.
- **Methodology:** Inspection and inquiry with IT Security Manager to understand the design of the quarterly recertification control, including scope, frequency, approval authorities, and remediation procedures.
- **Evidence:** Access recertification policy document, procedure manual, recertification templates, organizational charts showing control ownership, system access request/approval forms, and management's documented responsibilities.
- **Pass criteria:** A formal, documented quarterly recertification process exists that includes: (1) defined scope covering active and privileged access; (2) clear frequency (quarterly); (3) identified recertifiers/approvers; (4) documented approval mechanism; (5) defined remediation procedures for terminated/transferred employees; (6) evidence of IT Security Manager responsibility assignment.
- **Hours:** 3 — **Assigned to:** Lars Jensen

### Tests of Effectiveness
**ToE 1**
- **Population:** All four quarterly access recertification cycles completed during the audit scope period (Jan-Dec 2025): Q1 2025, Q2 2025, Q3 2025, Q4 2025.
- **Sampling:** Full population — size: 4 — Given the quarterly frequency and 12-month audit scope, all four recertification cycles are within scope. Full population testing ensures complete coverage and identifies any missed or delayed cycles.
- **Step:** For each quarterly recertification cycle, obtain the recertification sign-off reports, verify completion evidence, and confirm that all active and privileged user accounts were included in the review scope.
- **Methodology:** Inspection of recertification completion reports, sign-off documentation, and system-generated access reports to confirm scope coverage.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `Query HR and IAM systems to extract: (1) list of all employees with termination/transfer dates in 2025; (2) corresponding user account deactivation/transfer dates in access control systems; (3) gap analysis identifying any accounts that remained active beyond employee separation date; (4) cross-reference with recertification sign-off dates to identify if any separated employees were included in recertification scope after their departure.`
- **Evidence:** Quarterly recertification completion reports, sign-off evidence from IT Security Manager, system-generated active user access listings dated at each quarter-end, HR records of employee separations and transfers, access control system audit logs.
- **Pass criteria:** Each of the four quarterly recertification cycles is completed and documented with evidence of: (1) formal sign-off by IT Security Manager; (2) inclusion of all active and privileged accounts in scope; (3) documented review and approval by appropriate system owners/managers; (4) completion within the designated quarter; (5) no gaps between recertification cycles exceeding 90 days.
- **Hours:** 8 — **Assigned to:** Lars Jensen

**ToE 2**
- **Population:** All employees terminated or transferred during the audit scope period (Jan-Dec 2025) and their corresponding system access accounts.
- **Sampling:** Exception-based — size: None — Focus on separated employees (terminations and transfers) to identify control exceptions where access was not disabled within expected timeframe. Exception-based approach targets the specific risk—retained access by departed employees.
- **Step:** Extract all employee termination and transfer records from HR system. For each separated employee, query IAM/access control system to identify all system accounts provisioned and verify deactivation/transfer date. Calculate gap between employee separation date and account deactivation date.
- **Methodology:** Analytical procedure and data analytics using SQL to identify control exceptions.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT employee_id, termination_date, transfer_date, account_id, account_deactivation_date, account_transfer_date FROM hr_system INNER JOIN iam_system ON hr_system.employee_id = iam_system.employee_id WHERE termination_date BETWEEN '2025-01-01' AND '2025-12-31' OR transfer_date BETWEEN '2025-01-01' AND '2025-12-31' COMPUTE gap_days = DATEDIFF(account_deactivation_date, termination_date) WHERE gap_days > 5 (or organization's defined threshold) ORDER BY gap_days DESC; Separately identify any accounts remaining active with no deactivation/transfer date recorded.`
- **Evidence:** HR system export of terminated/transferred employees with separation dates, IAM system export of user accounts with creation, deactivation, and transfer dates, access control audit logs, recertification sign-off documentation indicating whether separated employees were addressed.
- **Pass criteria:** All system accounts for terminated employees are deactivated within 5 business days of termination date (or organization's defined SLA). All accounts for transferred employees are transferred or updated within 5 business days of transfer date. For any exceptions, evidence exists in the quarterly recertification documentation showing the issue was identified, escalated, and remediated. Zero accounts remain active for employees separated more than 30 days prior.
- **Hours:** 6 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** A representative sample of system access recertification sign-off forms completed by system owners/managers across all four quarterly cycles in 2025.
- **Sampling:** Stratified — size: 12 — Stratified sampling across four quarters (3 sign-offs per quarter) and across different system owner groups ensures representative coverage of the recertification control execution and validates that approvers are appropriately reviewing and certifying access. This balances detail with practical scope given low risk significance.
- **Step:** Select 12 recertification sign-off forms (3 per quarter) across different application systems. Verify that: (1) forms are completed and signed by appropriate system owner/manager; (2) date of sign-off is within the designated quarter; (3) form documents all active users with access to the system; (4) sign-off indicates explicit approval or documented exceptions.
- **Methodology:** Inspection of sign-off documentation and re-performance of approver's review by comparing documented access to current access control system data.
- **CAAT tool:** Python
- **CAAT pseudocode:** `Load recertification sign-off forms (12 selected samples) and current access control data. For each sample: (1) extract list of users documented in sign-off form; (2) query current IAM system for user access to same system; (3) compare for completeness—identify any users with current access not documented in sign-off; (4) identify any users documented in sign-off with no current system access (deactivated post sign-off); (5) flag sign-offs where approver signature/electronic approval is missing; (6) validate sign-off date falls within designated quarter.`
- **Evidence:** Original or scanned recertification sign-off forms with approver signatures/electronic approval records, system access control reports as of each quarter-end date, email confirmations of form receipt and approval.
- **Pass criteria:** All 12 sampled sign-off forms are: (1) completed and signed/approved by authorized system owner or manager; (2) dated within the designated quarter; (3) documented with complete list of active users (or documented exceptions with explanation); (4) reconcilable to access control system data with no unauthorized additions or omissions beyond documented exceptions.
- **Hours:** 5 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** All remediation actions identified during the four quarterly recertification cycles in 2025 (e.g., access removal, transfers, exception approvals).
- **Sampling:** Full population — size: None — All remediation actions should be tracked and completed as part of the control's detective and corrective mechanism. Full population review ensures the control's remediation closure is effective and that identified exceptions do not remain unresolved.
- **Step:** Obtain the recertification remediation tracking log or exception register for all four quarters. For each identified remediation action, verify: (1) action was documented during recertification; (2) action was completed within defined timeframe (e.g., 10 business days); (3) completion evidence is retained; (4) no remediation actions remain open beyond 30 days without documented justification.
- **Methodology:** Inspection of remediation tracking logs, status reports, and completion evidence (access removal confirmations, transfer completion records, exception approvals).
- **Evidence:** Recertification remediation tracking log or exception register, access removal/modification logs from IAM system, email approvals of documented exceptions, follow-up status reports from IT Security Manager.
- **Pass criteria:** All identified remediation actions are: (1) documented in the tracking log with clear description, owner, and target completion date; (2) completed within 10 business days or per organization's defined SLA; (3) completion evidence is attached to the remediation record; (4) zero remediation actions remain open beyond 30 days without documented, approved exception and compensating controls.
- **Hours:** 4 — **Assigned to:** Priya Nair

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0007 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0004 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To verify that IT general controls (ITGC) and IT process environment (IPE) validation procedures are designed and executed monthly to ensure system access, changes, operations, and validation controls are sufficient to mitigate IT dependency risks.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and review the ITGC and IPE validation review policy, procedure documentation, and control design specification for UC6-derived risks. Interview the IT Control Owner to understand the design intent, scope of review activities, and validation criteria applied.
- **Methodology:** Inquiry and inspection of control design documentation
- **Evidence:** Control policy document, procedure manual, process flowchart, scope definition, validation checklist template, IT Control Owner interview notes
- **Pass criteria:** Policy and procedures exist and clearly define: (1) monthly review frequency, (2) specific ITGC and IPE validation activities, (3) scope of UC6-derived risk coverage, (4) validation criteria and acceptance thresholds, (5) review and approval responsibilities, (6) documentation retention requirements.
- **Hours:** 5 — **Assigned to:** Priya Nair

### Tests of Effectiveness
**ToE 1**
- **Population:** All ITGC and IPE validation reviews performed by IT Control Owner for UC6-derived risks during the period January 2025 - December 2025 (12 monthly reviews expected)
- **Sampling:** Stratified sampling - select reviews across all four quarters to ensure seasonal variance capture and control consistency over full audit period — size: 6 — Sample 6 monthly reviews (50% of population) to provide sufficient evidence of control execution over time while maintaining efficiency. Stratified approach (2 reviews per quarter) ensures uniform distribution and mitigates risk of sampling period with exceptional controls.
- **Step:** For each sampled ITGC and IPE validation review, obtain the completed validation documentation package and trace through the review execution to confirm all required steps were performed and documented.
- **Methodology:** Inspection of control evidence and re-performance of validation steps
- **Evidence:** Monthly ITGC/IPE validation review worksheets, completed validation checklists, system access audit logs, change management logs, incident/deviation reports, review sign-off records, supporting system reports (access listings, change request history, IPE test results)
- **Pass criteria:** For each of the 6 sampled reviews: (1) review executed in the correct month, (2) all prescribed validation procedures documented as completed, (3) validation criteria applied consistently, (4) exceptions or findings identified and escalated appropriately, (5) review approved and signed off by IT Control Owner or delegate, (6) supporting evidence retained and traceable.
- **Hours:** 12 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All documented exceptions, deviations, or findings identified in ITGC and IPE validation reviews during January 2025 - December 2025, and their corresponding remediation or closure records
- **Sampling:** Exception-based - identify and review all exceptions logged across the 12 monthly reviews; if exception volume exceeds 15 items, apply risk-based sampling prioritizing high-risk exceptions (access violations, unauthorized changes, failed validations) — size: None — Exception-based approach ensures audit focus on deviations from expected control performance. All exceptions reviewed unless volume requires risk-based prioritization to maintain efficiency.
- **Step:** Obtain the exception or deviation log from ITGC/IPE reviews. For each exception, verify that the finding was documented, evaluated for severity/risk impact, and either corrected immediately, escalated for remediation, or accepted as a residual risk with documented justification.
- **Methodology:** Inspection of exception logs and re-performance of exception evaluation and closure procedures
- **Evidence:** Exception/finding logs, incident reports, remediation plans, corrective action tracking records, management approval of risk acceptance decisions, closure documentation
- **Pass criteria:** All exceptions documented with: (1) clear description of the control deviation, (2) root cause analysis, (3) timely response (remediation initiated within defined SLA or escalation to management), (4) evidence of closure or risk acceptance decision, (5) sign-off by appropriate authority.
- **Hours:** 8 — **Assigned to:** Lars Jensen

**ToE 3**
- **Population:** ITGC and IPE validation review documentation and system access/change control logs for a representative month (select one month with documented activity from the 12-month period)
- **Sampling:** Judgmental selection of one representative month based on review activity volume and exception presence; validate across 100% of transactions/records within that selected month — size: None — Full population review of one month provides deep-dive validation of control execution detail while maintaining resource efficiency. Judgmental selection ensures a month with sufficient transaction activity to test control mechanisms.
- **Step:** Select one representative month from the 12-month period. Obtain the validation documentation and reconcile the control owner's validation findings against actual system-generated access and change logs. Verify that all material access grants, privilege changes, and system modifications were reviewed and validated in the ITGC/IPE process.
- **Methodology:** Inspection, re-performance, and analytical procedures comparing control documentation to source system logs
- **CAAT tool:** SQL
- **CAAT pseudocode:** `Extract access grant records and change request records from system logs for the selected month. Cross-reference against the ITGC/IPE validation review worksheet to confirm: (1) all access grants included in validation scope, (2) all significant changes reviewed, (3) any discrepancies between system logs and validation documentation identified. Generate variance report highlighting any access events or changes not captured in the validation review.`
- **Evidence:** ITGC/IPE validation worksheet for selected month, system access audit logs (extracts), change management system logs (extracts), SQL query results showing reconciliation of events to validation records
- **Pass criteria:** Reconciliation shows: (1) 100% of material access and change transactions captured in the validation review, (2) no significant access grants or changes occurred outside the validation scope without documented justification, (3) any excluded transactions clearly marked and rationale documented, (4) validation worksheet evidence aligns with system log detail.
- **Hours:** 10 — **Assigned to:** Sara Li

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period

---
## CTRL-0008 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0005 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To ensure that IT General Controls and Integrated Process Environment validation are sufficient to support reliance on the control and mitigate the underlying business risk.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and review the ITGC and IPE validation policy and procedures document. Conduct inquiry with IT Control Owner to understand the design of the validation process, including scope, frequency, assessment criteria, and documentation requirements. Verify that the control design contemplates system access restrictions, change management controls, operational controls, and IPE validation mechanisms.
- **Methodology:** Inquiry and Inspection
- **Evidence:** ITGC and IPE validation policy; procedure documentation; IT Control Owner interview notes; control design documentation
- **Pass criteria:** The control design document exists and clearly articulates the validation approach for ITGC and IPE components, with documented scope covering system access, change management, operations, and IPE validation. The IT Control Owner can articulate the design and demonstrate understanding of how the control mitigates the identified risk.
- **Hours:** 6 — **Assigned to:** Priya Nair

### Tests of Effectiveness
**ToE 1**
- **Population:** All monthly ITGC and IPE validation reviews performed during the audit scope period (January–December 2025). Source: IT control documentation repository and validation records maintained by IT Control Owner.
- **Sampling:** Stratified sampling by quarter (3 months per stratum) — size: 6 — 12 monthly reviews in the period; stratified by quarter to ensure representative coverage across the full year and detect any seasonal or cyclical weaknesses. Sample of 6 (50% of population) is justified given medium significance and partially reliable IT dependency.
- **Step:** Obtain the 6 selected monthly ITGC and IPE validation review records. Inspect each review document to verify that the validation was performed, that the scope included assessment of system access controls, change management controls, operational controls, and IPE validation, that findings or exceptions were identified and documented, and that evidence supporting the review conclusions is present.
- **Methodology:** Inspection and Analytical Procedure
- **Evidence:** Monthly ITGC and IPE validation review reports; validation checklists or assessment forms; supporting evidence (access logs, change records, system configuration documentation, IPE validation test results)
- **Pass criteria:** All 6 sampled monthly reviews are evidenced and complete. Each review demonstrates coverage of at least three of four control dimensions (system access, changes, operations, IPE validation). Review documentation includes date, reviewer identification, findings or sign-off of no exceptions, and is retained in the control evidence file. No material gaps in validation scope or documentation.
- **Hours:** 8 — **Assigned to:** Priya Nair

**ToE 2**
- **Population:** All exceptions, findings, or remediation items identified in the 12 monthly ITGC and IPE validation reviews during January–December 2025.
- **Sampling:** Exception-based (full population of exceptions) — size: None — All identified exceptions are tested to ensure timely and appropriate remediation, validating the detective control's ability to identify and drive resolution of ITGC and IPE deficiencies.
- **Step:** Obtain a listing of all exceptions or findings raised in the monthly validation reviews. For each exception, verify that: (1) it was documented with sufficient detail (system/process affected, nature of deficiency, risk implication); (2) remediation was assigned to a responsible party with a target closure date; (3) the exception was tracked to closure or remains open with documented justification; (4) evidence of remediation (e.g., policy update, access removal, change log, IPE revalidation) is available for closed exceptions.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT exception_id, exception_description, assigned_owner, target_closure_date, actual_closure_date, status FROM itgc_ipe_exceptions WHERE period BETWEEN '2025-01-01' AND '2025-12-31' ORDER BY target_closure_date; VERIFY that status = 'Closed' has supporting evidence linked; IDENTIFY exceptions WHERE status = 'Open' AND actual_date > target_date (overdue);`
- **Evidence:** Exception log or tracking register; exception detail records; remediation evidence files; closure verification documentation
- **Pass criteria:** 100% of exceptions are documented with clear description, assigned owner, and target date. Minimum 90% of exceptions targeted for closure in 2025 are closed with supporting remediation evidence. Any open or overdue exceptions are documented with management justification and do not indicate systemic control weakness.
- **Hours:** 7 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** Sample of 4 recent ITGC and IPE validation reviews (selected from the 6 already sampled in test 1, prioritising the most recent quarter). For each review, validate the underlying assertions by re-performing selective elements of the ITGC and IPE assessment.
- **Sampling:** Judgmental selection from effectiveness sample — size: 4 — Re-performance of a subset of reviews at point-in-time to independently verify that the control's assessment conclusions are accurate and that the underlying ITGC and IPE conditions are indeed as represented.
- **Step:** Select 4 of the sampled monthly reviews. For each, re-perform one or more of the core validation procedures: (1) system access verification—obtain a sample of 10 active user accounts and confirm access rights align with documented responsibilities and are revoked promptly upon termination; (2) change management—select 5 IT changes from the period and verify that change requests exist, approvals are documented, testing occurred, and implementation followed the change log; (3) operational controls—verify that system monitoring alerts are configured, reviewed daily, and escalation procedures are followed; (4) IPE validation—select one IPE transaction or interface and confirm that the validation mechanism (automated control, reconciliation, or manual review) is operating as designed.
- **Methodology:** Re-performance and Inspection
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd; access_data = extract_user_access_report(); terminated_users = get_terminated_employees('2025-01-01', '2025-12-31'); for user in sample(terminated_users, 10): verify_access_revocation(user, expected_revocation_date=termination_date + 5_days); print(f'Access revocation timeliness: {count_compliant}/{len(sample)}'); changes = extract_change_records('2025-Q4'); for change in sample(changes, 5): confirm_fields = ['request_id', 'approvals', 'test_evidence', 'implementation_date']; verify_completeness(change, confirm_fields); ipe_validations = extract_ipe_log(); for ipe in sample(ipe_validations, 2): verify_control_execution(ipe, expected_frequency='daily');`
- **Evidence:** User access reports; system access logs; change management records (requests, approvals, test reports, implementation logs); system monitoring logs and alert configuration; IPE validation logs and evidence of control execution
- **Pass criteria:** At least 8 of 10 tested user access removals are timely (within 5 business days of termination). All 5 sampled changes have complete change management documentation with evidence of testing. System monitoring is confirmed active and reviewed. IPE validation control is confirmed operating with expected frequency and producing documented evidence of validation.
- **Hours:** 10 — **Assigned to:** Lars Jensen

**ToE 4**
- **Population:** IT Control Owner's monthly validation review procedures and supporting templates or checklists used to standardize the assessment approach across all 12 months of 2025.
- **Sampling:** Full population (procedure documentation) — size: None — The procedure and tools are static; full review ensures consistency of approach is documented and available.
- **Step:** Obtain the IT Control Owner's written procedures or work instructions for conducting the monthly ITGC and IPE validation review. Review the procedure to confirm it addresses: (1) specific ITGC domains covered (system access, change management, IT operations, incident management); (2) IPE validation scope (list of key IPE processes or transactions); (3) assessment methodology (criteria, evidence sources, testing approach); (4) frequency and timing of reviews; (5) documentation and sign-off requirements; (6) escalation and exception handling process; (7) retention and archiving of review evidence. Verify that templates or checklists guide the reviewer through all required validation steps.
- **Methodology:** Inspection
- **Evidence:** IT Control Owner's written procedure document; validation checklists or templates; control work instructions; procedure version history and approval signatures
- **Pass criteria:** A current, approved procedure document exists dated in 2024 or 2025. The procedure is sufficiently detailed to enable consistent execution across different months and reviewers. All 7 procedural elements (ITGC domains, IPE scope, methodology, frequency, documentation, escalation, retention) are explicitly addressed. Templates or checklists are present and referenced in the procedure.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `POPULATION_NOT_RECONCILED` — Population has no tie-out to a system record or report
- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0009 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0006 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To ensure that IT General Controls (ITGC) and In-Process Exception (IPE) validation procedures are operating effectively to mitigate the risk of insufficient system access, change management, operations, or data validation controls.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and review the documented ITGC and IPE validation review procedures, including the control design documentation, review methodology, frequency, and evidence retention requirements.
- **Methodology:** Inspection and inquiry
- **Evidence:** Control design documentation, procedure flowcharts, control objective statements, and IT Control Owner interviews
- **Pass criteria:** Control design documentation clearly defines: (1) which ITGC and IPE components are reviewed, (2) the review frequency and timing, (3) the review methodology and criteria, (4) evidence of monthly execution, and (5) documented sign-off by IT Control Owner.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All monthly ITGC and IPE validation reviews performed by the IT Control Owner for the period January 2025 through December 2025 (12 monthly cycles expected)
- **Sampling:** Stratified sampling by quarter — size: 6 — Medium significance control with monthly frequency; stratified approach ensures representation across all four quarters of 2025 (minimum 1-2 months per quarter). Sample of 50% of months is appropriate for monthly control with moderate design effectiveness and partial IT dependency reliability.
- **Step:** Select and obtain the monthly ITGC and IPE validation review documentation for sampled months. Verify that reviews were performed, documented, and signed off by the IT Control Owner within the prescribed monthly timeframe.
- **Methodology:** Inspection of control execution evidence and re-performance of validation logic
- **Evidence:** Monthly review worksheets, exception logs, sign-off records, supporting ITGC assessment documentation, IPE validation exception reports, and IT Control Owner approval evidence
- **Pass criteria:** For each sampled month: (1) review documentation is present and dated within the month, (2) IT Control Owner signature/approval is evident, (3) scope of review covers defined ITGC and IPE validation areas, (4) documented evidence supports that review was performed (not just filed), (5) any exceptions identified are documented with follow-up actions, (6) no gap exceeds 5 business days beyond month-end.
- **Hours:** 12 — **Assigned to:** Priya Nair

**ToE 2**
- **Population:** All ITGC components and IPE validations reviewed during the sampled six monthly cycles (January, April, July, October 2025 plus two additional months selected by the audit team)
- **Sampling:** Full population of control components within sampled months — size: None — Once months are selected via stratified sampling, all ITGC and IPE components reviewed in those months will be assessed for completeness and appropriateness of the validation scope.
- **Step:** For each sampled monthly review cycle, verify that all required ITGC and IPE components were reviewed according to the documented control scope. Assess whether the review covered system access provisioning/termination, change management approvals, segregation of duties exceptions, batch/compensating controls, and IPE thresholds.
- **Methodology:** Inspection and analytical review
- **Evidence:** ITGC and IPE scope documentation, monthly review checklists, system access logs (sample), change request approvals (sample), exception reports, and IT Control Owner review notes
- **Pass criteria:** For each sampled month, the review scope encompasses all defined ITGC and IPE components per the control design. No material control areas (e.g., access management, change approvals, exception handling) are absent or skipped without documented justification. Review methodology aligns with the documented control procedures.
- **Hours:** 10 — **Assigned to:** Lars Jensen

**ToE 3**
- **Population:** All exceptions and findings raised during the six sampled monthly ITGC and IPE validation reviews
- **Sampling:** Full population of exceptions within sampled review cycles — size: None — All exceptions identified during the sampled months must be evaluated to assess the detective effectiveness of the control and appropriateness of remediation.
- **Step:** Obtain the exception register or log from each sampled monthly review. For each exception noted, verify that: (1) the exception is clearly documented with description and severity, (2) root cause analysis is performed, (3) remediation actions are defined with accountability and target dates, (4) follow-up occurs in subsequent months, and (5) closure is evidenced.
- **Methodology:** Inspection and re-performance of exception tracking
- **Evidence:** Exception logs, root cause analysis documents, remediation action plans, follow-up review notes, and closure evidence (e.g., re-testing results, process improvements implemented)
- **Pass criteria:** For 100% of exceptions identified: (1) exception is documented with sufficient detail, (2) root cause is documented, (3) remediation action is assigned and time-bound, (4) follow-up verification occurs within the next review cycle, (5) no exception remains open without documented justification beyond 60 days. If no exceptions are identified in a sample month, verify that the absence is reasonable given the control scope and documented in the review file.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** Evidence supporting the accuracy and completeness of ITGC and IPE data inputs used in the monthly validations for sampled review cycles
- **Sampling:** Judgmental sampling of supporting system data — size: None — Assess the reliability of source data feeding the ITGC and IPE validation control to determine whether the control operates on sufficiently accurate and complete information.
- **Step:** For two sampled monthly review cycles (e.g., one from Q1/Q2 and one from Q3/Q4), trace key ITGC and IPE validation inputs back to source systems. Verify that data on system access provisioning/termination, change approvals, batch exception counts, and IPE validation metrics are accurately captured and complete in the monthly review documentation.
- **Methodology:** Re-performance and analytical procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `SELECT COUNT(*), system_identifier FROM access_logs WHERE provisioning_date BETWEEN [month_start] AND [month_end] GROUP BY system_identifier; COMPARE to monthly review submission list. SELECT COUNT(*), approval_status FROM change_requests WHERE request_date BETWEEN [month_start] AND [month_end] GROUP BY approval_status; VERIFY against review exception log. SELECT COUNT(*) FROM batch_exceptions WHERE exception_date BETWEEN [month_start] AND [month_end] AND threshold_exceeded = true; RECONCILE to IPE summary.`
- **Evidence:** Monthly review data submission files, source system access logs, change request repositories, batch exception reports, system-generated metrics, and reconciliation documentation
- **Pass criteria:** Reconciliation of key ITGC and IPE metrics between source systems and monthly review documentation yields variance tolerances of <5% by count for any metric. Any identified variances are investigated and documented. If variances exceed tolerance, a material weakness in data quality supporting the control is indicated. IT Control Owner demonstrates understanding of data sources and validation procedures.
- **Hours:** 8 — **Assigned to:** Sara Li

### ⚠️ Sufficiency Flags

- `POPULATION_NOT_RECONCILED` — Population has no tie-out to a system record or report
- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## Resource Summary

🔴 **Jan Bakker**: 130h assigned / 40h available (delta: 90h)
🔴 **Sara Li**: 78h assigned / 24h available (delta: 54h)
🟢 **Mehmet Yilmaz**: 0h assigned / 32h available (delta: -32h)
🔴 **Priya Nair**: 35h assigned / 16h available (delta: 19h)
🔴 **Lars Jensen**: 49h assigned / 20h available (delta: 29h)

### 🚨 Resource Alerts

- Jan Bakker: 130h assigned vs 40h available (+90h overrun)
- Sara Li: 78h assigned vs 24h available (+54h overrun)
- Priya Nair: 35h assigned vs 16h available (+19h overrun)
- Lars Jensen: 49h assigned vs 20h available (+29h overrun)