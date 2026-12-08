# Requirements

## 1. Overview

This document defines the requirements for **AI Customer Recovery**.

The requirements describe the features, behaviors, constraints, and characteristics that the platform must have.

The goal is to establish a clear foundation for system development before implementation.

---

# 2. Purpose of the Requirements

The requirements should help to:

* define the product scope;
* guide development;
* prevent unnecessary features from being included in the MVP;
* facilitate test creation;
* document project decisions;
* establish acceptance criteria;
* allow the platform to evolve in the future.

---

# 3. Scope

The system must allow companies to:

```text
Register company
       ↓
Register users
       ↓
Register leads/customers
       ↓
Record interactions
       ↓
Identify opportunities
       ↓
Configure automations
       ↓
Execute follow-ups
       ↓
Use AI
       ↓
Monitor responses
       ↓
Measure results
```

---

# 4. Requirements Classification

Requirements will be classified as follows:

```text
FR   → Functional Requirement
NFR  → Non-Functional Requirement
BR   → Business Rule
AI   → Artificial Intelligence Requirement
SEC  → Security Requirement
LGPD → Privacy and Data Protection Requirement
INT  → Integration Requirement
```

---

# 5. Functional Requirements

## FR01 — Company Registration

The system must allow a company to be registered.

Minimum data:

* name;
* email;
* phone number;
* basic information;
* account settings.

### Acceptance Criteria

```text
Given that the user does not have a company
        ↓
The user registers
        ↓
The system validates the data
        ↓
The company is created
```

---

## FR02 — Authentication

The system must allow users to log in.

Features:

* login;
* logout;
* account recovery;
* session protection;
* credential management.

### Acceptance Criteria

```text
Valid credentials
       ↓
Access granted
```

```text
Invalid credentials
       ↓
Access denied
```

---

## FR03 — User Management

The company's administrator must be able to manage users.

Possible information:

* name;
* email;
* role;
* status;
* permissions.

Possible roles:

```text
Administrator
Manager
Customer Service Agent
```

---

## FR04 — Permission Control

The system must control access to features according to the user's permissions.

Example:

```text
Administrator
 ├── Users
 ├── Settings
 ├── Automations
 ├── Customers
 └── Reports

Manager
 ├── Automations
 ├── Customers
 ├── Conversations
 └── Reports

Customer Service Agent
 ├── Customers
 ├── Conversations
 └── Customer Service
```

Permissions must be defined centrally.

---

## FR05 — Customer Registration

The system must allow customers to be registered.

Possible information:

* name;
* phone number;
* email;
* tags;
* status;
* source;
* notes;
* last contact date.

---

## FR06 — Lead Registration

The system must allow leads to be registered.

A lead may have:

* identification;
* source;
* status;
* interest;
* creation date;
* last interaction;
* assigned user;
* history.

Possible states:

```text
New
 ↓
Being Assisted
 ↓
Interested
 ↓
Follow-up
 ↓
Converted
```

There must also be states for situations such as:

```text
No Response
Lost
Closed
```

---

## FR07 — Customer History

The system must maintain a history of customer interactions.

Example:

```text
Customer created
      ↓
Message received
      ↓
Message sent
      ↓
Quote
      ↓
No response
      ↓
Follow-up
      ↓
Response
```

---

## FR08 — Conversation Records

The system must record conversations between the company and the customer.

Each message may contain:

* sender;
* recipient;
* content;
* date;
* channel;
* status;
* external identifier.

---

## FR09 — Event Logging

The system must record important events.

Examples:

```text
Lead created
Message received
Message sent
Follow-up created
Follow-up sent
Follow-up cancelled
Customer replied
Automation executed
Automation ended
Customer service agent took over conversation
```

---

## FR10 — Identification of Leads with No Response

The system must identify leads that have not responded within the defined period.

Example:

```text
Last message
      ↓
Wait 24 hours
      ↓
Customer does not respond
      ↓
Lead becomes eligible for follow-up
```

The period must be configurable.

---

## FR11 — Automation Creation

The system must allow users to create automations.

An automation must have:

* name;
* description;
* status;
* trigger;
* conditions;
* actions;
* interval;
* attempt limit.

---

## FR12 — Triggers

Automations must be able to start based on events.

Examples:

```text
Lead created
Customer does not respond
Quote sent
Customer becomes inactive
Appointment cancelled
Status changed
Event received from an integration
```

The initial set of triggers will be defined by the MVP.

---

## FR13 — Conditions

An automation may have conditions.

Example:

```text
IF

last contact > 24 hours

AND

status = interested

AND

no pending follow-up exists

THEN

execute automation
```

---

## FR14 — Actions

An automation may execute actions.

Examples:

```text
Send message
Wait for a period
Change status
Add tag
Create task
Forward to a human agent
End automation
```

---

## FR15 — Follow-up Scheduling

The system must allow follow-ups to be scheduled.

Each follow-up must have:

* customer;
* automation;
* date/time;
* status;
* attempt number;
* message;
* channel.

Possible states:

```text
Pending
Scheduled
Sent
Cancelled
Failed
Completed
```

---

## FR16 — Automatic Cancellation

When the customer replies, pending follow-ups related to that conversation must be cancelled when the automation rule defines this behavior.

Example:

```text
Follow-up scheduled
       ↓
Customer replies
       ↓
System detects the response
       ↓
Follow-up cancelled
```

---

## FR17 — Follow-up Limit

The system must allow users to define a maximum number of attempts.

Example:

```text
Follow-up 1
     ↓
Follow-up 2
     ↓
Maximum reached
     ↓
Automation ended
```

---

## FR18 — Interval Between Follow-ups

The system must allow users to configure the interval between attempts.

Example:

```text
Interaction
   ↓
24h
   ↓
Follow-up 1
   ↓
48h
   ↓
Follow-up 2
```

---

## FR19 — AI-Powered Message Generation

The system must allow AI to be used to generate messages.

The AI may receive information such as:

```text
Name
Context
Last interaction
Product/service
Status
Follow-up objective
Communication tone
```

---

## FR20 — Message Personalization

Generated messages must be able to use available information about the customer and the context.

Example:

```text
Name: Ana
Interest: Service X
Last interaction: 2 days ago
```

Result:

```text
Contextualized message
```

The AI must not invent information that is not available.

---

## FR21 — Message Approval

The system may allow certain workflows to require human approval before sending.

Example:

```text
AI generates message
       ↓
Human review
       ↓
Approve
       ↓
Send
```

This feature may be prioritized according to the use case.

---

## FR22 — Response Classification

AI may classify customer responses.

Examples:

```text
Interested
Question
Negotiation
Requests human assistance
Refusal
Opt-out
Unrelated
```

The final list will be configurable as the product evolves.

---

## FR23 — Human Handoff

The system must allow a conversation to be forwarded to a customer service agent.

Example:

```text
Customer replies
       ↓
AI analyzes the response
       ↓
Human assistance required?
       ↓
YES
       ↓
Customer service agent takes over
```

---

## FR24 — Human Customer Service

An authorized user must be able to view and take over conversations.

Human intervention must interrupt or modify automations according to the configured rules.

---

## FR25 — Conversation Statuses

Each conversation must have a status.

Examples:

```text
Open
Under Automation
Waiting for Customer
Waiting for Customer Service Agent
Being Handled
Resolved
Closed
```

---

## FR26 — Dashboard

The system must have a basic dashboard.

Possible information:

```text
Leads
Customers
Follow-ups
Responses
Recovered Customers
Conversions
Executed Automations
```

---

## FR27 — Metrics

The system must calculate metrics related to automations.

Possible metrics:

* leads followed up;
* follow-ups sent;
* responses;
* recovered leads;
* conversions;
* response rate;
* recovery rate;
* completed automations.

---

## FR28 — Automation History

The system must allow users to view automation history.

Example:

```text
Automation: Lead Recovery

Lead: #1234

09:00 → Lead identified
09:01 → Follow-up created
09:02 → Message sent
11:30 → Customer replied
11:30 → Follow-up cancelled
```

---

## FR29 — Template Configuration

The system may allow users to create message templates.

Example:

```text
Hello, {{name}}!

I noticed that you were interested in
{{service}}.

Can I help you with more information?
```

Templates may be used directly or as references for AI-generated messages.

---

## FR30 — Tags

The system must allow customers to be categorized using tags.

Examples:

```text
interested
inactive-customer
quote
priority
new-lead
```

---

## FR31 — Search

The system must allow users to search for customers, leads, and conversations.

Possible filters:

* name;
* phone number;
* email;
* status;
* tag;
* period;
* automation;
* assigned user.

---

## FR32 — Filters

Users must be able to filter relevant data.

Example:

```text
Status: No Response
Period: Last 30 Days
Automation: Recovery
```

---

## FR33 — Notifications

The system may send notifications related to important events.

Examples:

* customer requests human assistance;
* automation fails;
* integration becomes unavailable;
* task is created.

---

## FR34 — Company Settings

The administrator must be able to configure:

* company information;
* users;
* automations;
* channels;
* business hours;
* rules;
* preferences;
* AI settings.

---

# 6. Non-Functional Requirements

## NFR01 — Usability

The interface must be simple and allow non-technical users to configure basic automations.

---

## NFR02 — Responsiveness

The interface must work properly on:

* desktop computers;
* laptops;
* tablets;
* mobile devices, when applicable.

---

## NFR03 — Performance

Common operations must have appropriate response times.

Time-consuming processes must be executed asynchronously when necessary.

---

## NFR04 — Scalability

The architecture must support growth from:

```text
1 company
 ↓
10 companies
 ↓
100 companies
 ↓
1,000+ companies
```

without requiring a complete system rewrite.

---

## NFR05 — Availability

The system must be designed to minimize downtime.

Critical components must have appropriate failure-handling mechanisms.

---

## NFR06 — Maintainability

The code must be organized in a modular way.

Principles:

* separation of responsibilities;
* low coupling;
* reusable components;
* documentation;
* tests;
* consistent standards.

---

## NFR07 — Testability

Core features must have automated tests whenever applicable.

Priorities:

```text
Business Rules
       ↓
Automations
       ↓
Follow-ups
       ↓
Integrations
       ↓
AI
```

---

## NFR08 — Observability

The system must record the information needed to identify problems.

Possible resources:

* logs;
* metrics;
* events;
* monitoring;
* error tracking.

---

## NFR09 — Configurability

Whenever possible, rules that vary between companies must be configurable rather than hardcoded.

---

# 7. Artificial Intelligence Requirements

## AI01 — Context

AI must receive only the context necessary to perform a specific task.

---

## AI02 — No Fabrication

AI must not invent:

* prices;
* schedules;
* products;
* services;
* policies;
* customer information;
* commercial terms.

When information is unavailable, AI must follow the rule defined by the system.

---

## AI03 — Rule-Based Control

AI must operate within business rules.

```text
Data
 ↓
Rules
 ↓
AI
 ↓
Validation
 ↓
Action
```

AI must not independently determine all system rules.

---

## AI04 — Human Escalation

AI must be able to indicate when a conversation requires human assistance.

---

## AI05 — Opt-Out Detection

When applicable, the system must identify requests to stop communications and execute the corresponding rules.

Examples:

```text
"I don't want to receive messages anymore."
"Stop sending me messages."
"Remove my contact information."
```

The final behavior must be defined according to communication rules and applicable legal requirements.

---

## AI06 — Cost Control

AI calls must be controlled to avoid unnecessary usage.

Possible strategies:

* limit context size;
* use models appropriate for each task;
* store results when appropriate;
* avoid duplicate calls;
* establish usage limits.

---

## AI07 — Logging

When appropriate, the system must record sufficient information about operations performed by AI to allow auditing and problem investigation.

---

# 8. Business Rules

## BR01 — Customer Response

If the customer replies to a conversation with a pending follow-up:

```text
Customer replies
       ↓
Detect response
       ↓
Cancel pending follow-up
       ↓
Continue with the appropriate workflow
```

---

## BR02 — Attempt Limit

An automation must not exceed its configured maximum number of attempts.

---

## BR03 — Minimum Interval

The system must respect the configured minimum interval between automated messages.

---

## BR04 — Disabled Automation

If an automation is disabled:

```text
Automation = INACTIVE
       ↓
Do not create new automated actions
```

Already scheduled actions must follow a rule defined for the system.

---

## BR05 — Human Customer Service

When a conversation is taken over by a customer service agent, the system must follow the automation settings related to human intervention.

---

## BR06 — Blocked Customer

Blocked customers or customers who are not allowed to receive certain communications must not receive automated messages.

---

## BR07 — Required Data

The system must validate required data before executing an automation.

---

## BR08 — Unavailable Channel

If the communication channel is unavailable:

```text
Send attempt
       ↓
Failure
       ↓
Record error
       ↓
Apply retry policy
```

---

## BR09 — Repeated Failures

After a certain number of failures, the system must stop further automatic attempts and record the problem.

---

## BR10 — Termination

An automation must have termination conditions.

Examples:

```text
Customer replied
Attempt limit reached
Customer converted
Customer declined
Opt-out
Customer service agent took over
Automation disabled
```

---

# 9. Security Requirements

## SEC01 — Authentication

Access to private areas must require authentication.

---

## SEC02 — Authorization

Users may only perform actions permitted by their roles.

---

## SEC03 — Passwords

Passwords must not be stored in plain text.

---

## SEC04 — Secrets

API credentials and external service credentials must not be stored directly in the code.

Use:

```text
Environment Variables
Secret Manager
```

depending on the environment.

---

## SEC05 — Communication

Communications between the client and server must use secure transport mechanisms whenever available.

---

## SEC06 — Validation

Data received by the API must be validated before being processed.

---

## SEC07 — Company Isolation

A company must not be able to access data belonging to another company.

```text
Company A
   ↓
Data A

Company B
   ↓
Data B
```

---

## SEC08 — Logs

Logs must not unnecessarily expose sensitive information.

---

## SEC09 — Webhooks

Webhooks from external services must have validation/authentication mechanisms whenever supported.

---

## SEC10 — Rate Limiting

Sensitive endpoints must have protection mechanisms against excessive usage when necessary.

---

# 10. Privacy and LGPD Requirements

## LGPD01 — Data Minimization

The system must collect only the data necessary for its features.

---

## LGPD02 — Purpose

Data must be used according to defined purposes.

---

## LGPD03 — Access Control

Personal data must only be accessible to authorized users.

---

## LGPD04 — Retention

The system must have a data retention policy.

---

## LGPD05 — Deletion

A mechanism must be available to handle deletion requests when applicable.

---

## LGPD06 — Data Sent to AI

Before sending information to external AI services, the system must consider:

* data necessity;
* purpose;
* security;
* provider configuration;
* contractual requirements;
* applicable legal requirements.

---

## LGPD07 — Communication Data

The system must consider the rules applicable to customer communications, including requests to stop receiving communications.

---

# 11. Integration Requirements

## INT01 — Integration Architecture

Communication with external services must be isolated into specific modules.

Example:

```text
Core
 │
 └── Message Service
        │
        ├── WhatsApp
        ├── Email
        └── Others
```

---

## INT02 — Webhooks

The system must be able to receive events from external services when necessary.

Examples:

```text
Message received
Message delivered
Message sent
Message failed
```

---

## INT03 — Failure Handling

External failures must be handled without compromising the rest of the system.

---

## INT04 — Retry

Operations that fail due to temporary issues may be retried according to a retry policy.

---

## INT05 — Idempotency

External events that may be received more than once must be handled in a way that prevents duplicate operations.

---

# 12. Database Requirements

The database must store the information required for:

```text
Companies
Users
Customers
Leads
Conversations
Messages
Automations
Follow-ups
Events
Settings
```

---

## DB01 — Company Relationship

Data belonging to a company must be associated with that company's respective identifier.

---

## DB02 — Integrity

The system must preserve the integrity of relationships between entities.

---

## DB03 — History

Information required for auditing and tracking must be stored according to the defined policies.

---

## DB04 — Indexes

Frequently executed queries must have appropriate indexes when necessary.

---

# 13. API Requirements

## API01 — REST

The backend may use a REST API to communicate with the frontend and integrations.

---

## API02 — Validation

Received data must be validated.

---

## API03 — Authentication

Private endpoints must require authentication.

---

## API04 — Authorization

Endpoints must verify the user's permissions.

---

## API05 — Responses

The API must use consistent responses.

Example:

```text
200 → Success
201 → Resource created
400 → Invalid request
401 → Unauthenticated
403 → Permission denied
404 → Resource not found
409 → Conflict
422 → Invalid data
429 → Rate limit exceeded
500 → Internal server error
```

The exact status codes may vary depending on the implementation.

---

# 14. Interface Requirements

## UI01 — Dashboard

The dashboard must present the main information in a simple way.

---

## UI02 — Customers

Users must be able to:

* list;
* search;
* filter;
* view;
* edit;
* consult history.

---

## UI03 — Automations

Users must be able to:

* view automations;
* create;
* edit;
* activate;
* deactivate;
* view history.

---

## UI04 — Conversations

Users must be able to:

* view conversations;
* consult history;
* identify statuses;
* take over customer service when authorized.

---

## UI05 — Feedback

The interface must display clear messages for:

* success;
* errors;
* loading;
* validation;
* unavailability.

---

# 15. Subscription Requirements

The architecture must allow subscription plans to be created in the future.

Possible limits:

```text
Plan
 ↓
Users
 ↓
Customers
 ↓
Automations
 ↓
Messages
 ↓
AI Usage
 ↓
Integrations
```

Billing will not necessarily be implemented in the first MVP.

---

# 16. Usage Requirements

The system must allow usage limits to be established.

Possible limits:

* messages;
* customers;
* automations;
* users;
* AI calls;
* history;
* integrations.

---

# 17. Audit Requirements

The system must record important operations.

Examples:

```text
User created automation
User updated automation
User disabled automation
Automated message sent
Customer replied
Customer service agent took over conversation
Setting changed
```

---

# 18. Scalability Requirements

The platform must be designed with the following structure in mind:

```text
                    Platform
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
     Company A       Company B       Company C
        │               │               │
      Data A          Data B          Data C
```

Growth in the number of companies must not compromise data isolation.

---

# 19. Asynchronous Processing Requirements

Time-consuming processes, or processes that do not need to block the API response, must be able to run in the background.

Examples:

```text
Message sending
AI generation
Event processing
Follow-ups
Reports
```

Possible architecture:

```text
API
 ↓
Queue
 ↓
Worker
 ↓
Processing
 ↓
Result
```

---

# 20. Scheduler Requirements

The system must have a mechanism for executing scheduled actions.

Example:

```text
Follow-up:
2026-09-25 14:00

        ↓

Scheduler checks

        ↓

Scheduled time reached

        ↓

Execute follow-up
```

The mechanism may be replaced or improved as the system scales.

---

# 21. Testing Requirements

## TEST01 — Unit Tests

Primarily test:

* business rules;
* conditions;
* states;
* interval calculations;
* limits.

---

## TEST02 — Integration Tests

Test:

* database;
* API;
* scheduler;
* external services;
* webhooks.

---

## TEST03 — Workflow Tests

Example:

```text
Lead
 ↓
No response
 ↓
Follow-up
 ↓
Customer replies
 ↓
Follow-up cancelled
```

---

## TEST04 — Security Tests

Test:

* authentication;
* authorization;
* company isolation;
* validation;
* unauthorized access;
* data exposure.

---

## TEST05 — AI Tests

Evaluate:

* message quality;
* adherence to context;
* absence of fabricated information;
* classification;
* human handoff;
* behavior in unexpected situations.

---

# 22. MVP Requirements

The MVP must prioritize the following requirements:

```text
┌──────────────────────────────────────┐
│                 MVP                  │
├──────────────────────────────────────┤
│ ✓ Company registration              │
│ ✓ Authentication                    │
│ ✓ Users                             │
│ ✓ Customers / Leads                 │
│ ✓ Conversations                     │
│ ✓ Messages                          │
│ ✓ Follow-ups                        │
│ ✓ Automation rules                  │
│ ✓ Scheduler                         │
│ ✓ AI message generation             │
│ ✓ Response detection                │
│ ✓ Follow-up cancellation            │
│ ✓ Human handoff                     │
│ ✓ History                           │
│ ✓ Basic dashboard                   │
│ ✓ Access control                    │
│ ✓ Basic security                    │
└──────────────────────────────────────┘
```

---

# 23. Out of Scope for the MVP

The following features will not be initial priorities:

```text
✗ Native mobile application
✗ Voice AI
✗ Full CRM
✗ Marketplace
✗ Dozens of integrations
✗ Extremely complex automation
✗ Advanced analytics
✗ Complete financial system
✗ Affiliate program
✗ Full white-label solution
```

These features may be considered in the future.

---

# 24. Requirements Prioritization

The initial priorities will be:

## High

```text
Authentication
Companies
Users
Customers
Leads
Conversations
Messages
Follow-ups
Rules
Scheduler
AI
Communication Integration
History
Security
```

## Medium

```text
Advanced Dashboard
Templates
Tags
Advanced Filters
Notifications
Reports
```

## Low / Future

```text
Voice AI
Mobile Application
White-label
Marketplace
Additional Integrations
Advanced Analytics
```

---

# 25. General Acceptance Criteria

The product must meet the following criteria:

```text
1. User can create a company
          ↓
2. User can register customers
          ↓
3. System can record conversations
          ↓
4. System identifies an eligible opportunity
          ↓
5. Automation is triggered
          ↓
6. Follow-up is scheduled
          ↓
7. AI generates a message according to the rules
          ↓
8. Message is sent
          ↓
9. Customer replies
          ↓
10. Follow-up is cancelled
          ↓
11. Event is recorded
          ↓
12. Result appears in the system
```

---

# 26. Future Requirements

After MVP validation, the following features may be added:

```text
CRM Integrations
        ↓
More Channels
        ↓
More Automations
        ↓
Customer Reactivation
        ↓
Quote Recovery
        ↓
Campaigns
        ↓
Analytics
        ↓
Plans and Billing
        ↓
Public API
        ↓
Automation Marketplace
```

---

# 27. Summary Matrix

| Code | Requirement | Priority |
|---|---|---|
| FR01 | Company registration | High |
| FR02 | Authentication | High |
| FR03 | Users | High |
| FR04 | Permissions | High |
| FR05 | Customers | High |
| FR06 | Leads | High |
| FR07 | History | High |
| FR08 | Conversations | High |
| FR10 | Identification of leads with no response | High |
| FR11 | Automations | High |
| FR14 | Actions | High |
| FR15 | Follow-ups | High |
| FR16 | Automatic cancellation | High |
| FR19 | AI | High |
| FR23 | Human handoff | High |
| FR26 | Dashboard | Medium |
| FR27 | Metrics | Medium |
| FR29 | Templates | Medium |
| FR30 | Tags | Medium |
| NFR01 | Usability | High |
| NFR04 | Scalability | High |
| NFR06 | Maintainability | High |
| SEC01 | Authentication | High |
| SEC07 | Company isolation | High |
| LGPD01 | Data minimization | High |
| INT01 | Integration architecture | High |

---

# 28. Summary

AI Customer Recovery must provide a structure capable of:

```text
IDENTIFY
    ↓
OPPORTUNITIES
    ↓
APPLY RULES
    ↓
USE AI
    ↓
EXECUTE FOLLOW-UP
    ↓
MONITOR RESPONSE
    ↓
STOP OR CONTINUE
    ↓
FORWARD TO HUMAN AGENT
    ↓
RECORD
    ↓
MEASURE
```

The system must prioritize **controlled automation**, **security**, **privacy**, **scalability**, and **ease of use**.

The MVP must first solve the use case of **recovering leads who have stopped responding**, while keeping the architecture prepared for future automations and different business segments.