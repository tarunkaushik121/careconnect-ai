
# US Healthcare — Enrollment and Eligibility

## 1. Enrollment

Enrollment is the process of registering an eligible
individual for coverage under a health insurance plan.

Common enrollment activities:
- New member enrollment
- Dependent addition or removal
- Demographic information updates
- Plan changes
- Coverage termination
- Coverage reinstatement

## 2. Eligibility

Eligibility determines whether a member has active
coverage for a specific date or period.

An eligibility check may evaluate:
- Member identification
- Coverage effective date
- Coverage termination date
- Plan information
- Subscriber and dependent relationships
- Applicable benefit details

Active eligibility does not guarantee payment
for a particular healthcare service.

## 3. Enrollment vs Eligibility

Enrollment:
Adds or maintains coverage information in a system.

Eligibility:
Verifies whether coverage is applicable for a
specific individual and date.

## 4. Coverage Dates

Effective Date:
Date on which coverage begins.

Termination Date:
Date on which coverage ends.

Reinstatement:
Restoration of coverage following termination,
according to applicable program or plan rules.

## 5. Healthcare EDI Transactions

X12 834:
Benefit enrollment and maintenance transaction.

X12 270:
Healthcare eligibility benefit inquiry.

X12 271:
Healthcare eligibility benefit response.

## 6. Member Intake Workflow

A fictional member intake system may:

1. Receive an enrollment or update request.
2. Validate mandatory fields.
3. Check member identifiers.
4. Evaluate duplicate requests.
5. Verify effective and termination dates.
6. Process authorized updates.
7. Record processing results.
8. Route exceptions for review.

## 7. Common Exceptions

- Missing member ID
- Invalid effective date
- Conflicting member records
- Duplicate enrollment transaction
- Invalid dependent relationship
- Inconsistent coverage dates
- Downstream processing failure

## 8. Data Security

Member information must be handled according
to applicable privacy and security requirements.

Do not expose sensitive information in application
logs or unauthorized responses.

## References

https://www.cms.gov/
https://www.healthcare.gov/
https://x12.org/

## Disclaimer

Educational reference only.
No real member data or insurer-specific policies.
