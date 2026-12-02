# Northstar Solutions — Endpoint Security Standard

> **Demo knowledge-base document.** This is a synthetic standard for a fictional company and is not a real security policy.

## 1. Purpose

This standard defines baseline security requirements for company-managed laptops and desktops.

## 2. Supported Operating Systems

Company devices must run an operating-system version approved by Endpoint Support. Devices must remain within the vendor's supported lifecycle.

Users must not bypass operating-system security controls or install unsupported operating-system builds.

## 3. Full-Disk Encryption

- Full-disk encryption must be enabled on supported company-managed laptops.
- Windows devices must use the company-approved BitLocker configuration.
- Encryption status is monitored through the approved device-management platform.
- BitLocker recovery keys must be escrowed in the approved device-management platform.
- Recovery keys must not be stored in personal email, public cloud drives, chat messages, or unapproved documents.
- Users must contact the Service Desk if encryption reports an error or a recovery prompt appears unexpectedly.

## 4. Endpoint Protection and Firewall

Company-managed devices must have the approved endpoint-protection agent and host firewall enabled.

Users must not:
- Disable real-time protection.
- Stop endpoint-protection services.
- Add unapproved exclusions.
- Disable the host firewall to troubleshoot connectivity.

If a security agent reports an error, contact Endpoint Support.

## 5. Security Updates

Security updates must be installed within the deployment window communicated by Endpoint Support.

Devices that repeatedly fail to install updates should be reported to the Service Desk. Users should not obtain operating-system patches from third-party download sites.

## 6. Lost or Stolen Devices

A lost or stolen company device must be reported to the Service Desk and the user's manager immediately.

The report should include:
- Device asset tag, if known
- Approximate time and location of loss
- Whether the device was powered on
- Whether the device may have been unlocked
- Any other relevant circumstances

The Service Desk must engage Security Operations and Endpoint Support to assess remote-lock or wipe actions under the incident process.

## 7. Exceptions

Exceptions to this standard require documented business justification and approval from the designated security authority. Users must not create their own exceptions.

## 8. Questions Not Covered

This standard does not specify personal-device reimbursement, employee compensation, or HR benefits. It also does not provide individual recovery keys; those are handled through the approved identity-verification and recovery process.
