# Northstar Solutions — IT Service Desk Runbook

> **Demo knowledge-base document.** Northstar Solutions is fictional. Procedures and targets below are synthetic and intended for a RAG demonstration.

## 1. Ticket Intake Checklist

When receiving a ticket, the Service Desk analyst should record:
- Requester's name and department
- Contact details
- Device name or asset tag
- Affected service or application
- Business impact and number of users affected
- Error text and relevant timestamps
- Steps already attempted

Never ask the requester to send a password, MFA code, or recovery key.

## 2. Assigning Priority

Use the impact and urgency definitions in the Company IT Handbook.

Escalate a suspected security incident immediately to the security response contact. If a critical business service is unavailable to many users, classify it as P1 and engage the on-call team.

## 3. VPN Connectivity Troubleshooting

If an employee cannot connect to the company VPN, use this sequence:

1. Confirm the employee is using a company-managed device.
2. Confirm the device has an active internet connection by opening an approved public website.
3. Verify that the employee is using `vpn.northstar.example`.
4. Ask the employee to check that the system date and time are correct.
5. Ask the employee to disconnect and reconnect the approved VPN client.
6. Confirm whether the sign-in or MFA step displays an error.
7. Check the service status dashboard for a known VPN incident.
8. If the issue persists, collect the error message and timestamp and escalate to Network Operations.

Do not ask the employee to disable endpoint protection or the firewall.

## 4. Account Lockout

When an account is locked:
1. Verify the requester's identity using the approved service-desk verification process.
2. Check whether repeated failed sign-in attempts are still occurring.
3. Review available sign-in logs for unusual activity.
4. If compromise is suspected, escalate to Security Operations before resetting credentials.
5. If no compromise is suspected, follow the approved account-unlock workflow.
6. Ask the user to sign in and confirm that access is restored.

Never request the user's password or MFA code.

## 5. Slow Computer

For a report of a slow computer:
1. Ask when the issue began and whether it affects one application or the whole device.
2. Check CPU, memory, and disk utilization.
3. Confirm that the device has sufficient free disk space.
4. Check whether updates or scans are currently running.
5. Restart the device if appropriate and if the user has saved their work.
6. Check endpoint-protection alerts.
7. Escalate recurring performance problems to Endpoint Support with diagnostic details.

Do not uninstall endpoint protection to improve performance.

## 6. Suspected Phishing Email

If a user reports a suspicious email:
1. Tell the user not to click links, open attachments, reply, or forward the message.
2. Ask the user to report it using the approved phishing-reporting function.
3. If the user clicked a link or entered credentials, treat the case as a potential security incident.
4. Escalate to Security Operations immediately.
5. Preserve the message and relevant details according to the incident process.

Do not instruct users to investigate suspicious links themselves.

## 7. Software Installation Request

1. Confirm the software name, version, business purpose, and requester.
2. Check whether the software is on the approved software catalogue.
3. Confirm manager approval if required.
4. Route unapproved software to the software-review process.
5. Install only through the approved deployment mechanism.
6. Record the software version and completion details in the ticket.

## 8. Escalation Matrix

| Issue | Responsible team |
|---|---|
| VPN, DNS, or network connectivity | Network Operations |
| Malware alert, suspected phishing, account compromise | Security Operations |
| Laptop hardware or operating-system issue | Endpoint Support |
| Application permissions | Application Owner / Identity Team |
| Enterprise application outage | Application Support |

## 9. Ticket Closure

Before closing a ticket:
- Record the diagnosis and actions taken.
- Confirm the user can access the affected service, where possible.
- Document any workaround and known limitation.
- Record the resolution category.
- Tell the user what was changed and whether further action is required.
