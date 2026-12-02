# Northstar Solutions — Company IT Handbook

> **Demo knowledge-base document.** Northstar Solutions is a fictional company. This document contains synthetic policies for demonstrating an IT Support RAG system. It is not a real company policy.

## 1. IT Support

Employees can contact the IT Service Desk through the internal support portal or by emailing `helpdesk@northstar.example`.

When raising a ticket, include:
- Your full name and department
- Your device asset tag, if applicable
- The application or service affected
- The exact error message
- When the issue started
- Troubleshooting steps already attempted

Do not include passwords, MFA codes, recovery codes, or other secrets in a ticket.

## 2. Incident Priority and Response Targets

The Service Desk assigns priority based on business impact and urgency.

| Priority | Description | Initial response target |
|---|---|---|
| P1 — Critical | A major business service is unavailable for many users, or a critical security incident is in progress | 15 minutes, 24x7 |
| P2 — High | A business-critical service is unavailable to a team, or a user cannot perform an essential business function | 1 business hour |
| P3 — Normal | A standard issue affecting one user or a non-critical service | 8 business hours |
| P4 — Low | General questions, routine requests, or minor issues with a workaround | 2 business days |

These are initial response targets, not guaranteed resolution times. The Service Desk may change priority after assessing impact.

## 3. Passwords and Multi-Factor Authentication

- Use a unique password for your company account.
- Never share your password or MFA approval with another person.
- Approve an MFA request only when you initiated the sign-in.
- If you receive an unexpected MFA prompt, deny it and report it to the Service Desk immediately.
- If you believe your password has been exposed, change it using the approved account portal and contact IT.
- IT staff will never ask you to disclose your current password or one-time MFA code.

## 4. Remote Access and VPN

The approved remote-access portal is `vpn.northstar.example`.

Employees must:
1. Connect using their company-managed device.
2. Sign in with their company account.
3. Complete the MFA challenge they initiated.
4. Disconnect the VPN when remote access is no longer required.

If the VPN fails, follow the troubleshooting steps in the Service Desk Runbook. Do not install an alternative VPN client without IT approval.

## 5. Company Devices

Company-managed laptops and desktops must:
- Use the approved operating system build.
- Keep endpoint protection and the host firewall enabled.
- Install security updates within the deployment window.
- Use full-disk encryption where supported.
- Be locked when unattended.

Users must not disable security controls or share company devices with unauthorized people.

## 6. Software and Access Requests

Submit software installation and application-access requests through the IT Service Desk portal. Include the business justification and the manager's approval where required.

Do not download cracked software, unapproved remote-access tools, or software from untrusted websites.

## 7. Data Handling

- Store company work in approved company storage locations.
- Do not forward confidential company files to personal email accounts.
- Share files only with people who have a business need.
- Report suspected data loss or unauthorized disclosure immediately.
- Do not place passwords, API keys, or access tokens in documents or support tickets.

## 8. Employee Onboarding and Offboarding

Managers should submit onboarding requests at least five business days before a new employee's start date.

The request should include the employee's name, department, manager, start date, role, required applications, and equipment requirements.

Managers must notify IT promptly when an employee leaves or changes roles so that access can be reviewed and adjusted.

## 9. Policy Scope and Missing Information

This demo handbook does not define salary, bonuses, leave entitlements, laptop reimbursement, or other HR benefits. Employees should contact Human Resources for those topics.
