# MVP — Minimum Viable Product

## 1. Overview

The **MVP (Minimum Viable Product)** of **AI Customer Recovery** represents the first functional version of the platform.

The goal of the MVP is not to build a complete CRM system or an extremely complex automation platform.

The goal is to validate a simple hypothesis:

> **Companies lose opportunities because many leads and customers do not receive proper follow-up after an initial interaction.**

The MVP should demonstrate that it is possible to:

```text
Identify an opportunity
        ↓
Detect lack of response
        ↓
Apply a rule
        ↓
Wait for a specified period
        ↓
Generate a follow-up
        ↓
Send a message
        ↓
Detect a response
        ↓
Stop the automation
        ↓
Record the result
```

---

# 2. MVP Objective

The MVP should create a small, functional, and testable version of the product.

Its main objectives are to:

* validate the problem;
* validate the recovery workflow;
* test automations;
* test AI-powered message generation;
* test communication integrations;
* measure responses;
* identify real-world problems;
* obtain feedback from companies;
* validate users' willingness to adopt the product.

---

# 3. Main Hypothesis

The product's initial hypothesis is:

> Companies have leads or customers who have shown interest but are not properly followed up with due to a lack of time, organization, or follow-up processes.

The MVP should make it possible to test this hypothesis in practice.

---

# 4. Problem Solved by the MVP

The MVP will primarily focus on the following scenario:

```text
Company receives a lead
       ↓
Lead shows interest
       ↓
Company communicates with the lead
       ↓
Lead stops responding
       ↓
Company does not follow up
       ↓
Opportunity is lost
```

The system should transform this process into:

```text
Company receives a lead
       ↓
System records the interaction
       ↓
Lead stops responding
       ↓
System identifies an opportunity
       ↓
Waits for the configured period
       ↓
AI generates a follow-up
       ↓
Message is sent
       ↓
Does the customer respond?
    ↙       ↘
  YES       NO
   ↓          ↓
Stop       New follow-up
automation     ↓
             Limit reached?
              ↙ ↘
            YES NO
             ↓   ↓
           Stop Continue
```

---

# 5. MVP Scope

The MVP should include:

```text
┌───────────────────────────────────────┐
│                 MVP                   │
├───────────────────────────────────────┤
│                                       │
│  Company                              │
│      ↓                                │
│  Users                                │
│      ↓                                │
│  Customers / Leads                    │
│      ↓                                │
│  Conversations                        │
│      ↓                                │
│  Messages                             │
│      ↓                                │
│  Automation                           │
│      ↓                                │
│  Follow-up                            │
│      ↓                                │
│  AI                                   │
│      ↓                                │
│  Communication Channel                │
│      ↓                                │
│  Response                             │
│      ↓                                │
│  History + Metrics                    │
│                                       │
└───────────────────────────────────────┘
```

---

# 6. MVP Features

## 6.1 Company Registration

Users should be able to create an account for their company.

Minimum information:

* company name;
* email address;
* phone number;
* basic information.

Workflow:

```text
Registration
   ↓
Validation
   ↓
Company created
   ↓
Administrator created
   ↓
Dashboard
```

---

# 7. Authentication

The MVP should include authentication.

Features:

* login;
* logout;
* authenticated sessions;
* account recovery, if implemented;
* protection of private routes.

Workflow:

```text
Email + password
      ↓
Validation
      ↓
Are the credentials correct?
    ↙       ↘
  YES       NO
   ↓         ↓
Access     Error
```

---

# 8. Users

The MVP should support at least two user roles:

```text
Administrator
Agent
```

## Administrator

Should be able to:

* manage the company;
* manage users;
* manage customers;
* configure automations;
* view metrics;
* view history.

## Agent

Should be able to:

* view customers;
* view conversations;
* assist customers;
* take over conversations.

---

# 9. Customers and Leads

The MVP should allow users to register customers and leads.

Basic data:

```text
Customer
├── ID
├── Name
├── Phone
├── Email
├── Status
├── Tags
├── Source
├── Created At
└── Last Contact
```

---

# 10. Lead Status

The MVP may use simple states:

```text
NEW
   ↓
IN_PROGRESS
   ↓
INTERESTED
   ↓
NO_RESPONSE
   ↓
FOLLOW_UP
   ↓
CONVERTED
```

The following states should also be available:

```text
LOST
CLOSED
```

---

# 11. Conversations

The MVP should store conversation history.

Example:

```text
Customer
  │
  ├── Incoming message
  │
  ├── Outgoing message
  │
  ├── Incoming message
  │
  └── Follow-up
```

Each message should contain information such as:

* content;
* date/time;
* sender;
* recipient;
* channel;
* status.

---

# 12. Initial Communication Channel

The MVP should start with **a single communication channel**.

The architecture should be designed to remain decoupled, allowing additional channels to be integrated later.

Example:

```text
             AI Customer Recovery
                      │
                      ▼
              Message Service
                      │
              ┌───────┴───────┐
              ▼               ▼
          Channel 1        Future
                              │
                         Email / SMS
```

The first channel should be selected based on technical feasibility, cost, and commercial validation.

---

# 13. Detecting Lack of Response

The system should identify when a lead has stopped responding.

Example:

```text
Last message:
10:00 AM

Configured waiting time:
24 hours

         ↓

10:00 AM the following day

         ↓

Customer has not responded

         ↓

Lead is eligible for follow-up
```

---

# 14. Main Automation

The first automation will be:

> **Recovery of leads who have stopped responding.**

Workflow:

```text
LEAD
 │
 ▼
Interaction
 │
 ▼
No response
 │
 ▼
Wait
 │
 ▼
Check conditions
 │
 ▼
Generate message
 │
 ▼
Send
 │
 ▼
Wait for response
 │
 ├───────────────┐
 ▼               ▼
Responds       Does not respond
 │               │
 ▼               ▼
Stop           Next follow-up
```

---

# 15. Automation Configuration

The administrator should be able to configure at least:

* automation name;
* waiting time;
* maximum number of attempts;
* communication channel;
* objective;
* activation/deactivation.

Example:

```text
Automation:
Lead Recovery

Wait:
24 hours

Maximum:
2 follow-ups

Channel:
Initial channel

Status:
Active
```

---

# 16. Trigger

The first trigger will be:

```text
LEAD_NO_RESPONSE
```

Example:

```text
Last interaction
       ↓
Configured period has elapsed
       ↓
No response received
       ↓
Trigger activated
```

---

# 17. Conditions

Before executing a follow-up, the system should check the required conditions.

Example:

```text
IF

lead is active

AND

has not responded

AND

is not blocked

AND

there is no active human support session

AND

the attempt limit has not been reached

THEN

execute follow-up
```

---

# 18. Follow-up

A follow-up represents an attempt to re-engage a conversation.

Example:

```text
Follow-up #1
      ↓
Message sent
      ↓
Wait
      ↓
Did the customer respond?
    ↙       ↘
  YES       NO
   ↓          ↓
Stop       Follow-up #2
```

---

# 19. Attempt Limit

The system should prevent automations from sending messages indefinitely.

Example:

```text
Maximum = 2

Follow-up #1
      ↓
Follow-up #2
      ↓
End
```

---

# 20. Interval

The system should respect the configured interval.

Example:

```text
Day 1
Customer does not respond
      ↓
24 hours
      ↓
Follow-up #1
      ↓
48 hours
      ↓
Follow-up #2
```

---

# 21. AI-Powered Message Generation

AI should generate or adapt the follow-up message.

Minimum context:

```text
Customer name
Last interaction
Interest
Follow-up objective
Message tone
```

Conceptual input example:

```text
Customer:
Ana

Interest:
Service X

Last interaction:
"I'll review it and get back to you."

Objective:
Resume the conversation
```

The AI should produce a contextualized message.

---

# 22. AI Control

AI should not have unlimited freedom.

The structure will be:

```text
                 DATA
                   │
                   ▼
                 RULES
                   │
                   ▼
                   AI
                   │
                   ▼
              VALIDATION
                   │
                   ▼
                  SEND
```

AI will be primarily responsible for generating and interpreting messages.

Business rules will remain under the system's control.

---

# 23. Protection Against Fabricated Information

AI must not invent:

* prices;
* discounts;
* schedules;
* products;
* services;
* commercial terms;
* personal information;
* company promises.

Example:

```text
Information is unavailable
       ↓
AI must not invent it
       ↓
Use a safe response
or
Escalate to a human
```

---

# 24. Response Detection

When the customer responds, the system should identify the new message.

Workflow:

```text
Follow-up sent
       ↓
Customer responds
       ↓
System receives event
       ↓
Records message
       ↓
Identifies conversation
       ↓
Cancels pending follow-up
```

---

# 25. Automatic Cancellation

If the customer responds, the automation should be interrupted according to the configured rule.

```text
Pending follow-up
       ↓
Customer responds
       ↓
Follow-up cancelled
       ↓
Conversation continues
```

---

# 26. Human Handoff

When a situation requires human assistance, the system should allow the conversation to be handed off.

Example:

```text
Customer responds
       ↓
AI analyzes the message
       ↓
Is human assistance required?
       ↓
YES
       ↓
Agent takes over
       ↓
Automation interrupted
```

---

# 27. History

The system should maintain an automation history.

Example:

```text
Lead #1024

09/10 — Lead created
09/10 — Incoming message received
09/10 — Outgoing message sent
09/11 — No response
09/12 — Follow-up #1 sent
09/12 — Customer responded
09/12 — Automation ended
```

---

# 28. Dashboard

The MVP should include a simple dashboard.

Main information:

```text
┌────────────────────────────────────┐
│             DASHBOARD              │
├────────────────────────────────────┤
│                                    │
│ Leads             125              │
│ Follow-ups         87              │
│ Responses          31              │
│ Recovered          18              │
│                                    │
├────────────────────────────────────┤
│                                    │
│ Active automations: 3              │
│ Open conversations: 14             │
│                                    │
└────────────────────────────────────┘
```

The values above are examples only.

---

# 29. MVP Metrics

The initial metrics will be:

## Leads Monitored

Number of leads that have gone through the system.

---

## Follow-ups Sent

Number of automated messages sent.

---

## Responses

Number of leads that responded after a follow-up.

---

## Recovered Leads

Number of opportunities that resumed interaction after an automation.

---

## Response Rate

Formula:

```text
Response Rate =
responses / follow-ups sent × 100
```

---

## Recovery Rate

Formula:

```text
Recovery Rate =
recovered leads / eligible leads × 100
```

These metrics should be refined after the first tests.

---

# 30. Customers Page

The page should allow users to:

```text
┌─────────────────────────────────────────┐
│ Customers                               │
├─────────────────────────────────────────┤
│ Search: [____________________]          │
│                                         │
│ Name       Status        Last Contact   │
│ Ana        Interested    2 days ago     │
│ João       No response   3 days ago     │
│ Maria      Converted     1 day ago      │
│                                         │
└─────────────────────────────────────────┘
```

---

# 31. Conversations Page

The interface may follow a similar layout:

```text
┌──────────────┬──────────────────────────┐
│ Conversations│ Conversation             │
├──────────────┤                          │
│ Ana          │ Ana                      │
│ João         │                          │
│ Maria        │ Customer: Hello          │
│ Carlos       │ Company: Hello!          │
│              │ Customer: I'm interested │
│              │                          │
│              │ [ Type a message ]       │
└──────────────┴──────────────────────────┘
```

---

# 32. Automations Page

Example:

```text
┌────────────────────────────────────────┐
│ Automations                            │
├────────────────────────────────────────┤
│                                        │
│ Lead Recovery             [ACTIVE]     │
│ Wait: 24h                             │
│ Maximum: 2 attempts                   │
│                                        │
│ Quote Recovery            [INACTIVE]   │
│                                        │
└────────────────────────────────────────┘
```

---

# 33. Creating an Automation

The creation process may follow these steps:

```text
1. Name
      ↓
2. Trigger
      ↓
3. Conditions
      ↓
4. Waiting time
      ↓
5. Action
      ↓
6. Limit
      ↓
7. Activate
```

---

# 34. Automation States

An automation may have the following states:

```text
DRAFT
ACTIVE
PAUSED
DISABLED
```

Workflow:

```text
DRAFT
  ↓
ACTIVE
  ↓
PAUSED
  ↓
ACTIVE

or

ACTIVE
  ↓
DISABLED
```

---

# 35. Follow-up States

```text
PENDING
   ↓
SCHEDULED
   ↓
SENDING
   ↓
SENT
   ↓
RESPONDED
```

Other possible states:

```text
CANCELLED
FAILED
```

---

# 36. Scheduler

The MVP should include a mechanism responsible for checking scheduled actions.

Workflow:

```text
Scheduler
    │
    ▼
Finds overdue follow-ups
    │
    ▼
Checks conditions
    │
    ▼
Executes action
    │
    ▼
Records result
```

---

# 37. Asynchronous Processing

When necessary, processes may run in the background.

Example:

```text
API
 │
 ▼
Queue
 │
 ├── Generate AI content
 │
 ├── Send message
 │
 └── Process event
```

This prevents time-consuming operations from blocking application requests.

---

# 38. Multi-Tenancy

Even in the MVP, the architecture should support multiple companies.

Example:

```text
                    SYSTEM
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
      Company A    Company B    Company C
          │            │            │
       Data A       Data B       Data C
```

Each record should be associated with its corresponding company.

---

# 39. Data Isolation

Fundamental rule:

```text
Company A
   ↓
Can only access Company A data

Company B
   ↓
Can only access Company B data
```

One company must never be able to access another company's data.

---

# 40. MVP Security

The MVP should implement at least:

* authentication;
* authorization;
* password hashing;
* input validation;
* route protection;
* company-level data isolation;
* environment variables;
* credential protection;
* controlled logging.

---

# 41. Privacy

The MVP should consider data protection principles.

Priorities:

```text
Collect only necessary data
        ↓
Control access
        ↓
Protect data
        ↓
Manage retention
        ↓
Allow requests to be handled
```

The definitive implementation of legal obligations should be validated according to the actual usage context.

---

# 42. Initial Database

The main planned entities are:

```text
Company
   │
   ├── User
   │
   ├── Customer
   │       │
   │       └── Conversation
   │                  │
   │                  └── Message
   │
   ├── Automation
   │       │
   │       └── FollowUp
   │
   └── Event
```

---

# 43. Main Entities

## Company

Represents a company.

```text
Company
├── id
├── name
├── email
├── phone
├── status
├── created_at
└── updated_at
```

---

## User

Represents a user.

```text
User
├── id
├── company_id
├── name
├── email
├── password_hash
├── role
├── status
├── created_at
└── updated_at
```

---

## Customer

Represents a customer or lead.

```text
Customer
├── id
├── company_id
├── name
├── phone
├── email
├── status
├── source
├── created_at
└── updated_at
```

---

## Conversation

Represents a conversation.

```text
Conversation
├── id
├── company_id
├── customer_id
├── channel
├── status
├── started_at
└── updated_at
```

---

## Message

Represents a message.

```text
Message
├── id
├── conversation_id
├── direction
├── content
├── status
├── external_id
└── created_at
```

---

## Automation

Represents an automation.

```text
Automation
├── id
├── company_id
├── name
├── trigger
├── status
├── wait_time
├── max_attempts
├── created_at
└── updated_at
```

---

## FollowUp

Represents a follow-up execution.

```text
FollowUp
├── id
├── automation_id
├── customer_id
├── conversation_id
├── attempt
├── scheduled_at
├── sent_at
├── status
└── created_at
```

---

## Event

Represents a system event.

```text
Event
├── id
├── company_id
├── type
├── entity
├── entity_id
├── payload
└── created_at
```

---

# 44. Initial API

Conceptual endpoints:

```text
POST   /auth/login
POST   /auth/logout

GET    /companies/me
PATCH  /companies/me

GET    /users
POST   /users
PATCH  /users/:id
DELETE /users/:id

GET    /customers
POST   /customers
GET    /customers/:id
PATCH  /customers/:id

GET    /conversations
GET    /conversations/:id
POST   /conversations/:id/messages

GET    /automations
POST   /automations
GET    /automations/:id
PATCH  /automations/:id
DELETE /automations/:id

GET    /follow-ups
GET    /events

GET    /dashboard
```

The final endpoints will be defined during API documentation.

---

# 45. Initial Architecture

Conceptual architecture:

```text
                    FRONTEND
                       │
                       ▼
                  API / BACKEND
                       │
        ┌──────────────┼───────────────┐
        │              │               │
        ▼              ▼               ▼
     Database      Automation         AI
        │            Engine             │
        │              │               │
        │              ▼               │
        │          Scheduler           │
        │              │               │
        └──────────────┼───────────────┘
                       ▼
                Message Service
                       │
                       ▼
                External Channel
```

---

# 46. Separation of Responsibilities

The system should avoid placing all business logic in a single component.

Example:

```text
Controller
    ↓
Service
    ↓
Business Rules
    ↓
Repository
    ↓
Database
```

For AI:

```text
Automation
    ↓
AI Service
    ↓
LLM Provider
```

For communication:

```text
Automation
    ↓
Message Service
    ↓
Channel Provider
```

---

# 47. Planned Technologies

An initial implementation may use:

```text
Frontend
├── Next.js
├── React
└── TypeScript

Backend
├── Python
├── FastAPI
└── Pydantic

Database
└── PostgreSQL

Infrastructure
├── Docker
└── Linux

AI
└── Language model API

Version Control
└── Git + GitHub
```

Technologies may change according to technical decisions and product needs.

---

# 48. What Will NOT Be Developed in the MVP

To prevent excessive scope expansion, the following features are initially out of scope:

```text
❌ Complete CRM
❌ Native mobile application
❌ Voice AI
❌ Fully autonomous agents
❌ Complex RAG
❌ Marketplace
❌ Complete white-label solution
❌ Dozens of integrations
❌ Complete financial system
❌ Accounting
❌ ERP
❌ Advanced analytics
❌ Mass campaigns
❌ Affiliate program
❌ Automation for every industry
```

---

# 49. MVP vs. Future

| Feature | MVP | Future |
| --- | ---: | ---: |
| Companies | ✓ | ✓ |
| Users | ✓ | ✓ |
| Customers | ✓ | ✓ |
| Leads | ✓ | ✓ |
| Conversations | ✓ | ✓ |
| Follow-up | ✓ | ✓ |
| AI | ✓ | ✓ |
| Scheduler | ✓ | ✓ |
| Basic dashboard | ✓ | ✓ |
| Basic metrics | ✓ | ✓ |
| Multi-tenancy | ✓ | ✓ |
| Security | ✓ | ✓ |
| WhatsApp / initial channel | ✓ | ✓ |
| Email | — | ✓ |
| SMS | — | ✓ |
| Complete CRM | — | ✓ |
| Voice AI | — | ✓ |
| Advanced agents | — | ✓ |
| RAG | — | ✓ |
| Billing | — | ✓ |
| Marketplace | — | ✓ |
| White-label | — | ✓ |

---

# 50. MVP Acceptance Criteria

The MVP will be considered functional when the following workflow can be executed:

```text
1. Company created
        ↓
2. User authenticated
        ↓
3. Lead registered
        ↓
4. Conversation recorded
        ↓
5. Lead stops responding
        ↓
6. Scheduler identifies the condition
        ↓
7. Automation is triggered
        ↓
8. AI generates a message
        ↓
9. Message passes validation
        ↓
10. Message is sent
        ↓
11. Customer responds
        ↓
12. System records the response
        ↓
13. Pending follow-up is cancelled
        ↓
14. Automation is ended
        ↓
15. Result appears in the history
```

---

# 51. Main Test Scenario

## Scenario

A lead shows interest, stops responding, and then responds to a follow-up.

### Data

```text
Lead:
Ana

Status:
INTERESTED

Last interaction:
Today at 10:00 AM

Rule:
Wait 24 hours

Maximum:
2 follow-ups
```

### Execution

```text
Day 1 — 10:00 AM
Customer communicates with the company
        ↓
Customer stops responding
```

```text
Day 2 — 10:00 AM
Scheduler checks
        ↓
24 hours have passed
        ↓
Lead is eligible
```

```text
Day 2 — 10:01 AM
AI generates a message
        ↓
System validates it
        ↓
Message is sent
```

```text
Day 2 — 10:20 AM
Customer responds
        ↓
System records the response
        ↓
Follow-up cancelled
        ↓
Automation ended
```

---

# 52. Failure Scenario

If the message cannot be sent:

```text
Follow-up
    ↓
Send attempt
    ↓
Failure
    ↓
Record error
    ↓
Retry according to policy
    ↓
Failure again?
    ↓
Record permanent failure
```

The system must not consider a message sent when the provider confirms that sending has failed.

---

# 53. Opt-Out Scenario

If the customer requests to stop receiving communications:

```text
Customer requests to stop communications
        ↓
System records the event
        ↓
Customer receives the appropriate status
        ↓
New automated messages are blocked
```

The behavior should comply with applicable communication rules and legal requirements.

---

# 54. Human Support Scenario

```text
Customer responds
       ↓
System identifies the need for human assistance
       ↓
Conversation marked for human support
       ↓
Agent takes over
       ↓
Automation interrupted
```

---

# 55. MVP Validation Metrics

In addition to system metrics, the MVP should be evaluated using product indicators.

## Technical Indicators

* number of automations executed;
* number of messages sent;
* failure rate;
* number of responses processed;
* processing time;
* integration errors.

## Usage Indicators

* registered companies;
* active companies;
* automations created;
* leads monitored;
* follow-ups used;
* active users.

## Outcome Indicators

* responses after follow-up;
* recovered opportunities;
* attributed conversions;
* customer-perceived value.

---

# 56. Questions the MVP Should Answer

The MVP should help answer the following questions:

```text
1. Does the problem actually exist?

2. Do companies have leads that are not properly followed up with?

3. Would companies be willing to automate follow-ups?

4. Do personalized messages increase engagement?

5. Does AI generate sufficiently useful messages?

6. Is the automated workflow reliable?

7. Can companies configure the system?

8. Does the system save time?

9. Does the system recover opportunities?

10. Would companies pay for this solution?
```

---

# 57. Validation with Companies

The MVP should initially be tested with a small number of companies.

Workflow:

```text
MVP
 ↓
First company
 ↓
Real-world usage
 ↓
Feedback
 ↓
Improvements
 ↓
Second company
 ↓
Comparison
 ↓
Refinement
```

The initial goal will not be to reach a large number of customers.

The goal will be to discover whether the problem, solution, and workflow provide real value.

---

# 58. Development Strategy

Implementation should follow small, incremental steps.

```text
Phase 1
Project
   ↓
Phase 2
Database
   ↓
Phase 3
Authentication
   ↓
Phase 4
Customers
   ↓
Phase 5
Conversations
   ↓
Phase 6
Automations
   ↓
Phase 7
Scheduler
   ↓
Phase 8
AI
   ↓
Phase 9
Channel
   ↓
Phase 10
Dashboard
   ↓
Phase 11
Testing
   ↓
Phase 12
Deployment
```

---

# 59. Implementation Order

## Step 1 — Structure

* create repository;
* configure backend;
* configure frontend;
* configure environment;
* configure Git;
* configure Docker.

---

## Step 2 — Database

Implement:

```text
Company
User
Customer
Conversation
Message
Automation
FollowUp
Event
```

---

## Step 3 — Authentication

Implement:

* registration;
* login;
* authentication;
* authorization;
* route protection.

---

## Step 4 — Customers

Implement:

* creation;
* editing;
* listing;
* retrieval;
* status management.

---

## Step 5 — Conversations

Implement:

* creation;
* messages;
* history;
* status management.

---

## Step 6 — Automation

Implement:

* creation;
* configuration;
* activation;
* deactivation;
* triggers;
* conditions.

---

## Step 7 — Follow-up

Implement:

* creation;
* scheduling;
* attempt limits;
* cancellation;
* history.

---

## Step 8 — Scheduler

Implement:

```text
Find tasks
      ↓
Check schedule
      ↓
Validate conditions
      ↓
Execute
      ↓
Record result
```

---

## Step 9 — AI

Implement:

* model integration;
* message generation;
* context management;
* validation;
* usage limits;
* error handling.

---

## Step 10 — Communication

Implement the first selected channel.

Structure:

```text
Message Service
      ↓
Provider
      ↓
External API
```

---

## Step 11 — Responses

Implement:

* message reception;
* webhooks;
* message recording;
* conversation identification;
* follow-up cancellation.

---

## Step 12 — Dashboard

Implement:

* leads;
* follow-ups;
* responses;
* recoveries;
* automations.

---

## Step 13 — Testing

Create:

* unit tests;
* integration tests;
* automation tests;
* security tests;
* external integration tests.

---

## Step 14 — Deployment

Prepare:

```text
Frontend
   ↓
Backend
   ↓
Database
   ↓
Scheduler / Worker
   ↓
External Services
```

---

# 60. Initial Backlog

## 🔴 High Priority

```text
[ ] Create project structure
[ ] Configure database
[ ] Create Company
[ ] Create User
[ ] Implement authentication
[ ] Create Customer
[ ] Create Conversation
[ ] Create Message
[ ] Create Automation
[ ] Create FollowUp
[ ] Create Event
[ ] Implement business rules
[ ] Implement Scheduler
[ ] Integrate AI
[ ] Integrate initial channel
[ ] Detect responses
[ ] Cancel follow-ups
[ ] Implement company data isolation
```

---

## 🟡 Medium Priority

```text
[ ] Dashboard
[ ] Metrics
[ ] Tags
[ ] Templates
[ ] Filters
[ ] Notifications
[ ] Advanced logs
```

---

## 🟢 Future

```text
[ ] Billing
[ ] Email
[ ] SMS
[ ] CRM
[ ] Voice AI
[ ] Agents
[ ] RAG
[ ] Marketplace
[ ] White-label
[ ] Public API
```

---

# 61. Definition of Done

A feature will be considered complete when:

```text
Code implemented
      ↓
Validation performed
      ↓
Test created when applicable
      ↓
Errors handled
      ↓
Documentation updated
      ↓
Commit created
```

---

# 62. Technical Criteria

Before considering the MVP complete:

```text
✓ Application runs correctly
✓ Database works
✓ Authentication works
✓ Companies are isolated
✓ Customers can be registered
✓ Conversations are recorded
✓ Automations can be configured
✓ Scheduler executes tasks
✓ AI generates messages
✓ Messages can be sent
✓ Responses are recorded
✓ Follow-ups are cancelled correctly
✓ Failures are recorded
✓ Main tests pass
✓ Sensitive environment variables are not committed to Git
✓ Documentation is up to date
```

---

# 63. Product Criteria

The MVP should also make it possible to verify that:

```text
✓ The company understands how the system works
✓ The company can configure the workflow
✓ Automation reduces manual work
✓ Messages are useful
✓ Customers can respond normally
✓ Agents can take over conversations
✓ The company can view results
```

---

# 64. Expected Outcome

At the end of the MVP, there should be a system capable of executing the following real-world workflow:

```text
                    COMPANY
                       │
                       ▼
                     LEAD
                       │
                       ▼
                 CONVERSATION
                       │
                       ▼
                  NO RESPONSE
                       │
                       ▼
                   DETECTION
                       │
                       ▼
                  AUTOMATION
                       │
                       ▼
                      AI
                       │
                       ▼
                  FOLLOW-UP
                       │
                       ▼
                    MESSAGE
                       │
                 ┌─────┴─────┐
                 ▼           ▼
              RESPONSE   NO RESPONSE
                 │           │
                 ▼           ▼
              HUMAN      NEW ATTEMPT
                 │           │
                 └─────┬─────┘
                       ▼
                    RESULT
                       │
                       ▼
                    METRICS
```

---

# 65. Known Limitations

The MVP should not be treated as a final product.

Possible limitations include:

* limited communication channels;
* simple rules;
* basic metrics;
* AI restricted to specific tasks;
* few integrations;
* initial user interface;
* lack of advanced features;
* need for manual configuration;
* limited initial scaling capacity.

These limitations are acceptable as long as the objective is product validation.

---

# 66. Evolution After the MVP

After validation, the product may evolve through the following stages:

```text
MVP
 ↓
Workflow improvements
 ↓
More automations
 ↓
More channels
 ↓
More integrations
 ↓
Analytics
 ↓
Plans
 ↓
Billing
 ↓
Scaling
```

---

# 67. Possible New Automations

After the first automation, the system may evolve to support:

```text
Lead recovery
        ↓
Quote recovery
        ↓
Customer reactivation
        ↓
Customer service reminders
        ↓
Post-service follow-up
        ↓
Inactive customer reactivation
        ↓
Opportunity recovery
```

All these automations should reuse the core infrastructure.

---

# 68. Evolving Architecture

The goal is to avoid creating an application designed for only one workflow.

The structure should support:

```text
                Automation Engine
                       │
       ┌───────────────┼────────────────┐
       ▼               ▼                ▼
   Lead Recovery   Quote Recovery   Customer Reactivation
       │               │                │
       └───────────────┼────────────────┘
                       ▼
                Message Service
                       │
            ┌──────────┼──────────┐
            ▼          ▼          ▼
         Channel A  Channel B  Channel C
```

This will allow new automations to reuse existing components.

---

# 69. MVP Principles

Development should follow these principles:

## 1. Solve a Specific Problem

Do not try to build a system that does everything.

## 2. Start Small

Implement only what is necessary to validate the hypothesis.

## 3. Controlled Automation

AI should not have unrestricted control over the system.

## 4. Security from the Beginning

Company data isolation and data protection are part of the MVP.

## 5. Architecture Prepared for Growth

The initial codebase should allow future development without unnecessary complexity.

## 6. Measure Results

The system should record data that makes it possible to evaluate how well the solution works.

## 7. Real Feedback

The product should evolve based on actual usage.

---

# 70. Final MVP Definition

The **AI Customer Recovery MVP** will be a platform capable of:

```text
REGISTER COMPANIES
        ↓
REGISTER LEADS
        ↓
RECORD CONVERSATIONS
        ↓
IDENTIFY LEADS WITH NO RESPONSE
        ↓
TRIGGER AUTOMATIONS
        ↓
SCHEDULE FOLLOW-UPS
        ↓
GENERATE AI-POWERED MESSAGES
        ↓
SEND MESSAGES
        ↓
DETECT RESPONSES
        ↓
CANCEL AUTOMATIONS
        ↓
HAND OFF TO HUMANS
        ↓
RECORD HISTORY
        ↓
MEASURE RESULTS
```

The initial focus will be **recovering opportunities that could be lost due to a lack of follow-up**, while keeping the architecture sufficiently generic to support different types of companies and recovery workflows in the future.

---

# 71. Summary

```text
┌─────────────────────────────────────────┐
│             AI CUSTOMER RECOVERY        │
├─────────────────────────────────────────┤
│                                         │
│  Input                                  │
│     ↓                                   │
│  Lead / Customer                        │
│     ↓                                   │
│  Interaction                            │
│     ↓                                   │
│  No response                            │
│     ↓                                   │
│  Rule                                   │
│     ↓                                   │
│  Scheduler                              │
│     ↓                                   │
│  AI                                     │
│     ↓                                   │
│  Follow-up                              │
│     ↓                                   │
│  Communication                          │
│     ↓                                   │
│  Response                               │
│     ↓                                   │
│  Human / New attempt                    │
│     ↓                                   │
│  Result                                 │
│                                         │
└─────────────────────────────────────────┘
```

**The MVP does not need to be large. It needs to be functional, measurable, and capable of validating both the problem and the solution.**