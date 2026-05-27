# Audit Work Program
_Generated: 2026-05-26 13:58 — Scope: Jan-Dec 2025_

---
## CTRL-0001 — Supervisor approval of high-risk journal and close activities for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0001 — As a result of Lack of controls over journal entry posting, there is a risk that unauthorized or unsupported journal entries are recorded, leading to financial statements are materially misstated.  
**Significance:** High  
**Control objective:** To prevent unauthorized or unsupported journal entries from being posted to the general ledger by ensuring that all high-risk journal and period-close entries receive documented supervisor approval before processing, thereby mitigating the risk of material misstatement in revenue recognition.  
**Frequency:** Monthly  
**Owner:** Financial Reporting Manager

### Test of Design
- **Step:** Evaluate whether CTRL-0001 is suitably designed to prevent unauthorized or unsupported journal entries from being recorded. Obtain and review the documented control policy, workflow configuration, and approval hierarchy for high-risk journal entries. Confirm that: (1) the system enforces a mandatory supervisor approval step before high-risk journal entries can be posted; (2) the definition of 'high-risk' journal entries is formally documented and consistently applied; (3) segregation of duties exists between the journal entry preparer and the approving supervisor; (4) the workflow tool captures a timestamped, named approval record; and (5) there is a documented escalation or rejection path for entries that do not receive approval.
- **Methodology:** Inquiry, Inspection, and Observation — conduct structured interviews with the Financial Reporting Manager and the system administrator responsible for the workflow tool; inspect the workflow configuration screenshots or system design documentation; inspect the written policy or standard operating procedure governing journal entry approval; observe a live or demonstrated walkthrough of the approval workflow in the IT system.
- **Evidence:** 1. Journal entry approval policy / standard operating procedure (SOP); 2. IT system workflow configuration documentation or screenshots showing mandatory approval routing; 3. Role-based access control (RBAC) matrix confirming segregation between preparers and approvers; 4. Approval hierarchy / delegation of authority document; 5. Walkthrough notes and screenshots from observation of the live workflow.
- **Pass criteria:** The design is assessed as effective if: (a) the workflow system technically enforces approval before posting with no documented bypass capability; (b) the high-risk journal entry criteria are formally defined and aligned with the risk profile; (c) the preparer and approving supervisor roles are segregated with no overlap in system access rights; (d) the workflow generates a complete, immutable audit trail including approver name, timestamp, and entry reference; and (e) a documented rejection or escalation path exists.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All high-risk journal entries posted to the general ledger during the audit scope period January 1, 2025 to December 31, 2025, as extracted from the ERP/general ledger system. The population includes all entries flagged as 'high-risk' by the workflow system, encompassing period-close, manual revenue, accrual, and reclassification entries. Source system: ERP general ledger journal entry table (e.g., GL_JE_HEADERS / GL_JE_LINES or equivalent). Total population size to be confirmed upon data extraction.
- **Sampling:** Stratified random sampling — size: 25 — Given 12 monthly close cycles within the audit period and a High significance rating, a minimum sample of 25 items is selected in accordance with IIA guidance for high-significance controls tested at a monthly frequency. The population is stratified by month (approximately 2 items per month) to ensure coverage across all 12 periods and to detect any seasonal or period-specific control failures. If the total population is fewer than 50 items, full population testing will be applied.
- **Step:** For each sampled journal entry, verify that a valid supervisor approval was obtained prior to the entry being posted. Confirm that the approver is an authorized supervisor distinct from the preparer, that the approval timestamp precedes the posting timestamp, and that the entry is supported by adequate documentation.
- **Methodology:** Inspection and Re-performance — inspect the workflow approval record for each sampled entry within the IT system; inspect supporting documentation (e.g., calculation schedules, contracts, accrual workings); re-perform the authorization check by cross-referencing the approver's name against the approved delegation of authority list; compare approval timestamp against posting timestamp.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Extract all high-risk journal entries for the period
SELECT
    je.entry_id,
    je.entry_date,
    je.posted_by_user_id,
    je.posted_timestamp,
    je.entry_type,
    je.amount,
    je.account_code,
    je.description,
    wa.approved_by_user_id,
    wa.approval_timestamp,
    wa.approval_status
FROM gl_journal_entries je
LEFT JOIN workflow_approvals wa
    ON je.entry_id = wa.entry_id
    AND wa.approval_type = 'HIGH_RISK_JE'
WHERE je.entry_date BETWEEN '2025-01-01' AND '2025-12-31'
    AND je.entry_flag = 'HIGH_RISK'

-- Step 2: Flag exceptions
SELECT
    entry_id,
    entry_date,
    posted_by_user_id,
    posted_timestamp,
    approved_by_user_id,
    approval_timestamp,
    approval_status,
    CASE
        WHEN approval_status IS NULL OR approval_status <> 'APPROVED'
            THEN 'EXCEPTION: No valid approval found'
        WHEN approved_by_user_id = posted_by_user_id
            THEN 'EXCEPTION: Self-approval detected (SOD violation)'
        WHEN approval_timestamp > posted_timestamp
            THEN 'EXCEPTION: Approval timestamp after posting timestamp'
        ELSE 'PASS'
    END AS exception_flag
FROM (
    -- Subquery from Step 1
) base
WHERE exception_flag <> 'PASS'

-- Step 3: Summarise exceptions by month
SELECT
    DATE_TRUNC('month', entry_date) AS period_month,
    COUNT(*) AS total_entries,
    SUM(CASE WHEN exception_flag <> 'PASS' THEN 1 ELSE 0 END) AS exception_count,
    ROUND(100.0 * SUM(CASE WHEN exception_flag <> 'PASS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS exception_rate_pct
FROM (
    -- Subquery from Step 1 with exception_flag
) flagged
GROUP BY 1
ORDER BY 1`
- **Evidence:** 1. GL journal entry extract (entry_id, date, preparer, posting timestamp, amount, account); 2. Workflow approval records (approver name, approval status, approval timestamp, entry reference); 3. Delegation of authority / approved supervisor list; 4. Supporting documentation for sampled entries (accrual schedules, revenue workings, contracts, etc.).
- **Pass criteria:** The test is passed if, for all sampled entries: (a) a documented supervisor approval exists in the workflow system prior to posting (approval_status = 'APPROVED' and approval_timestamp < posted_timestamp); (b) the approver is different from the preparer (no self-approval); (c) the approver appears on the current delegation of authority list; and (d) adequate supporting documentation is attached to the entry. Zero exceptions is the target; any exception requires evaluation of whether it is isolated or indicative of a systemic control failure.
- **Hours:** 10 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All user accounts with the ability to post high-risk journal entries in the ERP/workflow system as at the testing date and retrospectively as at each month-end close during January 1, 2025 to December 31, 2025. Source system: IT access provisioning system / RBAC configuration logs.
- **Sampling:** Full population — size: None — Access rights testing is performed over the full population of user accounts rather than a sample, as the risk of unauthorized access is binary and any single unauthorized account represents a control failure. Full population testing is feasible given that the number of users with elevated journal entry posting rights is expected to be limited and extractable via CAAT.
- **Step:** Assess whether the IT system enforces appropriate segregation of duties by confirming that no user holds both the 'journal entry preparer' and 'journal entry approver' roles simultaneously, and that access to post high-risk journal entries without approval is not technically possible. Cross-reference the active user access list against the approved HR employee listing and delegation of authority to identify any terminated employees, unauthorized users, or inappropriate role combinations.
- **Methodology:** Inspection and Re-performance — extract user access roles from the RBAC system; inspect system access configuration to confirm that the workflow enforces mandatory approval routing with no posting bypass; cross-reference user list against HR active employee records and the delegation of authority.
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

# Load data sources
user_roles = pd.read_csv('user_roles.csv')          # Columns: user_id, user_name, role, effective_date, revocation_date
hr_employees = pd.read_csv('hr_active_employees.csv') # Columns: employee_id, name, status, termination_date
delegation = pd.read_csv('delegation_of_authority.csv') # Columns: user_id, authorized_approver_flag

# Filter to period
user_roles['effective_date'] = pd.to_datetime(user_roles['effective_date'])
user_roles['revocation_date'] = pd.to_datetime(user_roles['revocation_date'])
period_users = user_roles[
    (user_roles['effective_date'] <= '2025-12-31') &
    ((user_roles['revocation_date'].isna()) | (user_roles['revocation_date'] >= '2025-01-01'))
]

# Identify SOD violations: users with both PREPARER and APPROVER roles
preparers = period_users[period_users['role'] == 'JE_PREPARER'][['user_id']]
approvers = period_users[period_users['role'] == 'JE_APPROVER'][['user_id']]
sod_violations = preparers.merge(approvers, on='user_id', how='inner')
sod_violations['exception_type'] = 'SOD_VIOLATION: User holds both PREPARER and APPROVER roles'

# Identify terminated employees with active access
active_users = period_users[period_users['revocation_date'].isna()][['user_id']]
terminated = hr_employees[hr_employees['status'] == 'TERMINATED'][['employee_id']].rename(columns={'employee_id': 'user_id'})
termed_with_access = active_users.merge(terminated, on='user_id', how='inner')
termed_with_access['exception_type'] = 'TERMINATED_USER_WITH_ACTIVE_ACCESS'

# Identify approvers not on delegation of authority
authorized_approvers = delegation[delegation['authorized_approver_flag'] == True][['user_id']]
unauthorized_approvers = approvers.merge(authorized_approvers, on='user_id', how='left', indicator=True)
unauthorized_approvers = unauthorized_approvers[unauthorized_approvers['_merge'] == 'left_only'].drop('_merge', axis=1)
unauthorized_approvers['exception_type'] = 'APPROVER_NOT_ON_DELEGATION_OF_AUTHORITY'

# Consolidate exceptions
exceptions = pd.concat([sod_violations, termed_with_access, unauthorized_approvers], ignore_index=True)
print(f'Total exceptions identified: {len(exceptions)}')
print(exceptions)`
- **Evidence:** 1. ERP/workflow system RBAC user access export (user ID, role assignments, effective and revocation dates); 2. HR active employee listing as at each month-end and at year-end 2025; 3. Delegation of authority listing of authorized approvers; 4. IT system configuration documentation confirming no posting bypass capability exists.
- **Pass criteria:** The test is passed if: (a) no user holds both the JE preparer and JE approver roles simultaneously at any point during the audit period; (b) no terminated employees retain active access to post or approve journal entries; (c) all users with the approver role appear on the current delegation of authority; and (d) IT system configuration confirms that the workflow approval step cannot be bypassed. Any exception requires escalation for immediate remediation assessment.
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** All 12 monthly period-close cycles within the audit scope period January 2025 to December 2025. For each month-end close, the relevant population is the set of high-risk journal entries processed as part of the close activity, as recorded in the workflow system and general ledger. Source system: ERP general ledger and workflow approval logs.
- **Sampling:** Full population — size: 12 — Given the monthly control frequency and the High significance of the risk, all 12 month-end close cycles are tested to confirm that the control operated consistently throughout the entire audit period. This provides the highest level of assurance and ensures no individual close period is excluded from testing.
- **Step:** For each of the 12 monthly close cycles, confirm that the supervisor approval workflow was executed completely and in a timely manner. Specifically: (1) verify that all high-risk journal entries in the close package were routed through the approval workflow; (2) confirm that no entries were posted outside the workflow (i.e., direct postings bypassing the approval queue); (3) assess whether approvals were completed within the defined close timeline (e.g., within the standard close calendar deadline); and (4) confirm that any entries initially rejected were corrected and re-approved before posting.
- **Methodology:** Analytical Procedure and Inspection — compare the total count of high-risk journal entries posted each month against the count of entries with a corresponding approved workflow record to identify any gaps (postings without approvals); inspect the close calendar against approval timestamps to assess timeliness; inspect any rejected/resubmitted entries for proper re-approval.
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

# Load data sources
je_postings = pd.read_csv('gl_journal_entries.csv')    # entry_id, entry_date, entry_flag, posted_timestamp
approvals = pd.read_csv('workflow_approvals.csv')       # entry_id, approval_status, approval_timestamp
close_calendar = pd.read_csv('close_calendar_2025.csv') # period_month, close_deadline

# Filter to high-risk entries in scope period
je_postings['entry_date'] = pd.to_datetime(je_postings['entry_date'])
je_postings['posted_timestamp'] = pd.to_datetime(je_postings['posted_timestamp'])
je_postings['period_month'] = je_postings['entry_date'].dt.to_period('M')
high_risk = nje_postings[nje_postings['entry_flag'] == 'HIGH_RISK']

# Merge postings with approvals
merged = high_risk.merge(approvals, on='entry_id', how='left')

# Flag 1: Entries posted without any approval record
no_approval = merged[merged['approval_status'].isna()].copy()
no_approval['exception_type'] = 'POSTED_WITHOUT_APPROVAL'

# Flag 2: Entries posted before approval
merged['approval_timestamp'] = pd.to_datetime(merged['approval_timestamp'])
late_approval = merged[
    (merged['approval_status'] == 'APPROVED') &
    (merged['approval_timestamp'] > merged['posted_timestamp'])
].copy()
late_approval['exception_type'] = 'POSTING_BEFORE_APPROVAL'

# Flag 3: Entries posted after close deadline
close_calendar['period_month'] = pd.PeriodIndex(close_calendar['period_month'], freq='M')
close_calendar['close_deadline'] = pd.to_datetime(close_calendar['close_deadline'])
merged2 = merged.merge(close_calendar, on='period_month', how='left')
late_close = merged2[merged2['posted_timestamp'] > merged2['close_deadline']].copy()
late_close['exception_type'] = 'POSTED_AFTER_CLOSE_DEADLINE'

# Monthly summary
monthly_summary = merged.groupby('period_month').agg(
    total_entries=('entry_id', 'count'),
    approved_entries=('approval_status', lambda x: (x == 'APPROVED').sum()),
    unapproved_entries=('approval_status', lambda x: x.isna().sum())
).reset_index()
monthly_summary['coverage_rate_pct'] = round(100 * monthly_summary['approved_entries'] / monthly_summary['total_entries'], 2)

print(monthly_summary)
exceptions = pd.concat([no_approval, late_approval, late_close], ignore_index=True)
print(f'Total exceptions: {len(exceptions)}')`
- **Evidence:** 1. Monthly close calendar for 2025 showing defined close deadlines per period; 2. GL journal entry extract showing all high-risk entries posted per month with timestamps; 3. Workflow approval log for all 12 periods showing approval status, approver, and timestamp per entry; 4. Any rejected/resubmitted entry records from the workflow system.
- **Pass criteria:** The test is passed if, for all 12 monthly close periods: (a) 100% of high-risk journal entries have a corresponding approved workflow record (no postings without approval); (b) all approval timestamps precede the posting timestamps; (c) all entries are posted within the defined close calendar deadline; and (d) any entries that were initially rejected were properly corrected, re-submitted, and re-approved before posting. An exception rate above 0% for criteria (a) and (b) constitutes a control failure and requires further investigation.
- **Hours:** 8 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period

---
## CTRL-0002 — Independent analytics of unusual financial close activity for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0001 — As a result of Lack of controls over journal entry posting, there is a risk that unauthorized or unsupported journal entries are recorded, leading to financial statements are materially misstated.  
**Significance:** High  
**Control objective:** To detect unauthorized or unsupported journal entries posted during the financial close process that could result in inaccurate or period-incorrect revenue recognition and material misstatement of the financial statements.  
**Frequency:** Monthly  
**Owner:** Controller

### Test of Design
- **Step:** Obtain and review the documented procedures, methodology, and criteria used by the Controller to perform the independent analytics of unusual financial close activity. Assess whether: (1) the analytics cover the full population of journal entries posted during each monthly close; (2) the criteria for flagging 'unusual' entries are clearly defined, documented, and sufficiently granular to detect unauthorized or unsupported entries; (3) outputs of the analytics are reviewed by an appropriately independent and qualified person; (4) identified exceptions are escalated, investigated, and resolved with documented evidence; (5) the IT system or tool generating the analytics data is validated and produces complete and accurate output given the 'Unreliable' IT dependency rating; and (6) the control design provides a reasonable basis for preventing material misstatement given the 'Moderate' design effectiveness rating. Inspect a representative example of the monthly analytics output, the exception log, and any supporting resolution documentation for at least one recent month (e.g., December 2024 or January 2025) to corroborate the described design.
- **Methodology:** Inquiry with the Controller and relevant finance team members; Inspection of documented control procedures, analytics methodology, exception criteria, system configuration documentation, IT general computer control (ITGC) evidence for the underlying data source, and a sample monthly analytics output with exception log
- **Evidence:** Written control procedure or policy document; Analytics methodology / criteria documentation; Screenshot or export of the analytics tool configuration or query logic; Sample monthly analytics output (e.g., dashboard, report, or exception log) for at least one completed month; Evidence of review sign-off by an independent reviewer; Evidence of exception resolution (e.g., email trails, investigation memos, journal entry supporting documentation); ITGC documentation or system reliability assessment for the data source underlying the analytics
- **Pass criteria:** The control is deemed adequately designed if: (a) formal documented procedures exist that clearly define unusual activity criteria; (b) the analytics cover the complete journal entry population each month; (c) an independent and qualified reviewer performs and signs off on the analytics; (d) a documented exception resolution process exists and is evidenced; (e) IT data completeness and accuracy controls are documented and, where unreliable, compensating manual validation steps are in place; and (f) no fundamental design gap is identified that would allow material unauthorized journal entries to go undetected.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly independent analytics executions performed by the Controller for the period January 2025 through December 2025, representing one analytics review per monthly financial close cycle. Source: Controller's financial close analytics records, exception logs, and sign-off documentation maintained in the financial close system or shared repository.
- **Sampling:** Full population — size: 12 — Given the High significance of the risk, the Moderate design effectiveness rating, the Unreliable IT dependency, and the Detective nature of the control with only 12 occurrences in the audit period, full population testing of all 12 monthly executions is required to obtain sufficient appropriate audit evidence in line with GIAS 13.5 and 13.6 standards.
- **Step:** For each of the 12 monthly close periods (January–December 2025), verify that the independent analytics of unusual financial close activity was performed by the Controller: (1) confirm the analytics was executed within an acceptable timeframe relative to the monthly close date; (2) confirm the analytics output was reviewed and signed off by the Controller or designated independent reviewer; (3) confirm the analytics covered the complete population of journal entries for that month; (4) verify that any flagged unusual entries were logged in an exception register; and (5) verify that each exception was investigated and resolved with documented support.
- **Methodology:** Inspection of monthly analytics outputs, sign-off records, and exception logs; Inquiry with the Controller to corroborate timing and completeness
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Extract all monthly analytics execution records for Jan-Dec 2025
SELECT
    execution_id,
    close_period,
    analytics_run_date,
    reviewer_name,
    reviewer_sign_off_date,
    total_je_population_count,
    exceptions_flagged_count,
    exceptions_resolved_count,
    exceptions_outstanding_count
FROM financial_close_analytics_log
WHERE close_period BETWEEN '2025-01-01' AND '2025-12-31'
ORDER BY close_period;

-- Step 2: Identify months where analytics was not performed (gaps)
SELECT period_month
FROM (
    SELECT DATE_TRUNC('month', generate_series) AS period_month
    FROM generate_series('2025-01-01'::date, '2025-12-01'::date, '1 month'::interval)
) all_months
LEFT JOIN financial_close_analytics_log fcal
    ON DATE_TRUNC('month', fcal.close_period) = period_month
WHERE fcal.execution_id IS NULL;

-- Step 3: Flag analytics executions missing reviewer sign-off
SELECT execution_id, close_period, analytics_run_date
FROM financial_close_analytics_log
WHERE close_period BETWEEN '2025-01-01' AND '2025-12-31'
  AND (reviewer_sign_off_date IS NULL OR reviewer_name IS NULL);

-- Step 4: Flag exceptions not resolved
SELECT execution_id, close_period, exceptions_flagged_count, exceptions_resolved_count,
       (exceptions_flagged_count - exceptions_resolved_count) AS unresolved_count
FROM financial_close_analytics_log
WHERE close_period BETWEEN '2025-01-01' AND '2025-12-31'
  AND exceptions_flagged_count > exceptions_resolved_count;

-- Step 5: Compare JE population count in analytics vs. source JE ledger to assess completeness
SELECT
    fcal.close_period,
    fcal.total_je_population_count AS analytics_je_count,
    je_source.source_je_count,
    (je_source.source_je_count - fcal.total_je_population_count) AS variance
FROM financial_close_analytics_log fcal
JOIN (
    SELECT DATE_TRUNC('month', posting_date) AS je_month, COUNT(*) AS source_je_count
    FROM journal_entry_ledger
    WHERE posting_date BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY je_month
) je_source ON je_source.je_month = DATE_TRUNC('month', fcal.close_period)
WHERE fcal.close_period BETWEEN '2025-01-01' AND '2025-12-31'
  AND je_source.source_je_count <> fcal.total_je_population_count;`
- **Evidence:** Monthly analytics output reports or dashboards for all 12 months; Reviewer sign-off records (electronic or manual) for each month; Exception logs for each month with resolution documentation (supporting journal entry documentation, investigation memos, approval evidence); Financial close calendar confirming close dates per month; Source journal entry ledger extract for population completeness validation
- **Pass criteria:** The test is passed if: (a) analytics was performed and documented for all 12 monthly close periods with no gaps; (b) each execution was reviewed and signed off by the Controller or designated independent reviewer in a timely manner (within an agreed post-close window); (c) the analytics population count reconciles to the source journal entry ledger count with no unexplained variance for each month; (d) all flagged exceptions have documented investigation and resolution; and (e) no unresolved exceptions remain outstanding at the time of testing.
- **Hours:** 10 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All journal entries flagged as unusual or exceptions by the Controller's analytics during January 2025 through December 2025. Source: Exception logs generated by the monthly analytics process across all 12 close periods.
- **Sampling:** Full population — size: None — Given the High risk significance, the Detective control nature, and the Unreliable IT dependency (which increases the risk that the analytics may not have captured all unusual entries), all flagged exceptions across all 12 months should be tested to confirm each was genuinely investigated and resolved with adequate supporting documentation. Sample size to be confirmed once the exception log is obtained; if the population exceeds 50 items, a stratified sample of at least 25 items weighted toward higher-value and revenue-impacting entries will be applied.
- **Step:** For each journal entry flagged as an exception by the monthly analytics: (1) inspect the supporting documentation provided to justify the entry (e.g., invoice, contract, management approval, board authorization); (2) verify the entry was approved by an authorized individual per the delegation of authority matrix; (3) confirm the journal entry was posted in the correct accounting period consistent with the revenue recognition policy; (4) assess whether the resolution documentation is adequate and the exception was appropriately closed; and (5) identify any flagged exceptions that were dismissed without adequate support or escalation.
- **Methodology:** Inspection of journal entry supporting documentation, approval records, and resolution memos; Re-performance of period assignment check against the revenue recognition policy; Inquiry with the Controller for any exceptions where documentation is ambiguous
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

# Load exception log and journal entry details
exception_log = pd.read_csv('exception_log_2025.csv')  # columns: exception_id, close_period, je_id, je_amount, je_description, flagged_reason, resolution_status, resolver_name, resolution_date, support_doc_ref
je_ledger = pd.read_csv('journal_entry_ledger_2025.csv')  # columns: je_id, posting_date, effective_period, amount, preparer, approver, approval_date, account_code, support_doc_attached
delegation_matrix = pd.read_csv('delegation_of_authority.csv')  # columns: approver_name, approval_limit

# Merge exception log with JE details
df = exception_log.merge(je_ledger, on='je_id', how='left')

# Flag 1: Exceptions with no resolution documentation
no_support = df[df['support_doc_ref'].isna() | (df['support_doc_ref'] == '')]
print(f'Exceptions with no support documentation: {len(no_support)}')

# Flag 2: Exceptions resolved by the same person who prepared the JE (lack of independence)
lack_independence = df[df['resolver_name'] == df['preparer']]
print(f'Exceptions resolved by the JE preparer (independence breach): {len(lack_independence)}')

# Flag 3: JEs posted in incorrect period (posting_date month != effective_period month)
df['posting_month'] = pd.to_datetime(df['posting_date']).dt.to_period('M')
df['effective_month'] = pd.to_datetime(df['effective_period']).dt.to_period('M')
period_mismatch = df[df['posting_month'] != df['effective_month']]
print(f'JEs with period mismatch (potential cut-off issue): {len(period_mismatch)}')

# Flag 4: JE amounts exceeding approver delegation limit
df_auth = df.merge(delegation_matrix, left_on='approver', right_on='approver_name', how='left')
exceeds_limit = df_auth[df_auth['amount'].abs() > df_auth['approval_limit']]
print(f'JEs exceeding approver delegation limit: {len(exceeds_limit)}')

# Flag 5: Unresolved exceptions
unresolved = df[df['resolution_status'].str.lower() != 'resolved']
print(f'Unresolved exceptions: {len(unresolved)}')

# Export all flagged items for auditor review
all_flags = pd.concat([no_support, lack_independence, period_mismatch, exceeds_limit, unresolved]).drop_duplicates()
all_flags.to_csv('exception_testing_flags.csv', index=False)
print(f'Total flagged items for auditor follow-up: {len(all_flags)}')`
- **Evidence:** Complete exception log for January–December 2025 with all flagged journal entries; Supporting documentation for each flagged journal entry (invoices, contracts, board resolutions, management approvals); Delegation of authority matrix for the audit period; Revenue recognition policy documentation; Resolution memos or sign-off records for each closed exception
- **Pass criteria:** The test is passed if: (a) all flagged exceptions have adequate and independently reviewed supporting documentation; (b) no exception was resolved by the same individual who prepared the journal entry; (c) all journal entries are posted in the correct accounting period consistent with the revenue recognition policy (no unexplained cut-off exceptions); (d) all journal entry approvals fall within the approver's delegated authority; and (e) no exceptions remain unresolved without documented justification and senior management escalation.
- **Hours:** 8 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** The IT system, tool, or data pipeline underlying the Controller's monthly analytics (e.g., ERP journal entry module, analytics platform, or reporting database) for the period January–December 2025. Source: IT general computer controls documentation, system configuration records, and data completeness/accuracy validation evidence.
- **Sampling:** Full population — size: None — Given the 'Unreliable' IT dependency rating, a full assessment of the IT controls environment supporting the analytics data source is required rather than sampling. All relevant ITGC domains (access controls, change management, data completeness, and system availability) must be assessed to determine whether compensating controls are sufficient and the analytics output can be relied upon.
- **Step:** Assess the reliability of the IT system underlying the monthly analytics given the 'Unreliable' IT dependency rating: (1) obtain the IT risk assessment or prior audit findings related to the analytics data source; (2) review IT general computer controls (ITGCs) covering logical access, change management, and data integrity for the source system; (3) determine whether any system changes were made during Jan–Dec 2025 that could affect the completeness or accuracy of the analytics data; (4) assess whether the Controller performs any manual data validation steps (e.g., reconciliation to source ledger) to compensate for the unreliable IT dependency; (5) evaluate the impact of IT unreliability on the overall reliance that can be placed on the analytics control; and (6) document conclusions on whether the IT unreliability creates a residual risk that the analytics may fail to flag all unusual journal entries.
- **Methodology:** Inspection of ITGC audit reports, IT risk assessments, system change logs, access control listings, and data reconciliation documentation; Inquiry with IT management and the Controller regarding known system issues and compensating controls; Observation of the analytics tool configuration where feasible
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Identify system changes applied to the analytics data source during Jan-Dec 2025
SELECT
    change_id,
    change_date,
    change_description,
    change_type,
    approved_by,
    tested_by,
    implementation_date
FROM it_change_log
WHERE system_name = 'JE_Analytics_Platform'
  AND change_date BETWEEN '2025-01-01' AND '2025-12-31'
ORDER BY change_date;

-- Step 2: Review privileged access to the analytics data source
SELECT
    user_id,
    user_name,
    access_role,
    access_granted_date,
    access_revoked_date,
    business_justification
FROM system_access_log
WHERE system_name = 'JE_Analytics_Platform'
  AND (access_revoked_date IS NULL OR access_revoked_date > '2025-01-01')
  AND access_role IN ('Admin', 'Super User', 'Data Modify')
ORDER BY access_granted_date;

-- Step 3: Identify data reconciliation exceptions between analytics source data and ERP ledger
SELECT
    recon_period,
    analytics_record_count,
    erp_record_count,
    analytics_total_amount,
    erp_total_amount,
    (erp_record_count - analytics_record_count) AS count_variance,
    (erp_total_amount - analytics_total_amount) AS amount_variance
FROM data_reconciliation_log
WHERE recon_period BETWEEN '2025-01-01' AND '2025-12-31'
  AND (
      erp_record_count <> analytics_record_count
      OR erp_total_amount <> analytics_total_amount
  )
ORDER BY recon_period;`
- **Evidence:** Prior IT audit reports or IT risk assessment for the analytics data source system; ITGC assessment documentation covering logical access, change management, and data integrity for Jan–Dec 2025; System change log for the analytics platform for the audit period; Privileged access listing for the analytics platform; Data reconciliation logs or evidence of manual completeness checks performed by the Controller; Any incident or system availability logs relevant to close periods
- **Pass criteria:** The test is passed if: (a) ITGC deficiencies identified in prior assessments have been remediated or compensating controls are adequately documented and operating; (b) all system changes during the audit period were authorized, tested, and approved through a formal change management process; (c) privileged access to the analytics platform is restricted to authorized individuals with a valid business justification; (d) data reconciliations between the analytics source and the ERP ledger show no unexplained variances; and (e) the Controller's compensating manual validation steps are documented and sufficient to mitigate the risk of IT unreliability. If IT unreliability cannot be mitigated, this finding will be escalated as a sufficiency flag impacting overall reliance on CTRL-0002.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** All journal entries posted during the January–December 2025 financial close periods that were NOT flagged as exceptions by the Controller's analytics (i.e., the items the analytics deemed 'normal'). Source: Source journal entry ledger from the ERP system for the full audit period.
- **Sampling:** Stratified — size: 40 — Given the High risk significance and the Unreliable IT dependency (which raises the risk that the analytics may have missed unusual entries), a stratified sample of journal entries not flagged by the analytics is tested to independently assess whether the analytics is capturing all unusual items. Stratification criteria: (1) high-value entries above materiality threshold; (2) entries posted by non-standard users (e.g., system accounts, IT staff, or temporary users); (3) entries posted outside of normal business hours or on weekends/holidays; (4) entries with unusual account combinations (e.g., revenue debited, liability credited). Minimum 10 items per stratum where population permits, totalling approximately 40 items.
- **Step:** Independently assess a stratified sample of journal entries not flagged by the analytics to determine whether the analytics is operating effectively and capturing all unusual entries: (1) apply independent data analytics to the full JE population to identify entries meeting pre-defined unusual activity criteria (high value, non-standard poster, off-hours posting, unusual account combinations, round-number amounts, entries with no prior-period equivalent); (2) cross-reference independently identified unusual entries against the Controller's exception log to determine whether any were missed by the analytics; (3) for any entries identified as unusual by the auditor but not flagged by the analytics, inspect supporting documentation and determine whether the entry is authorized and supported; and (4) assess whether any missed unusual entries indicate a systematic gap in the analytics criteria or execution.
- **Methodology:** Analytical procedure using CAAT to independently identify unusual journal entries; Inspection of supporting documentation for items identified as unusual but not flagged; Inquiry with the Controller regarding any apparent gaps in the analytics criteria
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd
import numpy as np

# Load full JE population for Jan-Dec 2025
je = pd.read_csv('journal_entry_ledger_2025.csv')
je['posting_date'] = pd.to_datetime(je['posting_date'])
je['posting_hour'] = nje['posting_date'].dt.hour
je['posting_weekday'] = je['posting_date'].dt.dayofweek  # 0=Monday, 6=Sunday

# Load Controller's exception log (items already flagged)
exception_log = pd.read_csv('exception_log_2025.csv')
flagged_je_ids = set(exception_log['je_id'].tolist())

# Filter to non-flagged JEs only
je_not_flagged = je[~je['je_id'].isin(flagged_je_ids)].copy()

# Define materiality threshold (to be confirmed with engagement manager)
MATERIALITY_THRESHOLD = 100000  # placeholder

# Stratum 1: High-value entries above materiality
stratum_high_value = je_not_flagged[je_not_flagged['amount'].abs() >= MATERIALITY_THRESHOLD]

# Stratum 2: Entries posted by non-standard users
standard_users = pd.read_csv('authorized_je_preparers.csv')['user_id'].tolist()
stratum_nonstandard_user = je_not_flagged[~je_not_flagged['preparer_user_id'].isin(standard_users)]

# Stratum 3: Entries posted outside business hours (before 7am or after 7pm) or on weekends
stratum_off_hours = je_not_flagged[
    (je_not_flagged['posting_hour'] < 7) |
    (je_not_flagged['posting_hour'] > 19) |
    (je_not_flagged['posting_weekday'] >= 5)
]

# Stratum 4: Unusual account combinations (revenue account debited)
revenue_accounts = pd.read_csv('chart_of_accounts.csv').query("account_type == 'Revenue'")['account_code'].tolist()
stratum_unusual_account = je_not_flagged[
    (je_not_flagged['account_code'].isin(revenue_accounts)) &
    (je_not_flagged['amount'] < 0)  # debit to revenue = reversal or unusual
]

# Stratum 5: Round-number amounts (potential indicator of estimation or fabrication)
stratum_round_numbers = je_not_flagged[
    je_not_flagged['amount'].abs() % 10000 == 0
]

# Combine strata and remove duplicates, then sample
all_strata = pd.concat([
    stratum_high_value.assign(stratum='High Value'),
    stratum_nonstandard_user.assign(stratum='Non-Standard User'),
    stratum_off_hours.assign(stratum='Off Hours'),
    stratum_unusual_account.assign(stratum='Unusual Account Combo'),
    stratum_round_numbers.assign(stratum='Round Number')
]).drop_duplicates(subset='je_id')

# Sample up to 10 per stratum
sampled = all_strata.groupby('stratum').apply(lambda x: x.sample(min(len(x), 10), random_state=42)).reset_index(drop=True)

print(f'Total independently identified unusual JEs not flagged by analytics: {len(all_strata)}')
print(f'Stratified sample selected for detailed testing: {len(sampled)}')

sampled.to_csv('auditor_independent_unusual_je_sample.csv', index=False)`
- **Evidence:** Full journal entry ledger extract from ERP for January–December 2025 (including posting date/time, preparer user ID, approver, account code, amount, description, and effective period); List of authorized journal entry preparers for the audit period; Chart of accounts identifying revenue accounts; Controller's exception log for cross-reference; Supporting documentation for any items selected for detailed testing that were not flagged by the analytics
- **Pass criteria:** The test is passed if: (a) the auditor's independent CAAT analysis does not identify material unusual journal entries that were systematically missed by the Controller's analytics; (b) any individual items identified by the auditor but not flagged by the analytics have adequate supporting documentation and authorization; and (c) no pattern of missed unusual entries is identified that would indicate the analytics criteria or execution is fundamentally flawed. Any missed material or high-value unsupported entries will be raised as exceptions and factored into the overall conclusion on control effectiveness.
- **Hours:** 10 — **Assigned to:** Sara Li

**ToE 5**
- **Population:** Monthly analytics process walkthroughs and execution documentation for at least two monthly close periods during January–December 2025 (one to be selected from Q1/Q2 and one from Q3/Q4 to cover the full year). Source: Controller and finance close team.
- **Sampling:** Judgmental — size: 2 — Two walkthroughs are selected judgmentally to span the beginning and second half of the audit year, providing coverage across different close periods and reducing the risk of seasonality bias. Walkthroughs supplement inspection and CAAT-based testing by confirming the control operates as described in practice.
- **Step:** Conduct walkthroughs of the monthly analytics process for two selected close periods: (1) observe or have the Controller demonstrate the execution of the analytics, including data extraction, application of unusual activity criteria, review of outputs, and escalation of exceptions; (2) confirm the process observed matches the documented control procedure; (3) verify the data input to the analytics is sourced directly from the authoritative ERP ledger and not an intermediary or manually manipulated file; (4) assess whether the Controller exercises sufficient professional judgment in reviewing and actioning the analytics output; and (5) identify any manual override capabilities or bypasses in the analytics tool that could undermine the control.
- **Methodology:** Observation of the analytics execution process; Inquiry with the Controller and finance team; Inspection of the data input source and analytics tool configuration during the walkthrough
- **Evidence:** Walkthrough notes and sign-off documentation for each selected period; Screenshots or screen recordings of analytics execution (where permissible); Confirmation of data source used as input to the analytics; Documentation of any manual override or bypass capability identified; Auditor observation memos for each walkthrough
- **Pass criteria:** The test is passed if: (a) the process observed during the walkthrough is consistent with the documented control procedure with no material deviations; (b) data input to the analytics is sourced directly from the authoritative ERP without manual manipulation; (c) the Controller demonstrates active and informed review of the analytics output rather than a perfunctory sign-off; and (d) no undisclosed manual override or bypass capability is identified that could allow unusual entries to be suppressed from the analytics output.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0003 — Supervisor approval of high-risk journal and close activities for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0002 — As a result of Inadequate segregation of duties in the journal entry process, there is a risk that unauthorized journal entries are posted without detection, leading to revenue figures are overstated or understated in financial reports.  
**Significance:** High  
**Control objective:** To ensure that all high-risk journal entries and period-close activities affecting revenue recognition are reviewed and approved by a supervisor before posting, thereby preventing unauthorized or erroneous entries from overstating or understating revenue in the financial statements.  
**Frequency:** Monthly  
**Owner:** Financial Reporting Manager

### Test of Design
- **Step:** Obtain and review the documented workflow approval configuration for high-risk journal entries and close activities. Confirm that: (1) the system enforces a mandatory supervisor approval step before posting is permitted; (2) the definition of 'high-risk' journal entries is formally documented and covers revenue-impacting entries; (3) the approval cannot be self-approved by the journal entry preparer (i.e., segregation of duties is enforced at the system level); (4) the workflow generates a timestamped audit trail recording approver identity, date, and action; and (5) the Financial Reporting Manager is designated as control owner with a defined backup approver. Corroborate findings through inquiry with the Financial Reporting Manager and IT/system administrator, and inspect the system configuration screenshots or workflow design documentation.
- **Methodology:** Inquiry; Inspection of system configuration documentation and workflow design records; Observation of live system workflow demonstration
- **Evidence:** Workflow system configuration documentation; IT system design specification or control narrative; Screenshot of approval workflow rules; Role/permission matrix confirming segregation of duties; Written policy or procedure defining high-risk journal entry criteria; Interview notes with Financial Reporting Manager and IT Administrator
- **Pass criteria:** The workflow configuration mandates supervisor approval prior to posting for all in-scope high-risk journal entries; the preparer role is system-restricted from self-approving; a complete and tamper-evident audit trail is generated; the 'high-risk' criteria are formally defined and include revenue-impacting entries; and the control owner and backup are clearly assigned. Any gap in these criteria constitutes a design deficiency.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All high-risk journal entries and period-close activities with a revenue impact posted in the ERP/accounting system during the audit scope period January 1, 2025 to December 31, 2025. Source system: ERP general ledger and workflow approval log. Expected population size: 12 monthly close cycles; total journal entry volume to be confirmed from system extract.
- **Sampling:** Stratified random sampling — size: 25 — Population spans 12 monthly periods. Stratify by month to ensure coverage across all 12 close cycles (minimum 2 items per month where volume allows). Given High significance and IT-Dependent control type with 'Not Assessed' IT dependency reliability, a sample of 25 provides sufficient coverage per GIAS risk-based sampling guidance. Judgmental overlay applied to include any months with elevated journal entry volume or known system changes.
- **Step:** Extract the complete population of high-risk journal entries from the ERP system for Jan–Dec 2025. For each sampled entry, verify that: (1) a supervisor approval record exists in the workflow log prior to the journal posting timestamp; (2) the approver is a different individual from the preparer (segregation of duties); (3) the approver holds the authorized supervisor role as per the role/permission matrix; and (4) the approval occurred within the same accounting period as the entry.
- **Methodology:** Inspection of workflow approval logs; Re-performance of timestamp sequencing (approval date before or equal to posting date); Inspection of user role assignments
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Extract high-risk journal entries for audit period
SELECT je.journal_id, je.preparer_id, je.posting_date, je.period, je.amount, je.revenue_account_flag
FROM journal_entries je
WHERE je.high_risk_flag = 'Y'
  AND je.posting_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND je.revenue_account_flag = 'Y';

-- Step 2: Join to workflow approval log
SELECT je.journal_id, je.preparer_id, je.posting_date, je.period,
       wa.approver_id, wa.approval_timestamp, wa.approval_action
FROM journal_entries je
LEFT JOIN workflow_approvals wa ON je.journal_id = wa.journal_id
                                AND wa.approval_action = 'APPROVED'
WHERE je.high_risk_flag = 'Y'
  AND je.posting_date BETWEEN '2025-01-01' AND '2025-12-31';

-- Step 3: Flag exceptions - missing approval, self-approval, or approval after posting
SELECT je.journal_id, je.preparer_id, je.posting_date,
       wa.approver_id, wa.approval_timestamp,
       CASE
         WHEN wa.approver_id IS NULL THEN 'MISSING_APPROVAL'
         WHEN wa.approver_id = je.preparer_id THEN 'SELF_APPROVAL'
         WHEN wa.approval_timestamp > je.posting_date THEN 'APPROVAL_AFTER_POSTING'
         ELSE 'PASS'
       END AS exception_flag
FROM journal_entries je
LEFT JOIN workflow_approvals wa ON je.journal_id = wa.journal_id
                                AND wa.approval_action = 'APPROVED'
WHERE je.high_risk_flag = 'Y'
  AND je.posting_date BETWEEN '2025-01-01' AND '2025-12-31';

-- Step 4: Cross-reference approver_id to authorized role list
SELECT e.journal_id, e.approver_id, ur.role_name,
       CASE WHEN ur.role_name IN ('Supervisor','Financial Reporting Manager','Approved_Backup') THEN 'AUTHORIZED'
            ELSE 'UNAUTHORIZED_APPROVER'
       END AS authorization_status
FROM exception_results e
LEFT JOIN user_roles ur ON e.approver_id = ur.user_id
WHERE e.exception_flag = 'PASS';`
- **Evidence:** ERP system extract of high-risk journal entries (Jan–Dec 2025); Workflow approval audit log (journal_id, approver_id, approval_timestamp, action); User role and permission matrix confirming approver authorization; System-generated report or screenshot confirming extract completeness
- **Pass criteria:** For all 25 sampled journal entries: (1) a supervisor approval record exists prior to the posting date; (2) the approver ID differs from the preparer ID; (3) the approver holds an authorized supervisor role; and (4) no approval timestamp post-dates the posting timestamp. Zero exceptions constitutes a pass. Any exception is escalated for root-cause analysis and consideration of control failure.
- **Hours:** 8 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All 12 monthly close cycles within Jan–Dec 2025 during which high-risk journal entry approvals were required. Source: Workflow approval log and monthly close checklist records maintained by the Financial Reporting Manager.
- **Sampling:** Full population — size: 12 — The control operates monthly, yielding a manageable population of exactly 12 instances across the audit period. Full population testing is appropriate and efficient for a High significance control with 'Not Assessed' IT dependency reliability, ensuring complete coverage of all close cycles without reliance on sampling.
- **Step:** For each of the 12 monthly close periods, obtain the monthly close checklist or sign-off record and verify that: (1) the Financial Reporting Manager (or designated backup) completed and signed off the high-risk journal review step; (2) the sign-off date falls within the expected close timeline for that period; and (3) no manual overrides or bypass events are recorded in the workflow system for that period. Additionally, confirm that the IT-dependent workflow was operational (no system outages or bypass events) for each month by reviewing system availability or incident logs.
- **Methodology:** Inspection of monthly close checklists and sign-off records; Inquiry with Financial Reporting Manager; Inspection of IT system availability/incident log
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

# Load monthly close sign-off records
close_records = pd.read_csv('monthly_close_signoffs_2025.csv')
# Columns expected: period, signoff_date, signoff_by, role, override_flag, bypass_flag

# Define expected close periods
expected_periods = [f'2025-{str(m).zfill(2)}' for m in range(1, 13)]

# Check 1: All 12 periods have a sign-off record
missing_periods = [p for p in expected_periods if p not in close_records['period'].values]
print('Missing close sign-off periods:', missing_periods)

# Check 2: Sign-off by authorized role
authorized_roles = ['Financial Reporting Manager', 'Approved_Backup_Supervisor']
close_records['role_exception'] = ~close_records['role'].isin(authorized_roles)

# Check 3: Override or bypass events
close_records['override_exception'] = (close_records['override_flag'] == 'Y') | (close_records['bypass_flag'] == 'Y')

# Check 4: Load IT incident log and flag periods with workflow outage
it_incidents = pd.read_csv('it_incident_log_2025.csv')
# Columns: incident_date, system, severity, resolution_date
workflow_outages = it_incidents[it_incidents['system'] == 'JournalApprovalWorkflow']
workflow_outages['period'] = pd.to_datetime(workflow_outages['incident_date']).dt.to_period('M').astype(str)
affected_periods = workflow_outages['period'].unique()

# Compile exceptions
exceptions = close_records[
    close_records['role_exception'] |
    close_records['override_exception'] |
    close_records['period'].isin(affected_periods)
]
print('Exception summary:')
print(exceptions[['period', 'signoff_by', 'role', 'override_flag', 'bypass_flag', 'role_exception', 'override_exception']])`
- **Evidence:** Monthly close checklist or sign-off records (all 12 months, 2025); Workflow system log confirming approval activity per period; IT incident/availability log for workflow system (Jan–Dec 2025); Interview notes with Financial Reporting Manager confirming close process
- **Pass criteria:** All 12 monthly close periods have a documented and timely sign-off by the Financial Reporting Manager or an authorized backup in the correct role; no override or workflow bypass events are recorded; and no unmitigated IT outage affected the approval workflow during any period. Any missing sign-off, unauthorized approver, or unaddressed bypass constitutes an exception.
- **Hours:** 6 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** All users with the ability to post high-risk journal entries or approve journal entries in the ERP system as of the end of each quarter in 2025 (four snapshots: 31-Mar, 30-Jun, 30-Sep, 31-Dec). Source: ERP user access and role management system.
- **Sampling:** Full population — size: None — User access review covers a finite and typically small population of privileged users. Full population testing of all users with posting and approval rights is required to assess whether segregation of duties is enforced at the system level (IT-Dependent control). This directly addresses the 'Not Assessed' IT dependency reliability flag and the underlying SOD risk in RISK-0002.
- **Step:** Extract the full user access list for the journal entry and approval workflow module at each of the four quarterly snapshots. For each user, verify that: (1) no single user holds both the 'Journal Entry Preparer' and 'Journal Entry Approver' roles simultaneously; (2) all users with approval rights are in an authorized supervisor-level role per the HR system or role authorization matrix; (3) any changes to user roles during 2025 were supported by a formal access change request approved by the Financial Reporting Manager or IT governance owner; and (4) terminated employees do not retain active access.
- **Methodology:** Inspection of ERP role/permission extracts; Re-performance of SOD conflict check; Inspection of access change request log; Cross-referencing with HR termination records
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

# Load quarterly user access snapshots
# Columns: snapshot_date, user_id, user_name, role_name, status
access_snapshots = pd.read_csv('user_access_snapshots_2025.csv')

# Load authorized approver list from HR/role matrix
authorized_approvers = pd.read_csv('authorized_approver_matrix.csv')
# Columns: user_id, authorized_approver_flag

# Load HR termination records
hr_terminations = pd.read_csv('hr_terminations_2025.csv')
# Columns: user_id, termination_date

# Load access change request log
access_changes = pd.read_csv('access_change_requests_2025.csv')
# Columns: user_id, change_date, new_role, approved_by, approval_date

# Check 1: SOD conflict - user holds both preparer and approver role
preparer_users = access_snapshots[access_snapshots['role_name'] == 'Journal_Entry_Preparer'][['snapshot_date','user_id']]
approver_users = access_snapshots[access_snapshots['role_name'] == 'Journal_Entry_Approver'][['snapshot_date','user_id']]
sod_conflicts = preparer_users.merge(approver_users, on=['snapshot_date','user_id'], how='inner')
sod_conflicts['exception_type'] = 'SOD_CONFLICT'

# Check 2: Approver not in authorized list
approvers_full = access_snapshots[access_snapshots['role_name'] == 'Journal_Entry_Approver']
unauthorized_approvers = approvers_full.merge(authorized_approvers[authorized_approvers['authorized_approver_flag']=='Y'][['user_id']], on='user_id', how='left', indicator=True)
unauthorized_approvers = unauthorized_approvers[unauthorized_approvers['_merge']=='left_only']
unauthorized_approvers['exception_type'] = 'UNAUTHORIZED_APPROVER_ROLE'

# Check 3: Terminated users with active access
terminated_ids = hr_terminations['user_id'].tolist()
active_terminated = access_snapshots[
    (access_snapshots['user_id'].isin(terminated_ids)) &
    (access_snapshots['status'] == 'Active')
]
active_terminated = active_terminated.merge(hr_terminations, on='user_id')
active_terminated = active_terminated[
    pd.to_datetime(active_terminated['snapshot_date']) > pd.to_datetime(active_terminated['termination_date'])
]
active_terminated['exception_type'] = 'TERMINATED_USER_ACTIVE_ACCESS'

# Compile all exceptions
all_exceptions = pd.concat([sod_conflicts, unauthorized_approvers[['snapshot_date','user_id','role_name','exception_type']], active_terminated[['snapshot_date','user_id','role_name','exception_type']]])
print(all_exceptions)`
- **Evidence:** ERP user role/permission extract at four quarterly snapshots (31-Mar, 30-Jun, 30-Sep, 31-Dec 2025); Authorized role/approver matrix signed by Financial Reporting Manager; HR termination records for 2025; Access change request log with approvals; System-generated role assignment report
- **Pass criteria:** No user holds simultaneous preparer and approver roles in any quarterly snapshot; all approvers are listed in the authorized role matrix; no terminated employees retain active access post-termination date; and all role changes are supported by approved access change requests. Any SOD conflict, unauthorized approver, or orphaned access record constitutes an exception requiring immediate escalation given High significance.
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** A targeted selection of journal entries posted during Jan–Dec 2025 that were either: (a) posted outside normal business hours (evenings/weekends); (b) posted by users who also held approval rights at any point during 2025; or (c) flagged as manual top-side adjustments to revenue accounts. Source: ERP journal entry log with timestamp and user metadata.
- **Sampling:** Exception-based — size: None — This test is designed to detect unauthorized or anomalous postings that may have bypassed the approval control. An exception-based approach targets the highest-risk items in the population rather than random sampling, directly addressing the SOD weakness in RISK-0002 and the 'Not Assessed' IT dependency reliability. Full review of all flagged exceptions is required; sample size depends on exception volume from CAAT output.
- **Step:** Using CAAT tools, query the ERP journal entry log to identify all entries meeting the anomaly criteria above (off-hours posting, dual-role users, manual revenue adjustments). For each flagged entry: (1) verify whether a valid workflow approval exists prior to posting; (2) confirm the approver is not the same individual as the preparer; (3) obtain business justification documentation for off-hours or manual entries; and (4) assess whether the entry had a material impact on reported revenue. Escalate any items lacking approval or justification to the Financial Reporting Manager for explanation.
- **Methodology:** Analytical procedure (CAAT-driven anomaly detection); Inspection of workflow approval records for flagged items; Inquiry with Financial Reporting Manager for unexplained exceptions
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

# Load full journal entry log
je_log = pd.read_csv('journal_entry_log_2025.csv')
# Columns: journal_id, preparer_id, posting_timestamp, account_type, entry_type, amount, high_risk_flag

# Load workflow approval log
approval_log = pd.read_csv('workflow_approvals_2025.csv')
# Columns: journal_id, approver_id, approval_timestamp, approval_action

# Load user dual-role list (users who held both preparer and approver at any point)
dual_role_users = pd.read_csv('dual_role_users_identified.csv')  # output from TOE-3
# Columns: user_id

# Parse timestamps
je_log['posting_timestamp'] = pd.to_datetime(je_log['posting_timestamp'])
je_log['hour'] = je_log['posting_timestamp'].dt.hour
je_log['day_of_week'] = je_log['posting_timestamp'].dt.dayofweek  # 0=Monday, 6=Sunday

# Flag 1: Off-hours postings (before 07:00 or after 20:00, or weekends)
je_log['off_hours_flag'] = (
    (je_log['hour'] < 7) | (je_log['hour'] >= 20) | (je_log['day_of_week'] >= 5)
)

# Flag 2: Posted by dual-role user
je_log['dual_role_flag'] = je_log['preparer_id'].isin(dual_role_users['user_id'])

# Flag 3: Manual top-side revenue adjustment
je_log['manual_revenue_flag'] = (
    (je_log['entry_type'] == 'MANUAL') & (je_log['account_type'] == 'REVENUE')
)

# Combine flags
anom_entries = je_log[
    je_log['off_hours_flag'] | je_log['dual_role_flag'] | je_log['manual_revenue_flag']
].copy()

# Join to approval log
anom_with_approvals = anom_entries.merge(
    approval_log[approval_log['approval_action']=='APPROVED'],
    on='journal_id', how='left'
)

# Flag missing approval, self-approval
anom_with_approvals['missing_approval'] = anom_with_approvals['approver_id'].isna()
anom_with_approvals['self_approval'] = (
    anom_with_approvals['approver_id'] == anom_with_approvals['preparer_id']
)

# Summary of exceptions
exceptions = anom_with_approvals[
    anom_with_approvals['missing_approval'] | anom_with_approvals['self_approval']
]
print(f'Total anomalous entries reviewed: {len(anom_with_approvals)}')
print(f'Exceptions requiring follow-up: {len(exceptions)}')
print(exceptions[['journal_id','preparer_id','approver_id','posting_timestamp','amount','missing_approval','self_approval','off_hours_flag','dual_role_flag','manual_revenue_flag']])`
- **Evidence:** ERP journal entry log with full metadata (Jan–Dec 2025); Workflow approval log; Business justification documentation for manual/off-hours entries (e.g., email approvals, incident records); Financial Reporting Manager inquiry notes; Revenue account mapping table
- **Pass criteria:** All anomalous journal entries identified by the CAAT have a valid, timely supervisor approval by an authorized individual different from the preparer. Any entry lacking a prior approval, supported by a credible business justification and subsequent retroactive authorization, is assessed for materiality and escalated. Zero unapproved manual revenue entries or self-approved entries constitute a pass.
- **Hours:** 6 — **Assigned to:** Sara Li

**ToE 5**
- **Population:** A random selection of approved journal entries from the workflow approval log for Jan–Dec 2025, where the approval action is recorded as 'Approved' by the supervisor. Source: Workflow approval log and supporting documentation held by the Financial Reporting Manager.
- **Sampling:** Random — size: 15 — Complements the exception-based test (TOE-4) with a random walk-through of approved items to verify the quality of approval (i.e., that approvals reflect genuine supervisory review, not rubber-stamping). Sample of 15 is appropriate given this is a substantive walkthrough test layered on top of broader CAAT-based testing already performed.
- **Step:** For each of the 15 randomly selected approved journal entries, perform a detailed walkthrough to verify: (1) the supporting documentation attached to the journal entry (e.g., reconciliation, contract, accrual schedule) is adequate and consistent with the entry amount and revenue account; (2) the approval timestamp in the workflow system matches the approver's documented review (cross-reference to email or system notes if available); (3) the journal entry description and account coding are appropriate for the transaction; and (4) the entry is recorded in the correct accounting period per the revenue recognition policy. Discuss any entries lacking adequate support with the Financial Reporting Manager.
- **Methodology:** Inspection of journal entry support documentation; Re-performance of account coding and period check; Inquiry with Financial Reporting Manager
- **Evidence:** Approved journal entry workflow records (15 sampled items); Supporting documentation for each entry (reconciliations, contracts, accrual schedules, invoices); Revenue recognition policy; Accounting period calendar; Financial Reporting Manager inquiry notes
- **Pass criteria:** All 15 sampled approved journal entries are supported by adequate, contemporaneous documentation consistent with the entry amount and revenue recognition policy; entries are posted to the correct account and period; approval timestamps are consistent with documented review activity. Any entry lacking adequate support or coded to an incorrect period/account constitutes an exception.
- **Hours:** 5 — **Assigned to:** Priya Nair

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0004 — Independent analytics of unusual financial close activity for Ensure revenue is recognized accurately and in the correct period
**Risk:** RISK-0002 — As a result of Inadequate segregation of duties in the journal entry process, there is a risk that unauthorized journal entries are posted without detection, leading to revenue figures are overstated or understated in financial reports.  
**Significance:** High  
**Control objective:** To detect unauthorized or anomalous journal entries posted during the financial close process that could cause revenue to be overstated or understated in financial reports.  
**Frequency:** Monthly  
**Owner:** Controller

### Test of Design
- **Step:** Obtain and review the documented procedures, methodology, and criteria used by the Controller to perform independent analytics of unusual financial close activity. Assess whether: (1) the analytics cover the full population of journal entries posted during each monthly close; (2) thresholds and parameters for flagging unusual activity are clearly defined and appropriate to detect revenue misstatement; (3) the process requires documented evidence of review and sign-off; (4) escalation procedures exist for identified exceptions; (5) IT dependencies (e.g., automated data extracts, analytics tools) are reliable and produce complete and accurate data. Also evaluate whether the current design designation of 'Moderate' effectiveness is warranted given the 'Not Assessed' IT dependency reliability.
- **Methodology:** Inquiry with the Controller and relevant IT personnel; inspection of written control procedures, system configuration documentation, and prior-period analytics outputs; walkthrough of one completed monthly analytics cycle end-to-end.
- **Evidence:** Documented control procedures / Standard Operating Procedure; analytics tool configuration or query scripts; sample completed analytics report with sign-off evidence; IT dependency documentation (e.g., data extract specifications, system interface controls); escalation log or exception tracker.
- **Pass criteria:** The control design is deemed effective if: (1) written procedures exist and are current; (2) analytics parameters are defined and sufficient to identify unusual journal entry activity linked to revenue; (3) documented evidence of independent review and sign-off is required each month; (4) a formal escalation path exists for exceptions; (5) IT data feeds are documented and validated for completeness and accuracy. A design gap is noted if IT dependency reliability remains unassessed, as this undermines the control's detective capability.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly independent analytics reports produced by the Controller covering the financial close process for the period January 2025 through December 2025 (full audit scope period). Source: Controller's shared drive / document management system and general ledger system journal entry logs.
- **Sampling:** Full population — size: 12 — Given the monthly frequency, the total population is only 12 instances. Full population testing is practical and provides complete coverage, which is appropriate given the High significance of the risk and the Moderate design effectiveness rating.
- **Step:** For each of the 12 monthly close periods, verify that an independent analytics report was prepared by the Controller, that it covers journal entry activity for that period, and that it bears evidence of timely completion (within an acceptable window post-period-end) and documented sign-off.
- **Methodology:** Inspection of each monthly analytics report and associated sign-off documentation.
- **Evidence:** 12 monthly analytics reports with date stamps; Controller sign-off records (electronic approval, email confirmation, or wet signature); report metadata showing preparation date relative to close date.
- **Pass criteria:** All 12 monthly reports exist, cover the relevant period's journal entry activity, and bear documented Controller sign-off completed within an acceptable post-close window (e.g., within 5 business days of period-end close). Zero missing or unsigned reports constitutes a pass.
- **Hours:** 4 — **Assigned to:** Mehmet Yilmaz

**ToE 2**
- **Population:** All journal entries posted to revenue accounts (income statement accounts) across all 12 monthly close periods, January 2025 through December 2025. Source: General ledger / ERP system journal entry sub-ledger extract.
- **Sampling:** Exception-based with stratified judgmental sample — size: None — A CAAT-driven full population scan is first performed to identify all journal entries meeting exception criteria (e.g., round-dollar amounts, unusual posting times, entries by users without standard close roles, late postings, manual overrides). From flagged exceptions, a judgmental stratified sample is selected prioritising high-value entries and entries posted outside normal business hours. Sample size to be determined after exception population is quantified; minimum 25 items or all exceptions if fewer than 25.
- **Step:** Extract the complete journal entry population for revenue accounts for Jan–Dec 2025. Apply CAAT-based analytics to identify entries exhibiting characteristics of unauthorized or anomalous activity (e.g., posted by segregated-duty-conflict users, posted outside close window, round numbers, reversals near period-end, entries lacking supporting reference). Cross-reference flagged items against the Controller's analytics reports to assess whether the control identified and addressed the same exceptions. For a stratified judgmental sample of flagged items not appearing in the Controller's reports, inspect supporting documentation to assess validity.
- **Methodology:** Re-performance (CAAT analytics replicating the control) and inspection of supporting documentation for sampled exceptions.
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Step 1: Load journal entry data
import pandas as pd

je = pd.read_csv('journal_entries_2025.csv', parse_dates=['posting_date', 'entry_date'])

# Step 2: Filter to revenue accounts
revenue_je = je[je['account_type'] == 'Revenue']

# Step 3: Flag exception criteria
revenue_je['flag_round_dollar'] = (revenue_je['amount'] % 1000 == 0)
revenue_je['flag_off_hours'] = ~revenue_je['posting_date'].dt.hour.between(7, 19)
revenue_je['flag_weekend'] = revenue_je['posting_date'].dt.dayofweek >= 5
revenue_je['flag_no_reference'] = revenue_je['supporting_reference'].isna() | (revenue_je['supporting_reference'].str.strip() == '')
revenue_je['flag_late_post'] = revenue_je['posting_date'] > revenue_je['period_close_date']
revenue_je['flag_manual_override'] = revenue_je['entry_type'].str.upper() == 'MANUAL OVERRIDE'
revenue_je['flag_sod_conflict'] = revenue_je['posted_by'].isin(sod_conflict_users_list)

# Step 4: Aggregate flags
flag_cols = [c for c in revenue_je.columns if c.startswith('flag_')]
revenue_je['total_flags'] = revenue_je[flag_cols].sum(axis=1)
exceptions = revenue_je[revenue_je['total_flags'] > 0]

# Step 5: Cross-reference with Controller analytics report
controller_reviewed = pd.read_csv('controller_analytics_reviewed_items_2025.csv')
exceptions['in_controller_report'] = exceptions['je_id'].isin(controller_reviewed['je_id'])
undetected = exceptions[~exceptions['in_controller_report']]

# Step 6: Export results
exceptions.to_csv('output_all_exceptions.csv', index=False)
undetected.to_csv('output_undetected_exceptions.csv', index=False)
print(f'Total revenue JEs: {len(revenue_je)}')
print(f'Flagged exceptions: {len(exceptions)}')
print(f'Exceptions not in Controller report: {len(undetected)}')`
- **Evidence:** Full journal entry extract from ERP/GL system (Jan–Dec 2025) including fields: je_id, posting_date, period, account_code, account_type, amount, currency, posted_by, entry_type, supporting_reference, period_close_date; Controller's analytics reports and reviewed/cleared exception logs; SOD conflict user list from IT/Access Control; CAAT output files.
- **Pass criteria:** The control is deemed effective if: (1) the CAAT exception population is small relative to total revenue journal entries and consistent with the Controller's documented analytics; (2) all or substantially all (≥90%) of CAAT-flagged exceptions of significance are evidenced as having been identified, reviewed, and resolved in the Controller's monthly analytics reports; (3) no material undetected exceptions are found in the sampled items. Failures are noted if material exceptions exist in the CAAT output that are absent from the Controller's reports without documented explanation.
- **Hours:** 12 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** All journal entries identified as exceptions in the Controller's 12 monthly analytics reports for the period January 2025 through December 2025. Source: Controller's analytics exception logs and the general ledger system.
- **Sampling:** Judgmental — size: None — A judgmental sample will be drawn from the Controller's documented exception population, prioritising items with the highest monetary impact on revenue accounts and any items involving users with identified SOD conflicts. Sample size will be set at a minimum of 25 items or the full exception population if fewer than 25, to be confirmed after obtaining the exception log.
- **Step:** For a judgmental sample of exceptions documented in the Controller's monthly analytics reports, inspect the underlying journal entries and associated investigation documentation to verify: (1) the exception was investigated by an individual independent of the journal entry preparer; (2) adequate supporting documentation was obtained to resolve the exception; (3) where the exception indicated a potential error, an appropriate correcting entry or escalation was made; (4) final disposition was reviewed and approved by the Controller or delegate.
- **Methodology:** Inspection of exception investigation files and re-performance of the resolution assessment for sampled items.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Retrieve sampled exception items and their resolution details
SELECT
    e.exception_id,
    e.je_id,
    e.period,
    e.flagged_reason,
    e.amount,
    e.account_code,
    e.investigated_by,
    e.investigation_date,
    e.resolution_status,
    e.resolution_notes,
    e.approved_by,
    e.approval_date,
    je.posted_by,
    je.posting_date
FROM controller_exception_log e
JOIN journal_entries je ON e.je_id = je.je_id
WHERE e.period BETWEEN '2025-01' AND '2025-12'
  AND e.account_type = 'Revenue'
ORDER BY ABS(e.amount) DESC;`
- **Evidence:** Controller's exception logs for all 12 months; investigation notes and supporting documents for sampled items; approval records (email, system workflow, sign-off); correcting journal entries where applicable.
- **Pass criteria:** For all sampled exceptions: (1) investigation was performed by a party independent of the original journal entry preparer; (2) supporting documentation is complete and sufficient to support the resolution; (3) all exceptions indicating a revenue error were corrected or formally escalated; (4) Controller or delegate approval is evidenced. Failures are noted if any sampled exception lacks documented investigation, independent review, or appropriate resolution.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** IT infrastructure and system configuration supporting the analytics tool and data extract process used by the Controller to perform the monthly analytics, for the period January 2025 through December 2025. Source: IT department, system administrators, ERP configuration documentation.
- **Sampling:** Full population — size: None — IT dependency reliability is currently 'Not Assessed', which represents a control gap. A full assessment of the IT general controls and automated data feed reliability is required to conclude on whether the analytics output can be relied upon. This is not a sampling exercise but a completeness and accuracy assessment of the IT dependency.
- **Step:** Assess the reliability of the IT dependency underpinning the control by: (1) obtaining and reviewing the data extract specification or query used to feed the Controller's analytics (completeness and accuracy of data sourced from the GL/ERP); (2) verifying that access to modify the extract parameters or underlying query is restricted to authorised IT/system personnel; (3) testing the completeness of the data extract by reconciling total journal entry counts and amounts in the extract to the GL system report for at least three monthly periods (Jan, Jun, Dec 2025); (4) reviewing IT General Controls (ITGC) relevant to the analytics tool — specifically change management, access management, and data integrity controls; (5) documenting the IT dependency reliability assessment and updating the RCM accordingly.
- **Methodology:** Inspection of system configuration and access control settings; re-performance of data reconciliation; inquiry with IT system administrators; review of change management logs.
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Reconcile journal entry extract counts and amounts to GL system for three periods
-- Run against source ERP database and compare to extract file

-- From ERP source system:
SELECT
    period,
    COUNT(je_id) AS source_je_count,
    SUM(amount) AS source_total_amount
FROM gl_journal_entries
WHERE period IN ('2025-01', '2025-06', '2025-12')
  AND account_type = 'Revenue'
GROUP BY period;

-- From Controller analytics extract file (imported):
SELECT
    period,
    COUNT(je_id) AS extract_je_count,
    SUM(amount) AS extract_total_amount
FROM controller_analytics_extract
WHERE period IN ('2025-01', '2025-06', '2025-12')
  AND account_type = 'Revenue'
GROUP BY period;

-- Compare: any variance indicates completeness/accuracy issue in the IT dependency`
- **Evidence:** Data extract specification or SQL/script used to populate analytics; ERP/GL system access control matrix for the analytics tool and data feed; change management log for the analytics tool (Jan–Dec 2025); reconciliation output comparing extract to GL source for three periods; IT General Controls documentation.
- **Pass criteria:** IT dependency is deemed reliable if: (1) data extract reconciles to GL source with zero or immaterial variance for all three tested periods; (2) access to modify extract parameters is restricted to authorised personnel only, with no unauthorised changes evidenced in the change log; (3) relevant ITGC (change management, logical access, data integrity) are in place and operating effectively. Any unreconciled variance or evidence of unauthorised access to the extract constitutes a failure, and IT dependency reliability must be escalated as a control deficiency.
- **Hours:** 8 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0005 — Workflow approval and segregation-of-duties validation for access changes for Ensure system access is provisioned only to authorized personnel
**Risk:** RISK-0003 — As a result of Absence of a formal access review process, there is a risk that terminated or transferred employees retain active system access, leading to unauthorized transactions are processed leading to data integrity failures.  
**Significance:** Low  
**Control objective:** To prevent unauthorized system access by ensuring that all access provisioning, modification, and revocation changes are subject to real-time workflow approval and segregation-of-duties validation, thereby mitigating the risk that terminated or transferred employees retain active access.  
**Frequency:** Real-time  
**Owner:** Access Administration Lead

### Test of Design
- **Step:** Obtain and review documentation of the access change workflow, including system configuration screenshots, workflow routing rules, SoD validation logic, and any supporting IT design specifications. Interview the Access Administration Lead to confirm that the workflow enforces mandatory approval gates and SoD checks before any access change is activated. Verify that the workflow system is configured to prevent self-approval and that escalation paths exist for rejected requests.
- **Methodology:** Inquiry and Inspection
- **Evidence:** Workflow configuration documentation, system design specifications, SoD rule matrix, workflow routing screenshots, access management policy, interview notes with Access Administration Lead
- **Pass criteria:** Documentation confirms that: (1) all access change requests are routed through a mandatory multi-step approval workflow in real time; (2) SoD validation rules are embedded in the workflow engine and prevent conflicting role assignments; (3) no access change can be activated without a completed approval; (4) self-approval is technically prevented; and (5) the design is consistent with the stated control description and organizational policy.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All access change requests (provisioning, modification, and revocation) processed in the identity and access management (IAM) system during the audit scope period January 1, 2025 to December 31, 2025. Source system: IAM/workflow system access change log and HR termination/transfer feed.
- **Sampling:** Exception-based with stratified random sample — size: None — Given the real-time, IT-dependent nature of the control, a CAAT-driven exception query is first run over the full population to identify any access changes processed without a completed workflow approval or with SoD conflicts. All exceptions are examined. Additionally, a stratified random sample of 25 approved requests (stratified across provisioning, modification, and revocation event types) is selected to confirm the approval workflow was properly followed for routine transactions. Sample size is subject to revision after population size is confirmed.
- **Step:** Extract the full population of access change events from the IAM system for Jan–Dec 2025. Using CAAT tooling, identify: (a) any access changes where workflow approval status is not 'Approved' or is missing; (b) any access changes where the requester and approver are the same individual (self-approval); (c) any access changes flagged or overridden despite a detected SoD conflict. For the stratified random sample, inspect the individual workflow approval records to verify the correct approval hierarchy was followed and the SoD check result was documented.
- **Methodology:** Re-performance and Inspection
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Step 1: Load datasets
access_changes = load_csv('iam_access_change_log_2025.csv')  # columns: change_id, request_date, requester_id, approver_id, event_type, approval_status, sod_flag, sod_override_flag, activation_date

# Step 2: Filter to audit period
access_changes = access_changes[(access_changes['request_date'] >= '2025-01-01') & (access_changes['request_date'] <= '2025-12-31')]

# Step 3: Exception Test A – Missing or non-approved workflow status
exc_no_approval = access_changes[access_changes['approval_status'].isin([None, '', 'Pending', 'Rejected', 'Bypassed'])]

# Step 4: Exception Test B – Self-approval
exc_self_approval = access_changes[access_changes['requester_id'] == access_changes['approver_id']]

# Step 5: Exception Test C – SoD conflict override
exc_sod_override = access_changes[(access_changes['sod_flag'] == True) & (access_changes['sod_override_flag'] == True)]

# Step 6: Combine all exceptions
exceptions = pd.concat([exc_no_approval, exc_self_approval, exc_sod_override]).drop_duplicates()
print(f'Total exceptions identified: {len(exceptions)}')
exceptions.to_csv('access_change_exceptions_2025.csv', index=False)

# Step 7: Stratified random sample for routine testing
import random
strata = ['Provisioning', 'Modification', 'Revocation']
sample_records = []
for stratum in strata:
    subset = access_changes[(access_changes['event_type'] == stratum) & (~access_changes['change_id'].isin(exceptions['change_id']))]
    n = min(9, len(subset))  # approx 9 per stratum, total ~25 adjusted to population
    sample_records.extend(subset.sample(n=n, random_state=42).to_dict('records'))
sample_df = pd.DataFrame(sample_records)
print(f'Sample size selected: {len(sample_df)}')
sample_df.to_csv('access_change_sample_2025.csv', index=False)`
- **Evidence:** IAM system access change log export (Jan–Dec 2025), workflow approval records for sampled items, SoD conflict and override logs, exception output files generated by CAAT script
- **Pass criteria:** Zero access changes are activated without a completed workflow approval; zero instances of self-approval exist; zero SoD conflict overrides are identified without documented compensating authorization from a senior authority outside the workflow; for the stratified sample, 100% of sampled records show a completed approval chain consistent with the defined hierarchy and a documented SoD validation result.
- **Hours:** 8 — **Assigned to:** Sara Li

**ToE 2**
- **Population:** All employees terminated or transferred during January 1, 2025 to December 31, 2025, as recorded in the HR system, cross-referenced against active accounts in the IAM system. Source system: HR information system (HRIS) termination/transfer report and IAM active account extract.
- **Sampling:** Full population — size: None — Given that the risk specifically concerns terminated and transferred employees retaining active access, and that this population is typically finite and manageable in size, a full population approach is applied to maximize assurance. This is also consistent with the Low significance rating, which requires sufficient but proportionate evidence of control effectiveness.
- **Step:** Obtain the HR termination and transfer report for the full audit period. Extract the current active account listing from the IAM system. Join the two datasets on employee identifier to identify any terminated or transferred employees who retain active system access as of their effective termination/transfer date. For any matches identified, verify whether an access revocation workflow was initiated, approved, and completed within the required timeframe.
- **Methodology:** Re-performance and Analytical Procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Load HR termination/transfer data
-- Table: hr_terminations (employee_id, employee_name, event_type, effective_date)
-- Table: iam_active_accounts (employee_id, account_status, last_login_date, account_disabled_date)
-- Table: iam_access_change_log (change_id, employee_id, event_type, approval_status, activation_date, request_date)

-- Step 2: Identify terminated/transferred employees with still-active accounts on or after effective date
SELECT
    h.employee_id,
    h.employee_name,
    h.event_type AS hr_event,
    h.effective_date,
    i.account_status,
    i.account_disabled_date,
    i.last_login_date
FROM hr_terminations h
LEFT JOIN iam_active_accounts i ON h.employee_id = i.employee_id
WHERE h.effective_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND (
      i.account_status = 'Active'
      OR (i.account_disabled_date IS NOT NULL AND i.account_disabled_date > h.effective_date)
  );

-- Step 3: For matched exceptions, check if a revocation workflow exists and was completed
SELECT
    h.employee_id,
    h.effective_date,
    c.change_id,
    c.event_type AS workflow_event,
    c.request_date,
    c.activation_date,
    c.approval_status,
    DATEDIFF(c.activation_date, h.effective_date) AS days_to_revocation
FROM hr_terminations h
LEFT JOIN iam_access_change_log c ON h.employee_id = c.employee_id
    AND c.event_type = 'Revocation'
    AND c.request_date >= h.effective_date
WHERE h.effective_date BETWEEN '2025-01-01' AND '2025-12-31'
ORDER BY h.employee_id;`
- **Evidence:** HRIS termination and transfer report (Jan–Dec 2025), IAM active account extract, access revocation workflow records, SQL query output files
- **Pass criteria:** No terminated or transferred employees retain active system access on or after their effective HR event date; where any residual access is identified, a completed revocation workflow record exists in the IAM system with an approval timestamp on or before the termination/transfer effective date, or within any documented grace period defined by policy.
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** A selection of access change workflow approval records for the period January 1, 2025 to December 31, 2025, focusing on the qualitative adequacy of approvals (i.e., whether approvals were performed by individuals with appropriate authority and the SoD rationale was documented). Source system: IAM workflow approval records and organizational authorization matrix.
- **Sampling:** Judgmental — size: 10 — A judgmental sample of 10 items is selected to assess the qualitative dimensions of workflow approvals not captured by automated exception testing — specifically, whether approvers hold the requisite authority and whether SoD documentation is substantive. Items are selected to cover different approvers, business units, and event types to provide breadth of coverage. Given the Low significance rating, a targeted sample is proportionate.
- **Step:** For each sampled workflow approval record, inspect: (1) the identity and role of the approver against the authorization matrix to confirm they held appropriate authority; (2) whether the SoD validation result is documented and, where conflicts were flagged, that a rationale for any exception was formally recorded and countersigned by an independent authority; (3) whether the approval timestamp is prior to the access activation timestamp, confirming no pre-activation of access; (4) completeness of the workflow record including all mandatory fields.
- **Methodology:** Inquiry and Inspection
- **Evidence:** Workflow approval records (system-generated), organizational authorization matrix, role directory confirming approver authority, SoD exception documentation where applicable
- **Pass criteria:** For all 10 sampled items: (1) the approver is confirmed as an authorized individual per the authorization matrix with no self-approval; (2) the approval timestamp precedes the access activation timestamp; (3) the SoD validation result is documented in the record; (4) any SoD conflict is accompanied by a documented rationale and countersignature from an independent senior authority; (5) all mandatory workflow fields are complete.
- **Hours:** 4 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** System configuration settings of the IAM workflow engine as at the date of fieldwork, covering SoD rule definitions, approval routing logic, and access activation controls. Source system: IAM system administrator console / configuration management database (CMDB).
- **Sampling:** Full population — size: None — IT general control configuration is assessed in its entirety as it represents a binary state — the configuration either enforces the control or it does not. No sampling is required; all relevant configuration parameters are inspected.
- **Step:** With the Access Administration Lead and an IT system administrator, inspect the live IAM system configuration to verify: (1) the SoD rule matrix loaded in the system matches the approved SoD policy document; (2) workflow routing rules require a minimum of one approver who is not the requester; (3) the system is configured to block access activation until the workflow reaches 'Approved' status; (4) any SoD override capability is restricted to a defined set of senior roles; (5) configuration has not been changed without a corresponding change management record.
- **Methodology:** Observation and Inspection
- **Evidence:** IAM system configuration screenshots, SoD rule matrix export, approved SoD policy document, CMDB change log for IAM system during Jan–Dec 2025, access administration role directory
- **Pass criteria:** The live system SoD rule matrix matches the approved policy document with no undocumented deviations; the workflow engine blocks activation in the absence of an 'Approved' status; approver must be a different individual from the requester as enforced by system logic; SoD override access is restricted to authorized senior roles only; all configuration changes during the audit period have corresponding approved change management records.
- **Hours:** 3 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period

---
## CTRL-0006 — Periodic recertification of active and privileged access for Ensure system access is provisioned only to authorized personnel
**Risk:** RISK-0003 — As a result of Absence of a formal access review process, there is a risk that terminated or transferred employees retain active system access, leading to unauthorized transactions are processed leading to data integrity failures.  
**Significance:** Low  
**Control objective:** To detect and remediate instances where terminated or transferred employees retain active or privileged system access by ensuring quarterly recertification reviews are completed, thereby preventing unauthorized access and data integrity failures.  
**Frequency:** Quarterly  
**Owner:** IT Security Manager

### Test of Design
- **Step:** Obtain and review the access recertification policy, procedure documentation, and any supporting IT governance frameworks to assess whether: (1) the recertification process is formally documented with defined scope, frequency, roles, and responsibilities; (2) the process explicitly covers terminated and transferred employees; (3) escalation and remediation steps for identified exceptions are defined; (4) the IT Security Manager is designated as accountable owner; and (5) quarterly cadence is mandated and enforced. Interview the IT Security Manager to confirm understanding and operationalization of the control design.
- **Methodology:** Inquiry and Inspection
- **Evidence:** Access recertification policy document; IT security governance procedure; role assignment matrix or RACI chart; interview notes with IT Security Manager
- **Pass criteria:** Formal documentation exists that mandates quarterly recertification of active and privileged access, explicitly addresses terminated and transferred employees, assigns ownership to the IT Security Manager, and defines a remediation workflow for identified exceptions. No critical design gaps are identified.
- **Hours:** 3 — **Assigned to:** Jan Bakker

### Tests of Effectiveness
**ToE 1**
- **Population:** All four quarterly access recertification cycles completed within the audit scope period Jan–Dec 2025 (Q1: Jan–Mar, Q2: Apr–Jun, Q3: Jul–Sep, Q4: Oct–Dec). Source: IT Security Manager records, GRC system or ticketing system (e.g., ServiceNow), and email evidence of recertification sign-offs.
- **Sampling:** Full population — size: 4 — Because only four quarterly cycles occur within the audit period, full population testing is both practical and necessary to confirm the control operated throughout the entire year without gaps.
- **Step:** For each of the four quarterly recertification cycles, verify that: (1) a recertification was formally initiated and completed within the quarter; (2) documented sign-off or approval was obtained from the IT Security Manager or delegated reviewer; (3) the recertification covered both active and privileged accounts; and (4) the review was completed within the timeline mandated by policy.
- **Methodology:** Inspection
- **Evidence:** Recertification completion reports per quarter; sign-off emails or GRC workflow approvals; access review checklists; meeting minutes or task closure records from ticketing system
- **Pass criteria:** All four quarterly recertification cycles have documented evidence of initiation, completion, and IT Security Manager sign-off within the defined policy timeline. No quarter is missing or undocumented.
- **Hours:** 4 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All employee terminations and internal transfers processed by HR within the audit scope period Jan–Dec 2025. Source: HR Information System (HRIS) termination and transfer logs; Active Directory or IAM system user account records.
- **Sampling:** Exception-based — size: None — A CAAT-driven full population match between HR termination/transfer events and IAM account status will surface all exceptions automatically. Sample size is determined by the exception output rather than pre-set, given the risk of even one instance of retained access representing a control failure.
- **Step:** Extract the full list of employee terminations and transfers from the HRIS for Jan–Dec 2025. Extract the active user account list from the IAM or Active Directory system as at each quarterly recertification date. Cross-reference both datasets to identify any terminated or transferred employees whose accounts remained active beyond the next recertification cycle without documented business justification or approved exception.
- **Methodology:** Re-performance and Analytical Procedure
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Step 1: Load datasets
hr_events = load_csv('hris_terminations_transfers_2025.csv')  # columns: employee_id, name, event_type, event_date, department
iam_accounts = load_csv('iam_active_accounts_quarterly_snapshots.csv')  # columns: employee_id, account_status, snapshot_date, access_level

# Step 2: Normalize and parse dates
hr_events['event_date'] = pd.to_datetime(hr_events['event_date'])
iam_accounts['snapshot_date'] = pd.to_datetime(iam_accounts['snapshot_date'])

# Step 3: Define quarterly recertification cutoff dates
quarter_end_dates = ['2025-03-31', '2025-06-30', '2025-09-30', '2025-12-31']

# Step 4: For each HR event, find the next quarterly snapshot after the event date
def get_next_quarter_end(event_date, quarter_ends):
    for qe in sorted(quarter_ends):
        if pd.Timestamp(qe) > event_date:
            return pd.Timestamp(qe)
    return None

hr_events['next_quarter_end'] = hr_events['event_date'].apply(
    lambda d: get_next_quarter_end(d, quarter_end_dates)
)

# Step 5: Join HR events to IAM snapshots on employee_id and next_quarter_end snapshot
merged = hr_events.merge(
    iam_accounts,
    left_on=['employee_id', 'next_quarter_end'],
    right_on=['employee_id', 'snapshot_date'],
    how='left'
)

# Step 6: Flag exceptions where account_status is still 'Active' after termination/transfer
exceptions = merged[
    (merged['account_status'] == 'Active') &
    (merged['event_type'].isin(['Termination', 'Transfer']))
][['employee_id', 'name', 'event_type', 'event_date', 'next_quarter_end', 'account_status', 'access_level']]

# Step 7: Export exceptions for auditor review
exceptions.to_csv('access_recertification_exceptions_2025.csv', index=False)
print(f'Total exceptions identified: {len(exceptions)}')`
- **Evidence:** HRIS termination and transfer report (Jan–Dec 2025); IAM or Active Directory quarterly account snapshots; CAAT exception output file; any approved access retention justifications or exception forms on file with IT Security Manager
- **Pass criteria:** No terminated or transferred employee retains an active account in the IAM/Active Directory system after the subsequent quarterly recertification cycle without a documented, IT Security Manager-approved business justification. Zero unexplained exceptions.
- **Hours:** 8 — **Assigned to:** Sara Li

**ToE 3**
- **Population:** All access exceptions or anomalies identified during the four quarterly recertification reviews within Jan–Dec 2025 (i.e., accounts flagged for revocation or remediation during each recertification cycle). Source: Recertification exception logs, IT ticketing system remediation records.
- **Sampling:** Full population — size: None — Full population testing of flagged exceptions is required to confirm that every identified anomaly was remediated in a timely manner. The population size is expected to be manageable and completeness is critical given the detective nature of the control.
- **Step:** Obtain the exception or findings log from each of the four quarterly recertification cycles. For each flagged account, verify: (1) a remediation action (e.g., access revocation, role modification) was assigned and completed; (2) remediation was completed within the timeframe defined in policy; (3) evidence of closure exists in the ticketing or GRC system; and (4) no flagged account was left open without documented escalation or business justification.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Query ticketing system to identify open or overdue remediation items
SELECT
    t.ticket_id,
    t.employee_id,
    t.exception_type,
    t.date_raised,
    t.date_resolved,
    t.status,
    t.assigned_to,
    DATEDIFF(day, t.date_raised, COALESCE(t.date_resolved, GETDATE())) AS days_open,
    p.sla_days
FROM recertification_exceptions t
LEFT JOIN remediation_sla_policy p
    ON t.exception_type = p.exception_type
WHERE t.review_period BETWEEN '2025-01-01' AND '2025-12-31'
AND (
    t.status != 'Closed'
    OR DATEDIFF(day, t.date_raised, t.date_resolved) > p.sla_days
)
ORDER BY t.date_raised ASC;`
- **Evidence:** Quarterly recertification exception logs; IT service desk or GRC system ticket closure records; access revocation confirmation screenshots or system logs; SLA policy document for remediation timelines
- **Pass criteria:** All access exceptions identified during quarterly recertification cycles are documented in the ticketing or GRC system, assigned for remediation, and closed within the policy-defined SLA. No exception remains open beyond the SLA without documented escalation and approval.
- **Hours:** 5 — **Assigned to:** Lars Jensen

**ToE 4**
- **Population:** A selection of privileged accounts (e.g., system administrators, super users, service accounts with elevated rights) active in the IAM system as at the most recent quarterly recertification date within 2025. Source: IAM privileged account inventory or Privileged Access Management (PAM) tool.
- **Sampling:** Judgmental — size: 15 — Privileged accounts represent the highest risk subset of access due to their elevated permissions. A judgmental sample of 15 accounts is selected targeting accounts with the broadest access rights, longest tenure since last review, and any accounts linked to recently terminated or transferred personnel, consistent with risk-based audit sampling for a Low significance control.
- **Step:** For each sampled privileged account, verify: (1) the account was included in the most recent quarterly recertification review; (2) a current, active employee or approved service identity is mapped to the account; (3) the access level is consistent with the employee's current role and least-privilege principles; and (4) recertification sign-off is documented for the account.
- **Methodology:** Inspection and Inquiry
- **Evidence:** Privileged account inventory from IAM or PAM tool; quarterly recertification sign-off records; HR role/position data for sampled account holders; access entitlement matrix or role-based access control (RBAC) policy
- **Pass criteria:** All 15 sampled privileged accounts are confirmed to be included in the most recent quarterly recertification, mapped to a current active and authorized identity, and consistent with least-privilege role requirements. No undocumented or orphaned privileged accounts are identified.
- **Hours:** 4 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0007 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0004 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To prevent or detect instances where IT General Controls (access management, change management, computer operations) and Information Produced by the Entity (IPE) validation are insufficient, thereby ensuring that automated and IT-dependent controls remain reliable and the underlying business risk is adequately mitigated.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and inspect the documented ITGC and IPE validation review procedures for CTRL-0007. Confirm that the procedure (1) explicitly identifies all UC6-derived IT dependencies (access management, change management, computer operations, IPE); (2) defines review criteria and acceptance thresholds for each ITGC domain; (3) specifies escalation and remediation actions when exceptions are identified; (4) assigns ownership and monthly cadence; and (5) includes sign-off by the IT Control Owner. Interview the IT Control Owner to corroborate that the documented procedure reflects actual practice and that the reviewer has sufficient competency and system access to perform the review.
- **Methodology:** Inspection of policy and procedure documentation; Inquiry with IT Control Owner
- **Evidence:** ITGC and IPE review procedure document (current approved version); IT Control Owner role description or RACI; Evidence of most recent monthly review sign-off; Interview notes
- **Pass criteria:** The procedure document is approved, current, and covers all four ITGC domains (logical access, change management, computer operations, IPE) with defined acceptance criteria and escalation paths; the IT Control Owner can articulate the procedure consistently with documentation; a completed monthly review sign-off exists.
- **Hours:** 4 — **Assigned to:** Lars Jensen

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly ITGC and IPE validation review instances completed by the IT Control Owner during the audit scope period January 2025 through December 2025, as evidenced by review documentation stored in the GRC/document management system.
- **Sampling:** Full population — size: 12 — The population is limited to 12 discrete monthly occurrences (one per month). Full-population testing is practicable, eliminates sampling risk, and is warranted given the Medium significance rating and the Partially Reliable IT dependency classification, which elevates the risk that individual review instances may be missing or incomplete.
- **Step:** For each of the 12 monthly periods, obtain the completed ITGC and IPE validation review package and verify that: (1) a review was performed and documented within the required monthly cadence (no more than 35 calendar days between reviews); (2) the review covers all four ITGC domains; (3) the IT Control Owner's sign-off date is present and falls within the correct review month; (4) any exceptions identified during the review were recorded; and (5) identified exceptions were escalated and remediated in accordance with the documented procedure.
- **Methodology:** Inspection; Re-performance of completeness check
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Load review log exported from GRC/document management system
import pandas as pd

df = pd.read_csv('itgc_ipe_review_log_2025.csv', parse_dates=['review_date', 'signoff_date'])

# 1. Completeness: confirm 12 monthly reviews exist
monthly_reviews = df.groupby(df['review_date'].dt.to_period('M')).size()
missing_months = [m for m in pd.period_range('2025-01', '2025-12', freq='M') if m not in monthly_reviews.index]

# 2. Timeliness: flag reviews where gap between consecutive signoff dates > 35 days
df_sorted = df.sort_values('signoff_date')
df_sorted['days_since_last'] = df_sorted['signoff_date'].diff().dt.days
timeliness_exceptions = df_sorted[df_sorted['days_since_last'] > 35]

# 3. Coverage: confirm all four ITGC domains are marked as reviewed per instance
required_domains = {'logical_access', 'change_management', 'computer_operations', 'ipe_validation'}
for idx, row in df.iterrows():
    reviewed_domains = set(str(row['domains_reviewed']).split('|'))
    df.at[idx, 'missing_domains'] = str(required_domains - reviewed_domains)
coverage_exceptions = df[df['missing_domains'] != 'set()']

# 4. Sign-off present
signoff_missing = df[df['signoff_date'].isna() | df['it_control_owner_signoff'].isna()]

# 5. Exception tracking: reviews with exceptions flagged but no remediation recorded
exception_no_remediation = df[(df['exceptions_identified'] == True) & (df['remediation_evidence'].isna())]

# Compile output
results = {
    'missing_months': missing_months,
    'timeliness_exceptions': timeliness_exceptions[['review_period','days_since_last']].to_dict(),
    'coverage_exceptions': coverage_exceptions[['review_period','missing_domains']].to_dict(),
    'signoff_missing': signoff_missing[['review_period']].to_dict(),
    'exception_no_remediation': exception_no_remediation[['review_period','exceptions_identified']].to_dict()
}`
- **Evidence:** Exported ITGC and IPE review log from GRC/document management system (all 12 months, Jan–Dec 2025); Completed monthly review packages including sign-off pages; Exception and remediation tracking records
- **Pass criteria:** All 12 monthly review instances are present and documented; no review gap exceeds 35 calendar days; all four ITGC domains are covered in each instance; IT Control Owner sign-off is present for all 12 instances; all identified exceptions have documented remediation evidence. Zero unexplained deviations from any criterion constitutes a pass.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All user access provisioning and de-provisioning events recorded in the identity and access management (IAM) system for in-scope applications during January 2025 through December 2025, as flagged or reviewed within the monthly ITGC review.
- **Sampling:** Exception-based — size: None — Extract the full population of access events and apply automated filters to isolate exceptions (e.g., privileged access granted without approval, orphaned accounts, access not revoked within SLA after termination). All exceptions identified by the CAAT analysis will be subjected to detailed inspection. This approach focuses testing effort where risk is highest and is consistent with the Partially Reliable IT dependency classification.
- **Step:** Using the IAM system export, verify that the IT Control Owner's monthly review identifies and addresses logical access anomalies. Specifically: (1) confirm that privileged access grants are supported by approved access request tickets; (2) confirm that terminated employee accounts are disabled within the defined SLA; (3) confirm that any access exceptions flagged in the ITGC review were captured in the review documentation and remediated.
- **Methodology:** Inspection; Analytical procedure; Re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- 1. Privileged access grants without approved request ticket
SELECT a.user_id, a.role_granted, a.grant_date, a.granted_by
FROM iam_access_events a
LEFT JOIN access_request_tickets t
    ON a.user_id = t.user_id AND a.role_granted = t.requested_role
    AND t.approval_status = 'Approved'
WHERE a.event_type = 'GRANT'
  AND a.is_privileged = TRUE
  AND a.grant_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND t.ticket_id IS NULL;

-- 2. Terminated employees with active accounts beyond SLA (e.g., 1 business day)
SELECT h.employee_id, h.termination_date, i.account_disabled_date,
       DATEDIFF(i.account_disabled_date, h.termination_date) AS days_to_disable
FROM hr_termination_log h
JOIN iam_accounts i ON h.employee_id = i.employee_id
WHERE h.termination_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND (i.account_disabled_date IS NULL
       OR DATEDIFF(i.account_disabled_date, h.termination_date) > 1);

-- 3. Cross-reference: access exceptions exist in IAM but not captured in ITGC review log
SELECT e.user_id, e.event_type, e.event_date, r.review_period
FROM iam_access_exceptions e
LEFT JOIN itgc_review_exceptions_log r
    ON r.exception_ref = e.exception_id
    AND r.review_period = DATE_FORMAT(e.event_date, '%Y-%m')
WHERE e.event_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND r.exception_ref IS NULL;`
- **Evidence:** IAM system access event export (Jan–Dec 2025); HR termination log; Access request ticket register; ITGC monthly review exception log
- **Pass criteria:** No privileged access grants exist without an approved access request ticket; all terminated employee accounts are disabled within the defined SLA; all IAM-identified access exceptions are reflected in the corresponding monthly ITGC review documentation. Isolated exceptions with documented and remediated explanations may be tolerated if within acceptable thresholds agreed with the engagement manager.
- **Hours:** 10 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** All system change requests and change approvals recorded in the change management system for in-scope applications during January 2025 through December 2025.
- **Sampling:** Stratified — size: 25 — Stratify population into (a) emergency changes (higher inherent risk, 100% or higher sample rate), (b) standard changes, and (c) rejected/rolled-back changes. Select a judgmental sample of 25 items weighted toward emergency and failed changes, given the Partially Reliable IT dependency classification and the Medium significance of the risk. Sample size of 25 is consistent with a moderate reliance approach for a monthly control over a 12-month period.
- **Step:** For each sampled change record, verify that: (1) the change was approved by an authorised approver prior to implementation; (2) the change was tested in a non-production environment before deployment; (3) the change was reviewed and noted within the corresponding monthly ITGC review; (4) emergency changes were retrospectively approved within the required timeframe; (5) no changes were made directly to the production environment without following the defined change management process.
- **Methodology:** Inspection; Re-performance
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd

changes = pd.read_csv('change_management_log_2025.csv', parse_dates=['submission_date','approval_date','deployment_date'])

# 1. Changes deployed before approval date (or with no approval)
unapproved = changes[
    (changes['approval_date'].isna()) |
    (changes['deployment_date'] < changes['approval_date'])
]

# 2. Changes with no evidence of UAT/testing in non-production
no_test_evidence = changes[changes['uat_completed'].str.upper() != 'YES']

# 3. Emergency changes: flag those without retrospective approval within 2 business days
emergency = changes[changes['change_type'] == 'Emergency'].copy()
emergency['retro_approval_lag'] = (emergency['retro_approval_date'] - emergency['deployment_date']).dt.days
retro_exceptions = emergency[(emergency['retro_approval_date'].isna()) | (emergency['retro_approval_lag'] > 2)]

# 4. Direct production changes (bypass flag)
direct_prod = changes[changes['direct_production_flag'] == True]

# 5. Cross-reference sampled changes against monthly ITGC review coverage
itgc_log = pd.read_csv('itgc_review_log_2025.csv')
changes['review_month'] = changes['deployment_date'].dt.to_period('M').astype(str)
merged = changes.merge(itgc_log, left_on='review_month', right_on='review_period', how='left')
not_in_review = merged[merged['change_mgmt_reviewed'].str.upper() != 'YES']

results = {
    'unapproved_changes': unapproved[['change_id','change_type','deployment_date']].to_dict(),
    'no_test_evidence': no_test_evidence[['change_id','change_type']].to_dict(),
    'retro_approval_exceptions': retro_exceptions[['change_id','retro_approval_lag']].to_dict(),
    'direct_production_changes': direct_prod[['change_id','deployment_date']].to_dict(),
    'not_reviewed_in_itgc': not_in_review[['change_id','review_month']].to_dict()
}`
- **Evidence:** Change management system export (Jan–Dec 2025); Change approval records and UAT sign-offs; Emergency change retrospective approval documentation; ITGC monthly review logs referencing change management
- **Pass criteria:** All sampled changes have evidence of prior authorised approval; all have documented non-production testing; all emergency changes have retrospective approval within the required timeframe; no direct production changes exist without documented exception approval; all sampled changes are captured in the corresponding monthly ITGC review. No more than one tolerable exception (with documented remediation) per stratum.
- **Hours:** 10 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** All IPE reports, extracts, and system-generated outputs used as inputs to UC6-dependent controls during January 2025 through December 2025, as identified in the IPE inventory maintained by the IT Control Owner.
- **Sampling:** Judgmental — size: 10 — IPE items are selected judgmentally from the IPE inventory, prioritising reports used as inputs to higher-risk UC6 controls, reports produced by systems with known data quality issues, and any IPE items flagged in prior audit cycles. A sample of 10 items is appropriate given the monthly frequency and the Moderate design effectiveness assessment.
- **Step:** For each sampled IPE item: (1) obtain the IT Control Owner's IPE validation evidence from the corresponding monthly ITGC review; (2) re-perform the IPE validation by independently extracting the same report or data extract from the source system and comparing it to the version used by the control owner; (3) verify that the completeness and accuracy of the IPE were confirmed (record counts, totals, date ranges, and report parameters match); (4) confirm that the IT Control Owner documented the IPE validation outcome in the monthly review.
- **Methodology:** Re-performance; Inspection
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd
import hashlib

# Load IPE inventory and auditor-independently extracted versions
ipe_inventory = pd.read_csv('ipe_inventory_2025.csv')
auditor_extracts = pd.read_csv('auditor_ipe_extracts_2025.csv')

results = []
for _, ipe in ipe_inventory.iterrows():
    ipe_id = ipe['ipe_id']
    ctrl_version = pd.read_csv(ipe['ctrl_owner_file_path'])
    audit_version = auditor_extracts[auditor_extracts['ipe_id'] == ipe_id]

    # Compare record counts
    count_match = len(ctrl_version) == len(audit_version)

    # Compare key totals
    total_match = ctrl_version['amount'].sum() == audit_version['amount'].sum()

    # Compare report parameters (date range, filters)
    params_match = (
        ipe['ctrl_date_from'] == ipe['expected_date_from'] and
        ipe['ctrl_date_to'] == ipe['expected_date_to']
    )

    # Hash-based full comparison
    ctrl_hash = hashlib.md5(ctrl_version.to_csv(index=False).encode()).hexdigest()
    audit_hash = hashlib.md5(audit_version.to_csv(index=False).encode()).hexdigest()
    full_match = ctrl_hash == audit_hash

    results.append({
        'ipe_id': ipe_id,
        'count_match': count_match,
        'total_match': total_match,
        'params_match': params_match,
        'full_match': full_match,
        'exception': not (count_match and total_match and params_match)
    })

ipe_results = pd.DataFrame(results)
ipe_exceptions = ipe_results[ipe_results['exception'] == True]`
- **Evidence:** IPE inventory document; IT Control Owner's IPE validation evidence from monthly ITGC review packages; Auditor-independently extracted IPE outputs from source systems; Report parameter configurations
- **Pass criteria:** For all 10 sampled IPE items: record counts, key totals, date ranges, and report parameters in the control owner's version match the auditor's independently extracted version; IT Control Owner's validation evidence is present in the monthly ITGC review documentation for each sampled IPE item. Any discrepancy between the control owner's version and the auditor's extract that is unexplained constitutes an exception.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 5**
- **Population:** All computer operations incidents, job scheduling failures, batch processing errors, and system availability events recorded in the IT operations log for in-scope systems during January 2025 through December 2025.
- **Sampling:** Exception-based — size: None — Extract full population of operations incidents from the IT operations log and isolate all items classified as critical or high severity, recurring failures, and incidents not resolved within SLA. All such exceptions will be inspected in full. This approach is appropriate given the Partially Reliable IT dependency classification and the need to confirm that the monthly ITGC review captures operational failures that could affect control reliability.
- **Step:** Extract all computer operations incidents from the IT operations log for Jan–Dec 2025. For each critical or high-severity incident: (1) confirm the incident was logged and resolved within the defined SLA; (2) verify that the incident was reflected in the monthly ITGC review for the corresponding period; (3) confirm that the IT Control Owner assessed whether the incident impacted the reliability of any UC6-dependent control; (4) verify that remediation actions were documented and closed.
- **Methodology:** Analytical procedure; Inspection
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- 1. High/critical severity incidents not resolved within SLA
SELECT i.incident_id, i.system_name, i.severity, i.open_date,
       i.resolved_date, DATEDIFF(i.resolved_date, i.open_date) AS resolution_days,
       s.sla_hours
FROM it_operations_incidents i
JOIN sla_thresholds s ON i.severity = s.severity_level
WHERE i.open_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND i.severity IN ('Critical', 'High')
  AND (
    i.resolved_date IS NULL
    OR TIMESTAMPDIFF(HOUR, i.open_date, i.resolved_date) > s.sla_hours
  );

-- 2. Incidents not referenced in monthly ITGC review log
SELECT i.incident_id, i.open_date, DATE_FORMAT(i.open_date,'%Y-%m') AS incident_month
FROM it_operations_incidents i
LEFT JOIN itgc_review_operations_log r
    ON r.incident_ref = i.incident_id
WHERE i.open_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND i.severity IN ('Critical', 'High')
  AND r.incident_ref IS NULL;

-- 3. Recurring failures: incidents on same system occurring more than 2x in a month
SELECT system_name, DATE_FORMAT(open_date,'%Y-%m') AS month,
       COUNT(*) AS incident_count
FROM it_operations_incidents
WHERE open_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND severity IN ('Critical','High')
GROUP BY system_name, DATE_FORMAT(open_date,'%Y-%m')
HAVING COUNT(*) > 2;`
- **Evidence:** IT operations incident log export (Jan–Dec 2025); SLA threshold documentation; ITGC monthly review packages referencing computer operations; Incident remediation and closure records
- **Pass criteria:** All critical and high-severity incidents are resolved within the defined SLA or have documented exception approvals; all such incidents are referenced in the monthly ITGC review for the period in which they occurred; the IT Control Owner documented an impact assessment on UC6-dependent controls for each incident; all remediation actions are closed. Recurring failures (more than 2 on the same system in one month) must have root-cause analysis documented.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0008 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0005 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To ensure that IT General Controls (access, change management, operations) and Information Produced by the Entity (IPE) are sufficiently validated on a monthly basis so that reliance can be placed on automated or IT-dependent controls and the underlying business risk is adequately mitigated.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and review the documented ITGC and IPE validation review procedure for CTRL-0008. Evaluate whether the procedure (1) explicitly covers all four ITGC domains: logical access, change management, computer operations, and IPE completeness/accuracy validation; (2) defines the frequency as monthly; (3) assigns clear ownership to the IT Control Owner; (4) specifies the evidence to be retained; and (5) includes escalation or remediation steps when gaps are identified. Interview the IT Control Owner to confirm understanding and consistent application of the procedure. Assess whether the design is capable of preventing or detecting the UC6-derived IT dependency risk.
- **Methodology:** Inquiry and Inspection
- **Evidence:** Approved ITGC and IPE validation procedure document; IT Control Owner policy sign-off or acknowledgement record; process narrative or control description maintained in the GRC/control repository; meeting notes or interview documentation.
- **Pass criteria:** The procedure document is approved, current (reviewed within the last 12 months), and explicitly addresses all four ITGC domains and IPE validation. The IT Control Owner can articulate the control purpose and execution steps without material gaps. No design deficiencies that would render the control incapable of achieving its objective are identified.
- **Hours:** 4 — **Assigned to:** Lars Jensen

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly ITGC and IPE validation review packages completed by the IT Control Owner during the audit scope period January 2025 through December 2025, as recorded in the GRC system or equivalent control evidence repository.
- **Sampling:** Full population — size: 12 — Monthly frequency yields only 12 instances for the full year. Given the Medium significance rating, Partially Reliable IT dependency classification, and Moderate design effectiveness, full-population testing is appropriate to obtain sufficient coverage without relying on sampling risk. GIAS 13.5 supports full-population testing where the population is small and completeness is essential.
- **Step:** For each of the 12 monthly review packages, inspect the documented evidence to confirm the review was performed, completed on time (within the same calendar month), and signed off by the IT Control Owner. Verify that each package contains evidence of review for all four ITGC domains (logical access, change management, computer operations, and IPE validation) and that any exceptions identified were tracked to resolution.
- **Methodology:** Inspection
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Step 1: Load control evidence log exported from GRC system
import pandas as pd

df = pd.read_csv('ctrl_0008_evidence_log_2025.csv')
# Expected columns: review_month, review_date, reviewer_name, sign_off_date,
#                   domain_access_covered, domain_change_covered,
#                   domain_operations_covered, domain_ipe_covered,
#                   exceptions_noted, exceptions_resolved

# Step 2: Assert all 12 months are present
expected_months = pd.period_range(start='2025-01', periods=12, freq='M')
df['review_period'] = pd.to_datetime(df['review_date']).dt.to_period('M')
missing_months = set(expected_months) - set(df['review_period'])

# Step 3: Timeliness check — sign-off within the same calendar month
df['sign_off_period'] = pd.to_datetime(df['sign_off_date']).dt.to_period('M')
df['late_flag'] = df['sign_off_period'] > df['review_period']

# Step 4: Coverage completeness check
coverage_cols = ['domain_access_covered', 'domain_change_covered',
                 'domain_operations_covered', 'domain_ipe_covered']
df['coverage_complete'] = df[coverage_cols].all(axis=1)

# Step 5: Exception resolution check
df['unresolved_exceptions'] = (df['exceptions_noted'] == True) & (df['exceptions_resolved'] == False)

# Step 6: Summarise exceptions
exceptions_report = df[df['late_flag'] | ~df['coverage_complete'] | df['unresolved_exceptions']]
print(f'Missing months: {missing_months}')
print(exceptions_report[['review_month', 'late_flag', 'coverage_complete', 'unresolved_exceptions']])`
- **Evidence:** Monthly ITGC and IPE validation review packages (or equivalent GRC system exports) including cover sheets, domain checklists, sign-off records, and exception/remediation logs for January 2025 through December 2025.
- **Pass criteria:** All 12 monthly reviews are evidenced and present; each review is signed off by the IT Control Owner within the applicable calendar month; all four ITGC/IPE domains are documented as covered in every review; any exceptions identified are tracked and resolved within an acceptable timeframe with no outstanding unresolved items.
- **Hours:** 8 — **Assigned to:** Lars Jensen

**ToE 2**
- **Population:** All logical access review records (user access listings, access certification outputs, privileged access logs) reviewed as part of CTRL-0008 during January 2025 through December 2025 across all in-scope systems covered by the UC6 risk.
- **Sampling:** Stratified — size: 25 — Access records are stratified by system tier (privileged/standard) and month. A sample of 25 records (approximately 2 per month, overweighted toward privileged accounts) provides sufficient coverage given Medium significance. Stratification ensures representation of higher-risk access types without full-population testing of potentially large access logs.
- **Step:** For each sampled access record, verify that (1) the access review was performed against an authorised user listing; (2) terminated or transferred employees were removed or flagged within the required timeframe; (3) privileged access was specifically called out and approved; and (4) the review conclusion was documented and signed off by the IT Control Owner.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Pull access certification records for in-scope systems
SELECT
    ac.review_id,
    ac.system_name,
    ac.review_month,
    ac.user_id,
    ac.access_level,        -- 'privileged' or 'standard'
    ac.review_status,       -- 'approved' / 'revoked' / 'pending'
    ac.reviewer_name,
    ac.review_date,
    ac.sign_off_date,
    hr.termination_date
FROM access_certifications ac
LEFT JOIN hr_employee_master hr
    ON ac.user_id = hr.employee_id
WHERE ac.review_month BETWEEN '2025-01' AND '2025-12'
  AND ac.ctrl_id = 'CTRL-0008';

-- Step 2: Flag terminated users still showing active access at time of review
SELECT *
FROM access_certifications ac
JOIN hr_employee_master hr ON ac.user_id = hr.employee_id
WHERE hr.termination_date < ac.review_date
  AND ac.review_status = 'approved'
  AND ac.ctrl_id = 'CTRL-0008';

-- Step 3: Identify privileged accounts not separately documented
SELECT *
FROM access_certifications
WHERE access_level = 'privileged'
  AND privileged_flag_noted IS FALSE
  AND ctrl_id = 'CTRL-0008';

-- Step 4: Select stratified sample (2 privileged + 1 standard per month)
SELECT * FROM (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY review_month, access_level
        ORDER BY RANDOM()
    ) AS rn
    FROM access_certifications
    WHERE ctrl_id = 'CTRL-0008'
      AND review_month BETWEEN '2025-01' AND '2025-12'
) ranked
WHERE (access_level = 'privileged' AND rn <= 2)
   OR (access_level = 'standard' AND rn <= 1);`
- **Evidence:** Access certification reports or user access review listings per system per month; HR termination and transfer records; privileged access approval documentation; IT Control Owner sign-off records.
- **Pass criteria:** No active access is identified for terminated or transferred users beyond the permitted remediation window; all privileged accounts are specifically identified and approved; all sampled reviews are signed off by the IT Control Owner; fewer than 5% of sampled records contain a deficiency (threshold commensurate with Medium significance).
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** All IT change records (change requests, approvals, testing evidence, post-implementation reviews) processed through the change management process for in-scope systems and reviewed under CTRL-0008 during January 2025 through December 2025.
- **Sampling:** Stratified — size: 20 — Changes are stratified by change category (emergency, major, standard) to ensure higher-risk emergency and major changes receive proportionally greater coverage. A sample of 20 (10 emergency/major, 10 standard) is appropriate for Medium significance. Emergency changes represent the highest risk of inadequate review and are therefore oversampled.
- **Step:** For each sampled change record, confirm that (1) the change was formally authorised prior to implementation; (2) adequate testing evidence exists (unit, regression, or UAT as applicable); (3) emergency changes received retrospective approval within the required timeframe; (4) the change was reviewed by the IT Control Owner as part of the monthly CTRL-0008 review; and (5) no unauthorised changes were identified.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Step 1: Load change management export
import pandas as pd

changes = pd.read_csv('change_management_2025.csv')
# Expected columns: change_id, system_name, change_type, request_date,
#                   approval_date, implementation_date, testing_evidence_flag,
#                   retro_approval_date, ctrl_0008_review_flag, reviewer_name

# Step 2: Filter to audit period
changes['implementation_date'] = pd.to_datetime(changes['implementation_date'])
changes = changes[(changes['implementation_date'] >= '2025-01-01') &
                  (changes['implementation_date'] <= '2025-12-31')]

# Step 3: Flag unauthorised changes (no approval before implementation)
changes['approval_date'] = pd.to_datetime(changes['approval_date'])
changes['unauthorised_flag'] = changes['approval_date'] > changes['implementation_date']

# Step 4: Flag changes with missing testing evidence
changes['no_test_evidence'] = changes['testing_evidence_flag'] == False

# Step 5: Flag emergency changes missing retrospective approval within 5 days
changes['retro_approval_date'] = pd.to_datetime(changes['retro_approval_date'])
changes['retro_delay'] = (changes['retro_approval_date'] - changes['implementation_date']).dt.days
changes['retro_breach'] = (changes['change_type'] == 'emergency') & (changes['retro_delay'] > 5)

# Step 6: Flag changes not included in monthly CTRL-0008 review
changes['not_reviewed'] = changes['ctrl_0008_review_flag'] == False

# Step 7: Stratified sample
emergency_major = changes[changes['change_type'].isin(['emergency', 'major'])].sample(n=10, random_state=42)
standard = changes[changes['change_type'] == 'standard'].sample(n=10, random_state=42)
sample = pd.concat([emergency_major, standard])
print(sample[['change_id', 'change_type', 'unauthorised_flag', 'no_test_evidence',
              'retro_breach', 'not_reviewed']])`
- **Evidence:** Change management system export or change log; change request and approval records; testing evidence artefacts (test plans, test results, sign-offs); emergency change retrospective approval records; monthly CTRL-0008 review packages referencing change records reviewed.
- **Pass criteria:** All sampled changes are authorised prior to implementation (or retrospectively approved within the defined window for emergency changes); testing evidence is present for all sampled changes; all sampled changes are reflected in the relevant monthly CTRL-0008 review; no unauthorised changes are identified in the sample.
- **Hours:** 8 — **Assigned to:** Sara Li

**ToE 4**
- **Population:** All IPE items (reports, data extracts, system-generated listings) used as inputs to controls relying on CTRL-0008 during January 2025 through December 2025, as catalogued in the IPE validation log maintained by the IT Control Owner.
- **Sampling:** Judgmental — size: 10 — IPE validation items are selected judgmentally, prioritising reports used as inputs to higher-risk or automated controls and those with prior noted gaps. Given Partially Reliable IT dependency rating and Moderate design effectiveness, judgmental selection ensures the most material IPE items are tested. Ten items provide sufficient coverage for Medium significance without exhaustive testing.
- **Step:** For each sampled IPE item, verify that the IT Control Owner has documented (1) the source system and report parameters (name, run date, filters applied); (2) a completeness check confirming the record count or total reconciles to an independent source; (3) an accuracy check confirming key fields are correctly populated and no data truncation or formatting errors exist; and (4) sign-off confirming the IPE is fit for use in the dependent control.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** Python
- **CAAT pseudocode:** `# Step 1: Load IPE validation log
import pandas as pd

ipe_log = pd.read_csv('ipe_validation_log_2025.csv')
# Expected columns: ipe_id, report_name, source_system, run_date, run_by,
#                   record_count_reported, record_count_independent_source,
#                   accuracy_check_flag, completeness_check_flag,
#                   sign_off_by, sign_off_date, ctrl_dependent

# Step 2: Filter to audit period
ipe_log['run_date'] = pd.to_datetime(ipe_log['run_date'])
ipe_log = ipe_log[(ipe_log['run_date'] >= '2025-01-01') &
                  (ipe_log['run_date'] <= '2025-12-31')]

# Step 3: Flag completeness mismatches
ipe_log['completeness_variance'] = abs(
    ipe_log['record_count_reported'] - ipe_log['record_count_independent_source']
)
ipe_log['completeness_fail'] = ipe_log['completeness_variance'] > 0

# Step 4: Flag missing accuracy or completeness checks
ipe_log['missing_accuracy_check'] = ipe_log['accuracy_check_flag'] == False
ipe_log['missing_completeness_check'] = ipe_log['completeness_check_flag'] == False

# Step 5: Flag unsigned IPE items
ipe_log['unsigned'] = ipe_log['sign_off_by'].isna()

# Step 6: Output flagged items for judgmental sample selection
flagged = ipe_log[ipe_log['completeness_fail'] | ipe_log['missing_accuracy_check'] |
                  ipe_log['missing_completeness_check'] | ipe_log['unsigned']]
print(f'Total IPE items: {len(ipe_log)}')
print(f'Flagged items: {len(flagged)}')
print(flagged[['ipe_id', 'report_name', 'ctrl_dependent', 'completeness_fail',
               'missing_accuracy_check', 'unsigned']])`
- **Evidence:** IPE validation log; source system report parameter screenshots or configuration records; independent record count or reconciliation support (e.g., database query results, prior period comparisons); IT Control Owner sign-off on IPE fitness-for-use.
- **Pass criteria:** All sampled IPE items have documented completeness and accuracy checks with no unresolved variances; each item is signed off by the IT Control Owner; report parameters are documented and consistent with the intended use of the IPE in dependent controls; no IPE items are in use by dependent controls without completed validation.
- **Hours:** 6 — **Assigned to:** Sara Li

**ToE 5**
- **Population:** Computer operations logs, job scheduling records, incident/error logs, and batch processing reports for in-scope systems covered under CTRL-0008 for January 2025 through December 2025.
- **Sampling:** Exception-based — size: None — An exception-based approach is applied by first extracting all job failures, unscheduled reruns, and operator interventions flagged in the operations log, then selecting all exceptions for review. This is appropriate because the risk is that operations failures are not detected; testing only clean runs would not provide evidence of control effectiveness. Sample size is determined by the volume of exceptions identified through CAAT extraction.
- **Step:** Extract all job scheduling and batch processing records for in-scope systems. Identify exceptions (job failures, abends, unscheduled reruns, manual operator interventions). For each exception, verify that (1) the exception was captured in the operations monitoring tool; (2) the IT Control Owner reviewed and documented the exception as part of the monthly CTRL-0008 review; (3) root cause analysis was performed; and (4) remediation or rerun was authorised and evidenced. Confirm that no exceptions were silently ignored or resolved without documentation.
- **Methodology:** Inspection and Analytical Procedure
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Extract all scheduled job runs for in-scope systems
SELECT
    j.job_id,
    j.job_name,
    j.system_name,
    j.scheduled_run_date,
    j.actual_run_date,
    j.run_status,           -- 'success' / 'failure' / 'abend' / 'manual_rerun'
    j.operator_intervention_flag,
    j.incident_ticket_ref,
    j.ctrl_0008_reviewed_flag,
    j.reviewed_by,
    j.review_date
FROM job_scheduler_log j
WHERE j.scheduled_run_date BETWEEN '2025-01-01' AND '2025-12-31'
  AND j.system_name IN (SELECT system_name FROM ctrl_scope WHERE ctrl_id = 'CTRL-0008');

-- Step 2: Isolate exceptions
SELECT *
FROM job_scheduler_log
WHERE run_status IN ('failure', 'abend', 'manual_rerun')
  AND scheduled_run_date BETWEEN '2025-01-01' AND '2025-12-31';

-- Step 3: Identify exceptions not reviewed under CTRL-0008
SELECT *
FROM job_scheduler_log
WHERE run_status IN ('failure', 'abend', 'manual_rerun')
  AND ctrl_0008_reviewed_flag = FALSE
  AND scheduled_run_date BETWEEN '2025-01-01' AND '2025-12-31';

-- Step 4: Identify operator interventions without incident tickets
SELECT *
FROM job_scheduler_log
WHERE operator_intervention_flag = TRUE
  AND incident_ticket_ref IS NULL
  AND scheduled_run_date BETWEEN '2025-01-01' AND '2025-12-31';`
- **Evidence:** Job scheduling and batch operations logs from the operations monitoring tool; incident management system tickets linked to job failures; monthly CTRL-0008 review packages evidencing operations exception review; root cause analysis and remediation records.
- **Pass criteria:** All identified exceptions are documented in the operations monitoring tool; each exception is evidenced as reviewed by the IT Control Owner within the applicable monthly CTRL-0008 review; all operator interventions are linked to authorised incident tickets; no exceptions are identified that were not subject to root cause analysis and remediation documentation. Zero tolerance for unreviewed failures impacting in-scope systems.
- **Hours:** 5 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## CTRL-0009 — ITGC and IPE validation review for UC6-derived risk
**Risk:** RISK-0006 — As a result of weak or incomplete IT dependency assurance, there is a risk that the control cannot be relied upon because system access, changes, operations, or IPE validation are insufficient, leading to audit reliance is reduced and the underlying business risk remains insufficiently mitigated.  
**Significance:** Medium  
**Control objective:** To ensure that IT General Controls (access management, change management, and IT operations) and Information Produced by the Entity (IPE) validations are sufficiently designed and operating effectively to support reliance on automated and IT-dependent controls, thereby preventing undetected system-driven errors or unauthorized changes from undermining the integrity of business process controls.  
**Frequency:** Monthly  
**Owner:** IT Control Owner

### Test of Design
- **Step:** Obtain and review the ITGC and IPE validation framework documentation maintained by the IT Control Owner. Assess whether: (1) the scope of ITGC domains covered (logical access, change management, computer operations) is complete relative to the in-scope systems supporting UC6-derived controls; (2) IPE validation procedures address completeness, accuracy, and authorization of system-generated reports; (3) the monthly review cadence is formalized in policy or procedure; (4) escalation and remediation paths for identified gaps are defined; and (5) roles and responsibilities for the review are clearly assigned. Compare the documented design against GIAS UC6 criteria and applicable ITGC frameworks (e.g., COBIT, PCAOB AS 2201 IT considerations).
- **Methodology:** Inquiry and Inspection
- **Evidence:** ITGC policy and procedure documentation; IPE validation checklists or templates; IT risk and control matrix for UC6-dependent controls; organizational responsibility assignment matrix (RACI); prior period monthly review artifacts
- **Pass criteria:** The documented control design: (a) covers all four ITGC domains (access, change, operations, IPE) relevant to UC6-dependent systems; (b) includes a defined monthly review procedure with assigned ownership; (c) specifies IPE validation steps addressing completeness and accuracy; (d) contains a remediation workflow for identified deficiencies; and (e) has been approved by an appropriate authority. Absence of any criterion results in a design gap finding.
- **Hours:** 4 — **Assigned to:** Lars Jensen

### Tests of Effectiveness
**ToE 1**
- **Population:** All 12 monthly ITGC and IPE validation review artifacts produced by the IT Control Owner during the audit scope period January 2025 through December 2025, sourced from the GRC/document management system or shared repository.
- **Sampling:** Full population — size: 12 — The population is limited to 12 items (one per month). Full population testing is cost-effective, eliminates sampling risk entirely, and is proportionate to the medium significance rating and partially reliable IT dependency classification, which warrants higher coverage.
- **Step:** Inspect each of the 12 monthly ITGC and IPE validation review artifacts to verify that: (1) a review was performed and documented for each calendar month; (2) the review was completed within the required timeframe (i.e., within the same month or by a defined deadline); (3) the artifact bears evidence of performance and approval by the IT Control Owner (e.g., sign-off, dated approval, electronic workflow completion); and (4) the scope of each review covers all required ITGC domains and IPE reports as defined in the control design.
- **Methodology:** Inspection
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Extract review completion metadata from GRC or document management system
SELECT
    review_id,
    review_month,
    review_year,
    date_completed,
    approved_by,
    approval_date,
    scope_domains_covered,
    ipe_reports_validated,
    status
FROM itgc_review_log
WHERE review_year = 2025
    AND control_id = 'CTRL-0009'
ORDER BY review_year, review_month;

-- Flag missing months (gaps in monthly cadence)
SELECT
    m.month_number,
    CASE WHEN r.review_month IS NULL THEN 'MISSING' ELSE 'PRESENT' END AS review_status
FROM (
    SELECT generate_series(1,12) AS month_number
) m
LEFT JOIN itgc_review_log r
    ON r.review_month = m.month_number
    AND r.review_year = 2025
    AND r.control_id = 'CTRL-0009';

-- Flag reviews completed outside the required timeframe
SELECT
    review_id,
    review_month,
    date_completed,
    DATEDIFF(day, DATEADD(month, review_month, '2024-12-31'), date_completed) AS days_late
FROM itgc_review_log
WHERE review_year = 2025
    AND control_id = 'CTRL-0009'
    AND date_completed > DATEADD(month, 1, DATEFROMPARTS(2025, review_month, 1));

-- Flag reviews missing owner sign-off
SELECT
    review_id,
    review_month,
    approved_by,
    approval_date
FROM itgc_review_log
WHERE review_year = 2025
    AND control_id = 'CTRL-0009'
    AND (approved_by IS NULL OR approval_date IS NULL);`
- **Evidence:** Monthly ITGC and IPE review completion logs or artifacts from GRC system; sign-off records or workflow approval timestamps; review scope checklists
- **Pass criteria:** All 12 monthly reviews are present with no gaps; each review is completed and approved within the required period; each artifact demonstrates sign-off by the IT Control Owner; all required ITGC domains and IPE reports are documented as in-scope. Any missing month, unsigned artifact, or incomplete scope constitutes an exception.
- **Hours:** 5 — **Assigned to:** Jan Bakker

**ToE 2**
- **Population:** All ITGC exceptions or deficiencies identified and documented during monthly reviews performed by the IT Control Owner in the period January 2025 through December 2025, sourced from the GRC system exception log or remediation tracker.
- **Sampling:** Full population — size: None — The full population of identified exceptions is tested to assess completeness of remediation follow-through. Population size is unknown at planning stage and will be determined upon extraction; full population is applied given the medium significance and detective control nature, ensuring no remediation gaps are missed.
- **Step:** For all ITGC/IPE exceptions logged during 2025 monthly reviews, verify that: (1) each exception has a documented root cause analysis; (2) a remediation action was assigned with an owner and target date; (3) remediation was completed and evidenced within the target date; (4) a compensating control was documented where remediation extended beyond the review period; and (5) the IT Control Owner formally closed the exception with documented rationale.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd
from datetime import datetime

# Load exception/remediation tracker export
exceptions_df = pd.read_csv('itgc_exceptions_2025.csv', parse_dates=['date_identified', 'target_remediation_date', 'actual_close_date'])

# Filter to CTRL-0009 scope
exceptions_df = exceptions_df[exceptions_df['control_id'] == 'CTRL-0009']

# Flag exceptions missing root cause
no_root_cause = exceptions_df[exceptions_df['root_cause'].isna() | (exceptions_df['root_cause'].str.strip() == '')]

# Flag exceptions missing remediation owner or target date
missing_remediation_meta = exceptions_df[
    exceptions_df['remediation_owner'].isna() |
    exceptions_df['target_remediation_date'].isna()
]

# Flag overdue remediations (not closed by target date)
today = pd.Timestamp('2025-12-31')
overdue = exceptions_df[
    (exceptions_df['actual_close_date'].isna()) |
    (exceptions_df['actual_close_date'] > exceptions_df['target_remediation_date'])
]

# Flag exceptions without compensating control where overdue
no_compensating = overdue[overdue['compensating_control_documented'].str.upper() != 'YES']

# Flag exceptions not formally closed
not_closed = exceptions_df[exceptions_df['status'].str.upper() != 'CLOSED']

# Summarise findings
print('Missing root cause:', len(no_root_cause))
print('Missing remediation metadata:', len(missing_remediation_meta))
print('Overdue remediations:', len(overdue))
print('Overdue without compensating control:', len(no_compensating))
print('Not formally closed:', len(not_closed))

# Export exception detail for workpaper
exception_summary = pd.concat([no_root_cause, missing_remediation_meta, no_compensating, not_closed]).drop_duplicates()
exception_summary.to_csv('exception_remediation_gaps_CTRL0009.csv', index=False)`
- **Evidence:** ITGC exception and remediation tracker export from GRC system; closure approvals and sign-off documentation; compensating control documentation where applicable; email or workflow evidence of remediation verification
- **Pass criteria:** All logged exceptions have documented root cause analysis, assigned remediation owner and target date, and timely closure evidence. Exceptions not closed by target date have a documented compensating control. No exceptions remain open beyond 2025-12-31 without documented management acceptance. Any exception lacking required documentation or timely remediation constitutes a test failure.
- **Hours:** 6 — **Assigned to:** Jan Bakker

**ToE 3**
- **Population:** All IPE reports identified in-scope for CTRL-0009 monthly validation during January 2025 through December 2025. For each monthly review, validate a selection of IPE reports used to support UC6-derived controls, sourced from the IPE inventory and associated system-generated report logs.
- **Sampling:** Stratified — size: 25 — IPE reports are stratified by system/application (stratum) to ensure coverage across all UC6-dependent systems. Within each stratum, months are randomly selected. A combined sample of approximately 25 report-validation instances is targeted, providing sufficient coverage given the medium significance rating and partially reliable IT dependency classification without exhaustive testing of all monthly instances.
- **Step:** For each sampled IPE report-validation instance: (1) obtain the IPE report as used in the monthly ITGC review; (2) re-perform completeness validation by independently extracting the underlying data from the source system and comparing record counts and key totals to the report; (3) re-perform accuracy validation by reconciling a subset of individual records between the source data and the report output; (4) verify that the report parameters (date range, filters, system version) used are consistent with those documented in the IPE validation checklist; and (5) confirm that the IT Control Owner's validation sign-off matches the validated version of the report.
- **Methodology:** Re-performance and Inspection
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Step 1: Extract source system population for IPE completeness check
-- (Parameterise by report_name, report_month, source_system)
SELECT
    report_name,
    report_month,
    source_system,
    COUNT(*) AS source_record_count,
    SUM(key_amount_field) AS source_total_amount
FROM source_system_table
WHERE report_month BETWEEN '2025-01-01' AND '2025-12-31'
    AND filter_criteria = [documented_filter_parameter]
GROUP BY report_name, report_month, source_system;

-- Step 2: Extract IPE report output for same parameters
SELECT
    report_name,
    report_month,
    report_record_count,
    report_total_amount,
    report_parameters,
    report_generated_by,
    report_version
FROM ipe_report_log
WHERE report_month BETWEEN '2025-01-01' AND '2025-12-31'
    AND control_id = 'CTRL-0009'
    AND report_name = [sampled_report_name];

-- Step 3: Reconciliation — flag discrepancies
SELECT
    s.report_name,
    s.report_month,
    s.source_record_count,
    r.report_record_count,
    s.source_record_count - r.report_record_count AS count_variance,
    s.source_total_amount - r.report_total_amount AS amount_variance
FROM source_counts s
JOIN ipe_report_counts r
    ON s.report_name = r.report_name
    AND s.report_month = r.report_month
WHERE ABS(s.source_record_count - r.report_record_count) > 0
   OR ABS(s.source_total_amount - r.report_total_amount) > 0;

-- Step 4: Verify report parameters match documented checklist
SELECT
    r.report_name,
    r.report_month,
    r.report_parameters AS actual_parameters,
    c.documented_parameters,
    CASE WHEN r.report_parameters = c.documented_parameters THEN 'MATCH' ELSE 'MISMATCH' END AS parameter_check
FROM ipe_report_log r
JOIN ipe_validation_checklist c
    ON r.report_name = c.report_name
    AND r.report_month = c.review_month
WHERE r.control_id = 'CTRL-0009';`
- **Evidence:** IPE validation checklists for sampled months; system-generated report files (PDF/CSV) as used in the review; source system data extracts for re-performance; IT Control Owner sign-off records; report parameter configuration documentation
- **Pass criteria:** For all sampled IPE report-validation instances: (a) record counts and key totals reconcile between source system and IPE report with zero unexplained variance; (b) report parameters match documented checklist specifications; (c) sign-off is on the validated version of the report; and (d) no instances of the IT Control Owner approving an IPE report that was subsequently identified as inaccurate or incomplete. Any unexplained variance or parameter mismatch constitutes an exception.
- **Hours:** 8 — **Assigned to:** Jan Bakker

**ToE 4**
- **Population:** All changes to in-scope IT systems (applications and infrastructure supporting UC6-derived controls) implemented during January 2025 through December 2025, sourced from the change management system (e.g., ServiceNow or equivalent ITSM tool).
- **Sampling:** Random — size: 25 — A random sample of 25 change records from the full population is selected in accordance with standard ITGC testing sample sizes for medium-significance controls over a 12-month period. Random selection avoids selection bias and supports statistical inference. Sample size is calibrated to the partially reliable IT dependency classification, warranting moderate to elevated coverage.
- **Step:** For each sampled change record: (1) verify that the change was formally authorized prior to implementation with documented approval from an appropriate authority; (2) confirm that the change was tested in a non-production environment before promotion to production; (3) verify that the change followed the defined change management process (request, approval, test, implement, post-implementation review); (4) assess whether any emergency or unauthorized changes are present and whether they were retrospectively approved; and (5) cross-reference selected changes against the monthly ITGC review artifacts to confirm that change activity was captured and assessed in the IT Control Owner's review.
- **Methodology:** Inspection and Re-performance
- **CAAT tool:** SQL
- **CAAT pseudocode:** `-- Extract change log for in-scope systems Jan-Dec 2025
SELECT
    change_id,
    change_type,
    system_name,
    requested_by,
    approved_by,
    approval_date,
    implementation_date,
    test_environment_tested,
    post_impl_review_completed,
    emergency_change_flag,
    retrospective_approval,
    status
FROM change_management_log
WHERE implementation_date BETWEEN '2025-01-01' AND '2025-12-31'
    AND system_name IN (SELECT system_name FROM uc6_inscope_systems)
ORDER BY implementation_date;

-- Flag unauthorized changes (no approval before implementation)
SELECT change_id, system_name, implementation_date, approved_by, approval_date
FROM change_management_log
WHERE implementation_date BETWEEN '2025-01-01' AND '2025-12-31'
    AND system_name IN (SELECT system_name FROM uc6_inscope_systems)
    AND (approved_by IS NULL OR approval_date > implementation_date);

-- Flag changes not tested in non-production
SELECT change_id, system_name, change_type, test_environment_tested
FROM change_management_log
WHERE implementation_date BETWEEN '2025-01-01' AND '2025-12-31'
    AND system_name IN (SELECT system_name FROM uc6_inscope_systems)
    AND test_environment_tested != 'YES'
    AND change_type != 'Emergency';

-- Flag emergency changes without retrospective approval
SELECT change_id, system_name, implementation_date, emergency_change_flag, retrospective_approval
FROM change_management_log
WHERE implementation_date BETWEEN '2025-01-01' AND '2025-12-31'
    AND system_name IN (SELECT system_name FROM uc6_inscope_systems)
    AND emergency_change_flag = 'YES'
    AND (retrospective_approval IS NULL OR retrospective_approval != 'YES');`
- **Evidence:** Change management system records (change requests, approvals, test evidence, implementation records); emergency change log; post-implementation review documentation; monthly ITGC review artifacts referencing change activity
- **Pass criteria:** All sampled changes have documented pre-implementation authorization; all non-emergency changes have evidence of testing in a non-production environment; all emergency changes have documented retrospective approval; changes are traceable to the monthly ITGC review coverage. Any unauthorized change, untested production change, or emergency change lacking retrospective approval constitutes an exception.
- **Hours:** 7 — **Assigned to:** Lars Jensen

**ToE 5**
- **Population:** All logical access provisioning, modification, and de-provisioning events for in-scope systems supporting UC6-derived controls during January 2025 through December 2025, sourced from the identity and access management (IAM) system or Active Directory/LDAP access logs.
- **Sampling:** Exception-based — size: None — An exception-based approach is applied using CAAT analysis to identify the full population of access anomalies (e.g., orphaned accounts, excessive privilege, dormant privileged accounts, access not recertified). All flagged exceptions are then inspected. This approach is appropriate given the partially reliable IT dependency classification and the detective nature of the control, maximizing coverage of high-risk access events without exhaustive sampling of routine, low-risk provisioning.
- **Step:** Using automated CAAT extraction from the IAM system: (1) identify all active user accounts with privileged or elevated access to UC6-dependent systems and verify that each has a valid, current business justification and manager approval; (2) identify accounts belonging to terminated employees that remain active beyond the termination date; (3) identify dormant privileged accounts (no login activity for 90+ days) that have not been disabled or reviewed; (4) verify that access recertification was completed at least once during the audit period per policy; and (5) cross-reference access events against the monthly ITGC review artifacts to confirm access anomalies were identified and addressed by the IT Control Owner.
- **Methodology:** Analytical Procedure and Inspection
- **CAAT tool:** Python
- **CAAT pseudocode:** `import pandas as pd
from datetime import datetime, timedelta

# Load IAM export and HR termination data
iam_df = pd.read_csv('iam_access_log_2025.csv', parse_dates=['account_created_date', 'last_login_date', 'termination_date', 'last_recertification_date'])
hr_df = pd.read_csv('hr_terminations_2025.csv', parse_dates=['termination_date'])

# Filter to in-scope systems
iam_df = iam_df[iam_df['system_name'].isin(['UC6_SYSTEM_A', 'UC6_SYSTEM_B'])]  # parameterise

# Flag 1: Orphaned accounts — terminated employees with active access
terminated_active = iam_df[
    iam_df['employee_id'].isin(hr_df['employee_id']) &
    (iam_df['account_status'] == 'ACTIVE') &
    (iam_df['last_login_date'] >= iam_df['termination_date'])
]

# Flag 2: Dormant privileged accounts (no login > 90 days)
cutoff_date = pd.Timestamp('2025-12-31') - pd.Timedelta(days=90)
dormant_privileged = iam_df[
    (iam_df['privilege_level'].isin(['Admin', 'Privileged', 'Superuser'])) &
    (iam_df['last_login_date'] < cutoff_date) &
    (iam_df['account_status'] == 'ACTIVE')
]

# Flag 3: Privileged accounts without current approval
no_approval = iam_df[
    (iam_df['privilege_level'].isin(['Admin', 'Privileged', 'Superuser'])) &
    (iam_df['manager_approval'].isna() | (iam_df['manager_approval'].str.upper() != 'YES'))
]

# Flag 4: Access not recertified in 2025
not_recertified = iam_df[
    (iam_df['last_recertification_date'].isna()) |
    (iam_df['last_recertification_date'] < pd.Timestamp('2025-01-01'))
]

# Summarise
print('Orphaned active accounts:', len(terminated_active))
print('Dormant privileged accounts:', len(dormant_privileged))
print('Privileged accounts without approval:', len(no_approval))
print('Accounts not recertified in 2025:', len(not_recertified))

# Export for workpaper
all_flags = pd.concat([terminated_active, dormant_privileged, no_approval, not_recertified]).drop_duplicates()
all_flags.to_csv('access_exceptions_CTRL0009.csv', index=False)`
- **Evidence:** IAM system user access report; HR termination listing for 2025; access recertification completion records; manager approval documentation for privileged accounts; monthly ITGC review artifacts referencing access management
- **Pass criteria:** No active accounts exist for terminated employees beyond a defined grace period (e.g., 1 business day post-termination); no dormant privileged accounts exist without documented review and disposition; all privileged accounts have current manager approval; access recertification was completed at least once in 2025 for all in-scope systems; all access anomalies identified by CAAT were documented and addressed in the monthly ITGC review. Any exception not identified or remediated by the IT Control Owner constitutes a control failure.
- **Hours:** 6 — **Assigned to:** Jan Bakker

### ⚠️ Sufficiency Flags

- `PERIOD_INCOMPLETE` — Evidence period does not cover the full audit scope period
- `INDEPENDENCE_GAP` — Control owner is also the primary evidence provider with no independent corroboration

---
## Resource Summary

🔴 **Jan Bakker**: 174h assigned / 40h available (delta: 134h)
🔴 **Sara Li**: 100h assigned / 24h available (delta: 76h)
🟢 **Mehmet Yilmaz**: 4h assigned / 32h available (delta: -28h)
🟢 **Priya Nair**: 5h assigned / 16h available (delta: -11h)
🔴 **Lars Jensen**: 32h assigned / 20h available (delta: 12h)

### 🚨 Resource Alerts

- Jan Bakker: 174h assigned vs 40h available (+134h overrun)
- Sara Li: 100h assigned vs 24h available (+76h overrun)
- Lars Jensen: 32h assigned vs 20h available (+12h overrun)