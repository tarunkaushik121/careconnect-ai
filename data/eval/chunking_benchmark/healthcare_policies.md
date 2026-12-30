
# CareConnect AI — Synthetic Healthcare Support Policies

## Member Intake

### Required Fields

Every new member intake request must include a member identifier, request type, submission date, and contact information. The intake service checks that required information is present before proceeding.

Requests with missing required fields are marked INCOMPLETE and returned for correction. The processing service must not treat an incomplete request as approved.

### Duplicate Requests

The intake service checks for previously submitted requests using the member identifier, request type, and request reference. A matching request is reviewed before further processing.

Duplicate intake requests are marked DUPLICATE_REVIEW and must not automatically create a second member update.

## Eligibility

### Coverage Verification

The eligibility process checks enrollment status, applicable coverage dates, and plan details. It must distinguish a member who is inactive from a member whose requested service date falls outside the coverage period.

When coverage dates cannot be verified, the request is routed for manual review rather than automatically confirmed as eligible.

## Claims

### Missing Information

A claims intake record must contain the required claim identifiers and applicable service information. Missing fields can prevent the record from progressing through validation.

Claims with missing mandatory information are placed in PENDING_INFORMATION status until the required information is supplied.

## Prior Authorization

### Review Workflow

A prior authorization request is evaluated against the applicable plan requirements and the submitted supporting information. The outcome is recorded with a reference identifier.

Requests requiring additional supporting documents are marked ADDITIONAL_INFORMATION_REQUIRED before further review.

## Exception Handling

### Human Review

Conflicting member details must be escalated to a human reviewer before any protected member information is updated.

Temporary technical failures may be retried according to the service retry policy, but validation conflicts require a separate review workflow.
