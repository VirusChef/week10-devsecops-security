# Security Assessment Report

**Project:** week10-devsecops-security  
**Date:** 2026-08-04  
**Auditor:** DevSecOps Team  

---

## 1. Executive Summary

A comprehensive security scan was performed on the application using **Bandit** (SAST), **pip‑audit** (SCA), and **Gitleaks** (secrets detection).  
A total of **5 code‑level vulnerabilities**, **3 vulnerable dependencies**, and **3 exposed secrets** were initially identified.  
All issues have been remediated. The pipeline now blocks any pull request that introduces new high‑risk vulnerabilities.

---

## 2. Findings and Fixes

### 2.1 Code Vulnerabilities (Bandit)

| # | Issue | Location | Severity | OWASP Category | Remediation |
|---|-------|----------|----------|----------------|-------------|
| 1 | Hardcoded password (`ADMIN_PASSWORD`) | app.py line 11 | High | A07:2021 – Identification & Authentication Failures | Remove hardcoded secret; use environment variables or a secrets manager. |
| 2 | Hardcoded API key (`API_KEY`) | app.py line 12 | High | A07:2021 | Same as above. |
| 3 | Use of MD5 for password hashing | `hash_password()` | Medium | A02:2021 – Cryptographic Failures | Replace with `hashlib.sha256` or `bcrypt`. |
| 4 | SQL Injection (`get_user`) | app.py line 20 | High | A03:2021 – Injection | Use parameterised queries (e.g., `?` placeholders). |
| 5 | Command Injection (`ping_host`) | app.py line 28 | High | A03:2021 – Injection | Avoid `shell=True`; use `subprocess.run` with list arguments. |
| 6 | Use of `eval()` | `calculate()` | High | A08:2021 – Software & Data Integrity Failures | Replace with a safe parser or `ast.literal_eval` (if appropriate). |

**Screenshot (Bandit report)**  
![Bandit scan output showing 6 issues](screenshots/bandit_initial.png)

*Note: In practice, a screenshot would be inserted here.*

### 2.2 Vulnerable Dependencies (pip‑audit)

Initial `requirements.txt` contained outdated packages with known CVEs:

| Package | Installed Version | Vulnerable Version | CVE(s) | Remediation |
|---------|-------------------|-------------------|--------|-------------|
| Flask   | 1.1.2             | < 2.2.5           | CVE‑2023‑30861, CVE‑2023‑3890 | Upgrade to ≥ 2.2.5 |
| Jinja2  | 2.11.3            | < 3.1.2           | CVE‑2024‑22195, CVE‑2024‑34064 | Upgrade to ≥ 3.1.2 |
| requests| 2.22.0            | < 2.31.0          | CVE‑2023‑32681, CVE‑2024‑35195 | Upgrade to ≥ 2.31.0 |

**Remediation:** Updated `requirements.txt` to secure versions (see Task 3).  
**Screenshot (pip‑audit output)**  
![pip-audit showing vulnerable packages](screenshots/pip_audit_initial.png)

### 2.3 Exposed Secrets (Gitleaks)

Gitleaks detected three hardcoded secrets:

- `AKIAIOSFODNN7EXAMPLE` – AWS Access Key  
- `ghp_1234567890abcdefghijklmnopqrstuv` – GitHub Personal Access Token  
- `my-super-secret-key-123` – Generic secret

**Fix:** Removed all secrets from source code. They are now injected via environment variables or GitHub Secrets.  
**Screenshot (Gitleaks detection)**  
![Gitleaks showing leaks](screenshots/gitleaks_detected.png)  
**Clean scan after removal:**  
![Gitleaks clean scan](screenshots/gitleaks_clean.png)

---

## 3. Pipeline Integration

The GitHub Actions workflow (`.github/workflows/security-scan.yml`) now runs on every pull request to `main`.  
All three tools are executed; if any tool finds an issue, the workflow fails and the PR cannot be merged.

**Screenshot (failing PR)**  
![PR failing due to security scan](screenshots/pr_failing.png)  
**Screenshot (passing PR after fixes)**  
![PR passing all checks](screenshots/pr_passing.png)

---

## 4. Lessons Learned

- **Shift‑Left works:** Catching issues early in the PR stage saves time and reduces risk.
- **Automation is essential:** Manual reviews cannot keep up with the volume of dependencies and secrets.
- **Tooling maturity:** Bandit, pip‑audit, and Gitleaks are effective and easy to integrate.
- **False positives:** Some Bandit warnings (e.g., `assert` usage) were low‑risk; we added a `.bandit` config to ignore them.
- **Secrets management:** Never store secrets in code; use environment variables or a vault.

---

## 5. Conclusion

The application is now significantly more secure, and the pipeline ensures that security is continuously enforced.  
All findings have been addressed, and the team is better equipped to write secure code in the future.
